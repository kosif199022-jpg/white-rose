"""بوابة غرفة الحجب والبريفيز (film.blockingroom).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``blockingroom`` في القلم الحي (run140):
ممثلون بإطارات مفتاحية موقّتة لمواضعهم تُستكمل
خطيًا وتُقاس مساراتهم وسرعاتهم، وكاميرات ببعد
بؤري بالمليمتر تُشتق زاويتا رؤيتها من حساس
36x24mm، وطابور لقطات متسلسل يبلّط الخط الزمني
بلا فجوة أو تداخل ويُعدّ إطاراته المرجعية عند
fps معلن، وتأطير كل موضوع داخل لقطته (مسافة
وزاوية وحجم إطار) ومسافة زوجية وتصادم معيّنة
على الخط الزمني، وقائمة لقطات قابلة للتصدير
JSON وCSV، وتغطية تعليقات. نموذج Blocking-Room
مدروس منها (mangerik/Blocking-Room رخصة غير
موثقة كما دوّن القلم؛ المضيف نفسه غير مضمّن) —
عقد فقط، لا مضيف ولا كود منسوخ، ولا يُدّعى أن
محرر بريفيز ثلاثي حقيقي نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.blockout`` يجمّع حجبًا مسرحيًا
بعلامات وضربات ومحور حركة وخطوط نظر وعمق؛
``film.lensblock`` يجمّع رسم بريفيز بعقد
وكاميرات مفتاحية وإطالة موضوع واحد؛ لا شيء
قبلها جمّع إطارات ممثلين موقّتة مع كاميرات
بعد بؤري وطابور لقطات متسلسل وقائمة لقطات
قابلة للتصدير.

- :func:`blockingroom_compile` تجميع الغرفة.
- :func:`blockingroom_at` اللقطة والمواضع عند زمن.
- :func:`blockingroom_shotlist_json_text` قائمة JSON.
- :func:`blockingroom_shotlist_csv_text` قائمة CSV.
- :func:`blockingroom_png_bytes` ورقة غرفة علوية PNG.
- :func:`blockingroom_svg_text` مخطط علوي SVG.
- :func:`blockingroom_chapters_text` فصول اللقطات.
- :func:`blockingroom_manifest_text` بيان التجميع.
- البوابة ``blockingroom_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, actors, cameras, shots, duration_s, fps,
  captions, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف Blocking-Room (رخصة غير موثقة،
عقد فقط) ومنفذ العرض ثلاثي الأبعاد والتصيير
وكتابة ملفات المضيف يبقون خارجًا؛ البوابة
تجمّع وتقيس وتحكم هنا محليًا.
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

CAPABILITY = "film.blockingroom"

BLOCKINGROOM_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(mangerik/Blocking-Room licence unverified; "
     "host stays outside, no code copied)"),
    ("actors", "every actor declares height, radius and "
     "timed position keyframes; positions interpolate "
     "linearly and path length and speed are measured"),
    ("cameras", "every camera declares a position, a "
     "look-at point and a focal length in mm; horizontal "
     "and vertical field of view derive from a 36x24mm "
     "sensor"),
    ("shots", "the shot queue tiles the timeline "
     "sequentially with no gap or overlap; each shot "
     "names one camera, its subject actors and a "
     "duration, and reference frames count at the "
     "declared fps"),
    ("framing", "pairwise actor distance and collisions "
     "are sampled over the timeline, and every subject "
     "is checked inside its shot camera frame with "
     "framing angle, distance and subject size"),
    ("shotlist", "the compiled shot list exports "
     "deterministically as JSON text and CSV text with "
     "per-shot timing, lens and frame counts"),
    ("captioned", "caption coverage and reading speed "
     "are measured; captions under half block; sheet, "
     "SVG, chapters and manifest are compiled "
     "deterministically and hashed"),
)
BLOCKINGROOM_STATUSES = ("completed", "failed")
BLOCKINGROOM_MAX_ITEMS = 65536
BLOCKINGROOM_SENSOR_MM = (36.0, 24.0)
BLOCKINGROOM_FOCAL_RANGE = (8.0, 300.0)
BLOCKINGROOM_FAST_WARN = 3.0
BLOCKINGROOM_TIGHT_WARN = 0.9
BLOCKINGROOM_SMALL_WARN = 0.1

_PALETTE_RGB = [(242, 194, 48), (120, 220, 160),
                (240, 130, 160), (130, 180, 250),
                (176, 48, 64), (135, 206, 235),
                (240, 140, 60), (150, 110, 200)]
_PALETTE_HEX = ["#f2c230", "#78dca0", "#f082a0",
                "#82b4fa", "#b03040", "#87ceeb",
                "#f08c3c", "#966ec8"]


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
            or len(value) > BLOCKINGROOM_MAX_ITEMS):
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


def _position_at(row, when):
    """Linear interpolation between timed keyframes,
    clamped to the first/last declared position."""
    keys = row["keyframes"]
    if not keys:
        return [0.0, 0.0, 0.0]
    if when <= keys[0]["t"]:
        return list(keys[0]["position"])
    if when >= keys[-1]["t"]:
        return list(keys[-1]["position"])
    for i in range(1, len(keys)):
        if when <= keys[i]["t"]:
            span = keys[i]["t"] - keys[i - 1]["t"]
            frac = ((when - keys[i - 1]["t"]) / span
                    if span else 0.0)
            return [round(
                keys[i - 1]["position"][j]
                + frac * (keys[i]["position"][j]
                          - keys[i - 1]["position"][j]),
                6) for j in range(3)]
    return list(keys[-1]["position"])


def _actor_rows(actors, duration):
    rows, bad, bad_keys, outside = [], [], [], []
    for item in actors or []:
        if not isinstance(item, dict):
            raise ValueError("actor must be a dict")
        aid = str(item.get("id") or "").strip()
        height = _num(item.get("height", 1.7),
                      "actor height")
        radius = _num(item.get("radius", 0.35),
                      "actor radius")
        if not aid or height <= 0 or radius <= 0:
            bad.append(aid or "?")
        raw_keys = item.get("keyframes") or []
        if not isinstance(raw_keys, (list, tuple)):
            raise ValueError("keyframes must be a list")
        keys = []
        for entry in raw_keys:
            if not isinstance(entry, dict):
                bad_keys.append("%s:?" % (aid or "?"))
                continue
            try:
                when = _num(
                    entry.get("t", entry.get("time_s")),
                    "keyframe t")
                pos = _vec(entry.get("position"),
                           "keyframe position")
            except ValueError:
                bad_keys.append("%s:?" % (aid or "?"))
                continue
            keys.append({"t": round(when, 6),
                         "position": pos})
            if when < 0 or when > duration:
                outside.append(
                    "%s@%s" % (aid, round(when, 6)))
        keys.sort(key=lambda k: k["t"])
        if not keys:
            bad_keys.append("%s:none" % (aid or "?"))
        for i in range(1, len(keys)):
            if keys[i]["t"] <= keys[i - 1]["t"]:
                bad_keys.append(
                    "%s@%s" % (aid, keys[i]["t"]))
        path = 0.0
        max_speed = 0.0
        for i in range(1, len(keys)):
            leg = _dist(keys[i]["position"],
                        keys[i - 1]["position"])
            span = keys[i]["t"] - keys[i - 1]["t"]
            path += leg
            if span > 0:
                max_speed = max(max_speed, leg / span)
        rows.append({
            "id": aid,
            "label": str(item.get("label") or "").strip(),
            "height": round(height, 6),
            "radius": round(radius, 6),
            "keyframes": keys,
            "path_length": round(path, 6),
            "max_speed": round(max_speed, 6),
            "mean_speed": round(path / duration, 6)})
    return rows, bad, bad_keys, outside


def _camera_rows(cameras):
    rows, bad_focal, bad = [], [], []
    for item in cameras or []:
        if not isinstance(item, dict):
            raise ValueError("camera must be a dict")
        cid = str(item.get("id") or "").strip()
        position = _vec(item.get("position"),
                        "camera position")
        look_at = _vec(item.get("look_at"),
                       "camera look_at")
        focal = _num(item.get(
            "focal_mm", item.get("focal_length_mm")),
            "focal_mm")
        if not (BLOCKINGROOM_FOCAL_RANGE[0] <= focal
                <= BLOCKINGROOM_FOCAL_RANGE[1]):
            bad_focal.append(cid or "?")
        forward = [look_at[j] - position[j]
                   for j in range(3)]
        flen = math.sqrt(sum(v * v for v in forward))
        if not cid or flen <= 0:
            bad.append(cid or "?")
            forward, flen = [0.0, 0.0, -1.0], 1.0
        safe = focal if focal > 0 else 1.0
        rows.append({
            "id": cid,
            "label": str(item.get("label") or "").strip(),
            "position": position, "look_at": look_at,
            "focal_mm": round(focal, 6),
            "hfov_deg": round(math.degrees(
                2 * math.atan(
                    BLOCKINGROOM_SENSOR_MM[0] / 2
                    / safe)), 6),
            "vfov_deg": round(math.degrees(
                2 * math.atan(
                    BLOCKINGROOM_SENSOR_MM[1] / 2
                    / safe)), 6),
            "forward": [round(v / flen, 6)
                        for v in forward]})
    return rows, bad_focal, bad


def _framing(camera, actor, start, end):
    """Subject samples at shot start/mid/end inside
    the focal-length camera frame."""
    fwd = camera["forward"]
    right = [-fwd[2], 0.0, fwd[0]]
    rlen = math.sqrt(sum(v * v for v in right))
    if rlen <= 0:
        right, rlen = [1.0, 0.0, 0.0], 1.0
    right = [v / rlen for v in right]
    up = [right[1] * fwd[2] - right[2] * fwd[1],
          right[2] * fwd[0] - right[0] * fwd[2],
          right[0] * fwd[1] - right[1] * fwd[0]]
    tan_h = math.tan(math.radians(
        camera["hfov_deg"]) / 2)
    tan_v = math.tan(math.radians(
        camera["vfov_deg"]) / 2)
    samples = []
    for when in (start, (start + end) / 2,
                 max(start, end - 1e-6)):
        pos = _position_at(actor, when)
        centre = [pos[0], pos[1] + actor["height"] / 2,
                  pos[2]]
        rel = [centre[j] - camera["position"][j]
               for j in range(3)]
        dist = math.sqrt(sum(v * v for v in rel))
        depth = sum(rel[j] * fwd[j] for j in range(3))
        x_cam = sum(rel[j] * right[j] for j in range(3))
        y_cam = sum(rel[j] * up[j] for j in range(3))
        inside = (depth > 0
                  and abs(x_cam) <= depth * tan_h
                  and abs(y_cam) <= depth * tan_v)
        angle = math.degrees(math.acos(max(
            -1.0, min(1.0, depth / dist)))) if dist else 0.0
        size = (2 * math.degrees(math.atan(
            actor["height"] / 2 / dist))
            / camera["vfov_deg"]) if dist else 0.0
        samples.append({
            "t": round(when, 6),
            "distance": round(dist, 6),
            "angle_deg": round(angle, 6),
            "frame_fraction": round(size, 6),
            "in_frame": inside})
    return {
        "actor": actor["id"], "samples": samples,
        "in_frame": all(s["in_frame"] for s in samples),
        "min_distance": min(s["distance"]
                            for s in samples),
        "max_angle_deg": max(s["angle_deg"]
                             for s in samples),
        "frame_fraction": round(
            sum(s["frame_fraction"] for s in samples)
            / len(samples), 6)}


def _shot_rows(shots, actors_by_id, cameras_by_id,
               duration, fps):
    rows = []
    unknown_actors, unknown_cameras = [], []
    invalid, queue, outside = [], [], []
    out_of_frame, tight, small = [], [], []
    cursor = 0.0
    for item in shots or []:
        if not isinstance(item, dict):
            raise ValueError("shot must be a dict")
        sid = str(item.get("id") or "").strip()
        camera_id = str(item.get("camera") or "").strip()
        subjects = [str(s).strip() for s in
                    (item.get("subjects") or [])]
        span = _num(item.get("duration_s"),
                    "shot duration_s")
        start, end = cursor, cursor + span
        if item.get("start_s") is not None:
            declared = _num(item.get("start_s"),
                            "shot start_s")
            if declared > start + 1e-6:
                queue.append("%s:gap %.3fs"
                             % (sid, declared - start))
            elif declared < start - 1e-6:
                queue.append("%s:overlap %.3fs"
                             % (sid, start - declared))
        if not sid or span <= 0 or not subjects:
            invalid.append(sid or "?")
        if camera_id not in cameras_by_id:
            unknown_cameras.append(
                "%s:%s" % (sid, camera_id or "?"))
        for subject in subjects:
            if subject not in actors_by_id:
                unknown_actors.append(
                    "%s:%s" % (sid, subject))
        if end > duration + 1e-9:
            outside.append(sid)
        start_frame = int(round(start * fps))
        end_frame = int(round(end * fps))
        framing = []
        camera = cameras_by_id.get(camera_id)
        if camera is not None and span > 0:
            for subject in subjects:
                actor = actors_by_id.get(subject)
                if actor is None:
                    continue
                entry = _framing(camera, actor,
                                 start, end)
                entry["actor"] = subject
                framing.append(entry)
                tag = "%s:%s" % (sid, subject)
                if not entry["in_frame"]:
                    out_of_frame.append(tag)
                if entry["frame_fraction"] \
                        > BLOCKINGROOM_TIGHT_WARN:
                    tight.append(tag)
                if entry["frame_fraction"] \
                        < BLOCKINGROOM_SMALL_WARN:
                    small.append(tag)
        rows.append({
            "id": sid,
            "label": str(item.get("label") or "").strip(),
            "camera": camera_id,
            "focal_mm": (camera["focal_mm"]
                         if camera else None),
            "subjects": subjects,
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "duration_s": round(span, 6),
            "start_frame": start_frame,
            "end_frame": end_frame,
            "frames": max(0, end_frame - start_frame),
            "framing": framing})
        cursor = end
    if rows and abs(cursor - duration) > 1e-6:
        queue.append(
            "queue %s %.3fs of %.3fs" % (
                "gap" if cursor < duration else "overlap",
                abs(duration - cursor), duration))
    return (rows, cursor, unknown_actors,
            unknown_cameras, invalid, queue, outside,
            out_of_frame, tight, small)


def _pair_rows(actor_rows, duration, total_frames):
    sample_count = min(total_frames + 1, 4097)
    times = [duration * i / (sample_count - 1)
             if sample_count > 1 else 0.0
             for i in range(sample_count)]
    rows, collisions = [], []
    for i in range(len(actor_rows)):
        for j in range(i + 1, len(actor_rows)):
            first, second = actor_rows[i], actor_rows[j]
            best, best_t = None, 0.0
            for when in times:
                dist = _dist(_position_at(first, when),
                             _position_at(second, when))
                if best is None or dist < best:
                    best, best_t = dist, when
            hit = best is not None and best < (
                first["radius"] + second["radius"])
            rows.append({
                "actors": [first["id"], second["id"]],
                "min_distance": round(best, 6)
                if best is not None else None,
                "at_s": round(best_t, 6),
                "collision": hit})
            if hit:
                collisions.append(
                    "%s+%s %.3fm at %.3fs"
                    % (first["id"], second["id"],
                       best, best_t))
    return rows, collisions, sample_count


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


def blockingroom_compile(title, actors, cameras, shots,
                         duration_s, fps=24,
                         captions=None):
    """Compile a declared previs/blocking contract:
    timed actor keyframes interpolated into paths and
    speeds, focal-length cameras with sensor-derived
    field of view, a sequential shot queue tiling the
    timeline with reference-frame counts, per-shot
    subject framing, sampled pairwise distance and
    collision, and caption coverage. Structural
    problems raise; contract violations are measured
    in stats for the gate."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("blockingroom title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    fps_value = _num(fps, "fps")
    if fps_value != int(fps_value) \
            or not (1 <= fps_value <= 120):
        raise ValueError("fps must be an integer 1..120")
    fps_value = int(fps_value)
    for name, value in (("actors", actors),
                        ("cameras", cameras),
                        ("shots", shots),
                        ("captions", captions)):
        _check_list(name, value)

    actor_rows, bad_actors, bad_keys, outside = \
        _actor_rows(actors, duration)
    camera_rows, bad_focal, bad_cameras = \
        _camera_rows(cameras)
    (shot_rows, cursor, unknown_actors,
     unknown_cameras, invalid_shots, queue_issues,
     shot_outside, out_of_frame, tight_framing,
     small_subjects) = _shot_rows(
        shots, _by_id(actor_rows), _by_id(camera_rows),
        duration, fps_value)
    outside = outside + shot_outside
    total_frames = int(round(duration * fps_value))
    pair_rows, collisions, sample_count = _pair_rows(
        actor_rows, duration, total_frames)
    caption_rows, cap_covered, fast_captions = \
        _caption_rows(captions, duration)

    used_actors = {s for row in shot_rows
                   for s in row["subjects"]}
    used_cameras = {row["camera"] for row in shot_rows}
    labels = {}
    for row in actor_rows + camera_rows + shot_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps_value,
        "sensor_mm": list(BLOCKINGROOM_SENSOR_MM),
        "actors": actor_rows, "cameras": camera_rows,
        "shots": shot_rows, "pairs": pair_rows,
        "captions": caption_rows,
        "stats": {
            "actors": len(actor_rows),
            "cameras": len(camera_rows),
            "shots": len(shot_rows),
            "keyframes": sum(len(r["keyframes"])
                             for r in actor_rows),
            "total_frames": total_frames,
            "shot_frames": sum(r["frames"]
                               for r in shot_rows),
            "sampled_frames": sample_count,
            "queue_s": round(cursor, 6),
            "min_distance": min(
                (r["min_distance"] for r in pair_rows
                 if r["min_distance"] is not None),
                default=None),
            "bad_actors": sorted(set(bad_actors)),
            "bad_keyframes": sorted(set(bad_keys)),
            "bad_focal": sorted(set(bad_focal)),
            "bad_cameras": sorted(set(bad_cameras)),
            "duplicate_actors": _duplicates(actor_rows),
            "duplicate_cameras": _duplicates(camera_rows),
            "duplicate_shots": _duplicates(shot_rows),
            "unknown_actors": sorted(set(unknown_actors)),
            "unknown_cameras": sorted(
                set(unknown_cameras)),
            "invalid_shots": sorted(set(invalid_shots)),
            "queue_issues": queue_issues,
            "collisions": collisions,
            "out_of_frame": sorted(set(out_of_frame)),
            "timeline_outside": sorted(set(outside)),
            "fast_actors": [r["id"] for r in actor_rows
                            if r["max_speed"]
                            > BLOCKINGROOM_FAST_WARN],
            "tight_framing": sorted(set(tight_framing)),
            "small_subjects": sorted(set(small_subjects)),
            "unused": (sorted(
                r["id"] for r in actor_rows
                if r["id"] not in used_actors)
                + sorted(r["id"] for r in camera_rows
                         if r["id"] not in used_cameras)),
            "unlabelled": [r["id"] for r in
                           actor_rows + camera_rows
                           + shot_rows if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": round(
                cap_covered / duration, 6),
            "fast_captions": fast_captions,
            "no_actors": not actor_rows,
            "no_cameras": not camera_rows,
            "no_shots": not shot_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def blockingroom_at(title, actors, cameras, shots,
                    duration_s, time_s, **kwargs):
    """Active shot, camera and actor positions at one
    time; out-of-range refused."""
    req = blockingroom_compile(title, actors, cameras,
                               shots, duration_s, **kwargs)
    when = _num(time_s, "time")
    if when < 0 or when > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (when, req["duration_s"]))
    for row in req["shots"]:
        if row["start_s"] <= when < row["end_s"] or (
                when == req["duration_s"]
                and row["end_s"] == req["duration_s"]):
            span = row["end_s"] - row["start_s"]
            return {
                "t": round(when, 6),
                "shot": row["id"],
                "camera": row["camera"],
                "focal_mm": row["focal_mm"],
                "subjects": list(row["subjects"]),
                "progress": round(
                    (when - row["start_s"]) / span, 6)
                if span else 0.0,
                "frame": min(
                    req["stats"]["total_frames"] - 1,
                    int(when * req["fps"])),
                "positions": {
                    actor["id"]: _position_at(actor, when)
                    for actor in req["actors"]}}
    raise ValueError("time %ss in a shot-queue gap" % when)


def blockingroom_shotlist_json_text(
        title, actors, cameras, shots, duration_s,
        **kwargs):
    """Exportable shot list as JSON text."""
    req = blockingroom_compile(title, actors, cameras,
                               shots, duration_s, **kwargs)
    payload = {
        "title": req["title"],
        "duration_s": req["duration_s"],
        "fps": req["fps"],
        "total_frames": req["stats"]["total_frames"],
        "sha256": req["sha256"],
        "shots": [{
            "shot": row["id"], "label": row["label"],
            "camera": row["camera"],
            "focal_mm": row["focal_mm"],
            "subjects": row["subjects"],
            "start_s": row["start_s"],
            "end_s": row["end_s"],
            "duration_s": row["duration_s"],
            "start_frame": row["start_frame"],
            "end_frame": row["end_frame"],
            "frames": row["frames"]}
            for row in req["shots"]]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def blockingroom_shotlist_csv_text(
        title, actors, cameras, shots, duration_s,
        **kwargs):
    """Exportable shot list as CSV text."""
    req = blockingroom_compile(title, actors, cameras,
                               shots, duration_s, **kwargs)
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["shot", "label", "camera",
                     "focal_mm", "subjects", "start_s",
                     "end_s", "duration_s",
                     "start_frame", "end_frame",
                     "frames"])
    for row in req["shots"]:
        writer.writerow([
            row["id"], row["label"], row["camera"],
            row["focal_mm"], "+".join(row["subjects"]),
            "%.3f" % row["start_s"],
            "%.3f" % row["end_s"],
            "%.3f" % row["duration_s"],
            row["start_frame"], row["end_frame"],
            row["frames"]])
    return buffer.getvalue()


def blockingroom_chapters_text(title, actors, cameras,
                               shots, duration_s,
                               **kwargs):
    """One chapter line per shot + actor path rows."""
    req = blockingroom_compile(title, actors, cameras,
                               shots, duration_s, **kwargs)
    rows = []
    for row in req["shots"]:
        rows.append(
            "shot %s %.3f..%.3fs camera %s %.0fmm "
            "frames %d subjects %s %s"
            % (row["id"], row["start_s"], row["end_s"],
               row["camera"], row["focal_mm"] or 0,
               row["frames"],
               "+".join(row["subjects"]), row["label"]))
    for row in req["actors"]:
        rows.append(
            "actor %s path %.3fm max-speed %.3fm/s "
            "keys %d" % (row["id"], row["path_length"],
                         row["max_speed"],
                         len(row["keyframes"])))
    return "\n".join(rows) + "\n"


def blockingroom_manifest_text(title, actors, cameras,
                               shots, duration_s,
                               **kwargs):
    """Blocking manifest with lens/queue counts."""
    req = blockingroom_compile(title, actors, cameras,
                               shots, duration_s, **kwargs)
    st = req["stats"]
    rows = ["# blockingroom %s %.3fs %dfps %d frames "
            "%d actors %d cameras %d shots captions "
            "%.0f%% sha %s"
            % (req["title"], req["duration_s"],
               req["fps"], st["total_frames"],
               st["actors"], st["cameras"], st["shots"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["cameras"]:
        rows.append(
            "camera %s %.0fmm hfov %.1f vfov %.1f %s"
            % (row["id"], row["focal_mm"],
               row["hfov_deg"], row["vfov_deg"],
               row["label"]))
    for row in req["shots"]:
        rows.append(
            "shot %s %.3f..%.3fs %s subjects %s "
            "frames %d %s"
            % (row["id"], row["start_s"], row["end_s"],
               row["camera"], "+".join(row["subjects"]),
               row["frames"], row["label"]))
    rows.append(
        "min-distance %s collisions %s out-of-frame %s "
        "queue %s"
        % (st["min_distance"],
           st["collisions"] or "none",
           st["out_of_frame"] or "none",
           st["queue_issues"] or "tiles"))
    return "\n".join(rows) + "\n"


def _room_map(req, y0, height):
    """Top-down mapping fitted to keyframes/cameras."""
    points = ([k["position"] for a in req["actors"]
               for k in a["keyframes"]]
              + [c["position"] for c in req["cameras"]]
              + [c["look_at"] for c in req["cameras"]])
    xs = [p[0] for p in points] or [0.0]
    zs = [p[2] for p in points] or [0.0]
    lo_x, hi_x = min(xs) - 1, max(xs) + 1
    lo_z, hi_z = min(zs) - 1, max(zs) + 1

    def _px(pos):
        return (60 + (pos[0] - lo_x)
                / max(hi_x - lo_x, 0.001) * 980,
                y0 + (pos[2] - lo_z)
                / max(hi_z - lo_z, 0.001) * height)
    return _px


def blockingroom_png_bytes(title, actors, cameras, shots,
                           duration_s, **kwargs):
    """Top-down blocking sheet: paths, cameras, queue."""
    from PIL import Image, ImageDraw
    req = blockingroom_compile(title, actors, cameras,
                               shots, duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 760), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "blockingroom %s: %d actors %d cameras "
              "%d shots %d frames @%dfps"
              % (req["title"], st["actors"],
                 st["cameras"], st["shots"],
                 st["total_frames"], req["fps"]),
              fill=(240, 240, 245))
    _px = _room_map(req, 70, 420)
    draw.rectangle([50, 60, 1050, 500],
                   outline=(200, 200, 215), width=2)
    for index, actor in enumerate(req["actors"]):
        colour = _PALETTE_RGB[index % len(_PALETTE_RGB)]
        pts = [_px(k["position"])
               for k in actor["keyframes"]]
        if len(pts) > 1:
            draw.line(pts, fill=colour, width=4)
        for px, py in pts:
            draw.ellipse([px - 7, py - 7, px + 7, py + 7],
                         fill=colour)
        if pts:
            draw.text((pts[0][0] + 10, pts[0][1] - 24),
                      "%s path %.2fm" % (
                          actor["id"],
                          actor["path_length"]),
                      fill=colour)
    for camera in req["cameras"]:
        cx, cy = _px(camera["position"])
        lx, ly = _px(camera["look_at"])
        base = math.atan2(ly - cy, lx - cx)
        half = math.radians(camera["hfov_deg"]) / 2
        for sign in (-1, 1):
            draw.line(
                [cx, cy,
                 cx + 260 * math.cos(base + sign * half),
                 cy + 260 * math.sin(base + sign * half)],
                fill=(150, 170, 255), width=2)
        draw.rectangle([cx - 9, cy - 9, cx + 9, cy + 9],
                       fill=(150, 170, 255))
        draw.text((cx + 12, cy - 8),
                  "%s %.0fmm" % (camera["id"],
                                 camera["focal_mm"]),
                  fill=(180, 200, 255))
    total = max(req["duration_s"], 0.001)
    for index, row in enumerate(req["shots"]):
        x0 = 30 + row["start_s"] / total * 1040
        x1 = 30 + row["end_s"] / total * 1040
        y = 530 + index * 34
        draw.rectangle([x0, y, x1, y + 24],
                       fill=(52, 72, 110),
                       outline=(200, 200, 215))
        draw.text((x0 + 8, y + 5),
                  "%s %s %.0fmm %d frames"
                  % (row["id"], row["camera"],
                     row["focal_mm"] or 0, row["frames"]),
                  fill=(240, 240, 245))
    notes = [
        "min actor distance %sm collisions %s "
        "out-of-frame %s"
        % (st["min_distance"],
           st["collisions"] or "none",
           st["out_of_frame"] or "none"),
        "queue %.3fs captions %.0f%% sampled %d frames"
        % (st["queue_s"], 100 * st["caption_coverage"],
           st["sampled_frames"]),
        "blockingroom sha %s" % req["sha256"][:16]]
    y = 530 + len(req["shots"]) * 34 + 16
    for note in notes:
        draw.text((30, y), note[:82],
                  fill=(180, 240, 200))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def blockingroom_svg_text(title, actors, cameras, shots,
                          duration_s, **kwargs):
    """Top-down paths/cameras + shot queue as SVG."""
    req = blockingroom_compile(title, actors, cameras,
                               shots, duration_s, **kwargs)
    _px = _room_map(req, 60, 400)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="640">',
           '<rect width="1100" height="640" '
           'fill="#181820"/>']
    for index, actor in enumerate(req["actors"]):
        colour = _PALETTE_HEX[index % len(_PALETTE_HEX)]
        pts = " ".join("%.1f,%.1f" % _px(k["position"])
                       for k in actor["keyframes"])
        out.append(
            '<polyline id="path-%s" points="%s" '
            'fill="none" stroke="%s" stroke-width="4"/>'
            % (actor["id"], pts, colour))
        for key in actor["keyframes"]:
            px, py = _px(key["position"])
            out.append(
                '<circle id="key-%s-%s" cx="%.1f" '
                'cy="%.1f" r="7" fill="%s"/>'
                % (actor["id"], key["t"], px, py, colour))
    for camera in req["cameras"]:
        cx, cy = _px(camera["position"])
        lx, ly = _px(camera["look_at"])
        out.append(
            '<line id="cam-%s" x1="%.1f" y1="%.1f" '
            'x2="%.1f" y2="%.1f" stroke="#96aaff" '
            'stroke-width="2"/>' % (camera["id"],
                                    cx, cy, lx, ly))
        out.append(
            '<text x="%.1f" y="%.1f" fill="#b4c8ff" '
            'font-size="12">%s %.0fmm hfov %.1f</text>'
            % (cx + 10, cy, camera["id"],
               camera["focal_mm"], camera["hfov_deg"]))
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
            'font-size="12">%s %s %d frames</text>'
            % (x0 + 8, y + 16, row["id"],
               row["camera"], row["frames"]))
    out.append(
        '<text x="30" y="620" fill="#b4f0c8" '
        'font-size="13">blockingroom %s: %d actors, '
        '%d cameras, %d shots, %d frames</text>'
        % (req["title"], req["stats"]["actors"],
           req["stats"]["cameras"],
           req["stats"]["shots"],
           req["stats"]["total_frames"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 24),
            "captions": d.get("captions")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("blockingroom-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("blockingroom-licence", "error",
            "licence %r is not contract-only "
            "(mangerik/Blocking-Room licence "
            "unverified; host outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = blockingroom_compile(
            d.get("title"), d.get("actors"),
            d.get("cameras"), d.get("shots"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("blockingroom-invalid-input", "error", str(exc),
            "declare blocking the compiler can hold",
            "actors")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"actors": st["actors"],
                 "cameras": st["cameras"],
                 "shots": st["shots"],
                 "total_frames": st["total_frames"],
                 "sha256": proof["sha256"]}
        if st["no_actors"] or st["no_cameras"] \
                or st["no_shots"]:
            add("blockingroom-empty-room", "error",
                "actors %d cameras %d shots %d declared"
                % (st["actors"], st["cameras"],
                   st["shots"]),
                "declare actors, cameras and shots",
                "actors")
        if st["duplicate_actors"] \
                or st["duplicate_cameras"] \
                or st["duplicate_shots"]:
            add("blockingroom-duplicate-id", "error",
                "duplicate actor(s) %s camera(s) %s "
                "shot(s) %s"
                % (st["duplicate_actors"],
                   st["duplicate_cameras"],
                   st["duplicate_shots"]),
                "one id per item", "actors")
        if st["bad_actors"] or st["bad_keyframes"]:
            add("blockingroom-bad-keyframe", "error",
                "bad actor(s) %s bad keyframe(s) %s"
                % (st["bad_actors"],
                   st["bad_keyframes"][:8]),
                "positive height/radius, increasing "
                "timed keyframes", "actors")
        if st["unknown_actors"]:
            add("blockingroom-unknown-actor", "error",
                "shot subject(s) undeclared: %s"
                % (st["unknown_actors"],),
                "block only declared actors", "shots")
        if st["unknown_cameras"] or st["bad_cameras"]:
            add("blockingroom-unknown-camera", "error",
                "shot camera(s) undeclared %s bad "
                "camera(s) %s"
                % (st["unknown_cameras"],
                   st["bad_cameras"]),
                "shoot only declared cameras with a "
                "look-at point", "cameras")
        if st["bad_focal"]:
            add("blockingroom-bad-focal", "error",
                "focal length outside %.0f..%.0fmm: %s"
                % (BLOCKINGROOM_FOCAL_RANGE[0],
                   BLOCKINGROOM_FOCAL_RANGE[1],
                   st["bad_focal"]),
                "declare a real focal length in mm",
                "cameras")
        if st["collisions"]:
            add("blockingroom-collision", "error",
                "actor collision(s): %s"
                % (st["collisions"],),
                "separate the blocking paths", "framing")
        if st["out_of_frame"]:
            add("blockingroom-out-of-frame", "error",
                "subject(s) outside the shot frame: %s"
                % (st["out_of_frame"],),
                "widen the lens, move the camera or "
                "re-block", "framing")
        if st["queue_issues"] or st["invalid_shots"]:
            add("blockingroom-shot-queue", "error",
                "queue issue(s) %s invalid shot(s) %s"
                % (st["queue_issues"],
                   st["invalid_shots"]),
                "shots tile the timeline sequentially "
                "with subjects and positive durations",
                "shots")
        if st["timeline_outside"]:
            add("blockingroom-timeline-outside", "error",
                "keyframe/shot outside the %.3fs piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep blocking inside the duration",
                "shots")
        if st["caption_coverage"] < 0.5:
            add("blockingroom-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("blockingroom-unlabelled", "warning",
                "unlabelled id(s) %s"
                % (st["unlabelled"],),
                "label every actor, camera and shot",
                "actors")
        if st["fast_actors"]:
            add("blockingroom-fast-actor", "warning",
                "actor(s) over %.1fm/s: %s"
                % (BLOCKINGROOM_FAST_WARN,
                   st["fast_actors"]),
                "slow the blocking or accept the rush",
                "actors")
        if st["tight_framing"]:
            add("blockingroom-tight-framing", "warning",
                "subject fills over %.0f%% of frame "
                "height: %s"
                % (100 * BLOCKINGROOM_TIGHT_WARN,
                   st["tight_framing"]),
                "widen the lens or step back", "framing")
        if st["small_subjects"]:
            add("blockingroom-small-subject", "warning",
                "subject under %.0f%% of frame height: %s"
                % (100 * BLOCKINGROOM_SMALL_WARN,
                   st["small_subjects"]),
                "tighten the lens or move closer",
                "framing")
        if st["unused"]:
            add("blockingroom-unused", "warning",
                "declared but never shot: %s"
                % (st["unused"],),
                "use or drop declared items", "shots")
        if st["duplicate_labels"]:
            add("blockingroom-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_labels"],),
                "one label per item", "actors")
        if st["fast_captions"]:
            add("blockingroom-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("blockingroom-rendered-mismatch",
                    "error",
                    "rendered blockingroom compile "
                    "differs from blockingroom_compile "
                    "output",
                    "ship blockingroom_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in BLOCKINGROOM_STATUSES:
        add("blockingroom-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("blockingroom-output-failed", "error",
            "blockingroom marked failed",
            "recompile the blocking; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "blockingroom", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "blockingroom",
        ("board", "licence", "title", "actors",
         "cameras", "shots", "duration_s"),
        _compile_kwargs)


def blockingroom_plan(d):
    """Plan the blockingroom gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "actors", "cameras", "shots", "duration_s", "fps",
    "captions", "rendered": <blockingroom_compile
    output>, "status", "accepted": [...]}. Ready needs
    zero errors AND completeness AND verification."""
    return _gate_plan("blockingroom", _normalise,
                      _evaluate, d)


def blockingroom_check(plan):
    """Validate a :func:`blockingroom_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("blockingroom", "a",
                       _evaluate,
                       blockingroom_coverage, plan)


def blockingroom_report(plan):
    """Gate result + per-code counts for one room."""
    return _gate_report(blockingroom_check,
                        blockingroom_text, plan)


def blockingroom_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("blockingroom",
                      blockingroom_check, plan)


def blockingroom_coverage():
    """The seven blockingroom guarantees, all enforced,
    plus honest pipeline coverage: this module compiles
    the declared blocking itself (actor keyframe
    interpolation, path/speed, sampled pairwise
    distance/collision, focal-length FOV from the
    sensor, sequential shot queue with reference-frame
    counts, per-shot framing, JSON/CSV shot list,
    caption coverage); the previs host
    (mangerik/Blocking-Room licence unverified,
    contract only), 3d viewport, rendering and host
    file write stay outside."""
    return _gate_coverage(
        BLOCKINGROOM_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("actors", "covered",
             "keyframes, interpolation, path, speed"),
            ("cameras", "covered",
             "focal mm, sensor FOV derivation"),
            ("shots", "covered",
             "sequential queue, reference frames"),
            ("framing", "covered",
             "distance, collision, in-frame checks"),
            ("shotlist", "covered",
             "JSON and CSV shot-list export"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    actors, cameras, shots, duration_s} فيُجمَّع
    البناء هنا (mode: "measure")؛ بلا مخرج تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "blockingroom needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("actors") is None \
                or bundle.get("cameras") is None \
                or bundle.get("shots") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "blockingroom needs rendered, or "
                "title+actors+cameras+shots+duration_s")
        bundle["rendered"] = blockingroom_compile(
            bundle["title"], bundle["actors"],
            bundle["cameras"], bundle["shots"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = blockingroom_report(
        blockingroom_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة غرفة الحجب والبريفيز: ممثلون "
        "بإطارات مفتاحية موقّتة تُستكمل خطيًا "
        "وتُقاس مساراتهم وسرعاتهم وكاميرات ببعد "
        "بؤري بالمليمتر تُشتق زاويتا رؤيتها من "
        "حساس 36x24 وطابور لقطات متسلسل يبلّط "
        "الخط الزمني بإطارات مرجعية عند fps معلن "
        "يُجمَّع إلى تأطير موضوع لكل لقطة ومسافة "
        "زوجية وتصادم معيّن وقائمة لقطات JSON "
        "وCSV، والتصادم وخارج الإطار وفجوة الطابور "
        "والمجهول وخارج الخط يحظرون، وورقة علوية "
        "PNG ومخطط SVG وفصول وبيان قبل الشحن "
        "(blockingroom previs blocking keyframes "
        "focal lens sensor fov shot queue shotlist "
        "framing collision camera)",
        "board{name}, licence, title, actors, "
        "cameras, shots, duration_s, fps?, "
        "captions?, rendered? | "
        "title+actors+cameras+shots+duration_s, "
        "accepted?"),
}
