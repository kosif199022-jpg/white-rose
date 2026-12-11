"""بوابة الحجب المسرحي ثلاثي الأبعاد (film.blockout).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``blockout`` في القلم الحي (run137): مسرح
معلن (قطع ديكور وممثلون وعلامات أرضية بمواضع
ثلاثية) وضربات تنقل الممثلين من علامة إلى علامة
تحت إعداد كاميرا واحد لكل ضربة، تُجمَّع هنا محليًا
إلى حركات وسرعات وتصادمات وإطالة إطار لكل ممثل
عند البداية/الوسط/النهاية وفحص جانب محور الحركة
(قاعدة 180 درجة) وخطوط النظر واتجاه الشاشة وترتيب
عمق قريب-إلى-بعيد وحجب/تراكب في نظر الكاميرا
وتغطية تعليقات. نموذج Blockout مدروس منها
(Apache-2.0 حسب قائمة مقارنة فقط، رخصة غير موثقة
كما دوّن القلم؛ المضيف نفسه غير مضمّن) — عقد فقط،
لا مضيف ولا كود منسوخ، ولا يُدّعى أن محرر حجب
ثلاثي حقيقي نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.lensblock`` يجمّع رسم بريفيز بعقد
وكاميرات مفتاحية وإطالة موضوع واحد؛
``film.cinema_shot`` يخطط لقطة واحدة؛ لا شيء قبلها
جمّع حجبًا مسرحيًا معلنًا (علامات وضربات ومحور
وخطوط نظر وعمق) لكل ضربة.

- :func:`blockout_compile` تجميع الحجب والاستمرارية.
- :func:`blockout_at` الضربة والمواضع عند زمن.
- :func:`blockout_png_bytes` ورقة مسرح علوية PNG.
- :func:`blockout_svg_text` مخطط علوي SVG.
- :func:`blockout_chapters_text` فصول الضربات.
- :func:`blockout_manifest_text` بيان التجميع.
- البوابة ``blockout_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, pieces, actors, marks, beats, cameras,
  duration_s, captions, axis, rendered, status,
  accepted} بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف Blockout (رخصة غير موثقة، عقد
فقط) ومنفذ العرض ثلاثي الأبعاد والتصيير وكتابة
ملفات المضيف يبقون خارجًا؛ البوابة تجمّع وتقيس
وتحكم هنا محليًا.
"""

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

CAPABILITY = "film.blockout"

BLOCKOUT_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(Blockout Apache-2.0 per comparison listing only, "
     "licence unverified; host stays outside, no code "
     "copied)"),
    ("stage", "every set piece, actor and floor mark "
     "has one id, a label and a 3d position; actors "
     "carry positive height and radius"),
    ("blocking", "every beat places known actors on "
     "known marks (from-mark to to-mark), moves them "
     "linearly at a measured speed, and never lets "
     "two actors collide"),
    ("cameras", "every beat names one declared camera "
     "setup (position, look_at, fov); actors stay in "
     "frustum at start/mid/end at measured distance "
     "and height"),
    ("continuity", "the axis of action keeps every "
     "camera on the established side (180-degree "
     "rule), eyelines read opposite across the pair, "
     "and screen direction never flips silently"),
    ("depth", "near-to-far depth order is compiled "
     "per beat and no set piece or nearer actor "
     "occludes a placed actor in camera view"),
    ("captioned", "caption coverage and reading "
     "speed are measured; captions under half block; "
     "sheet, SVG, chapters and manifest are compiled "
     "deterministically and hashed"),
)
BLOCKOUT_STATUSES = ("completed", "failed")
BLOCKOUT_MAX_ITEMS = 65536
BLOCKOUT_PIECE_KINDS = ("set", "prop", "wall", "door")
BLOCKOUT_FOV_RANGE = (10.0, 170.0)
BLOCKOUT_TIGHT = 0.8
BLOCKOUT_SMALL_DEG = 2.0
BLOCKOUT_FAST_MPS = 3.0
BLOCKOUT_AXIS_NEAR = 0.1
BLOCKOUT_EYELINE_CENTRE = 0.2

_PALETTE_RGB = [(176, 48, 64), (62, 155, 79),
                (242, 194, 48), (150, 110, 200),
                (135, 206, 235), (244, 234, 216),
                (240, 140, 60), (120, 220, 180)]
_PALETTE_HEX = ["#b03040", "#3e9b4f", "#f2c230",
                "#966ec8", "#87ceeb", "#f4ead8",
                "#f08c3c", "#78dcb4"]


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
            or len(value) > BLOCKOUT_MAX_ITEMS):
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


def _sub(a, b):
    return [a[i] - b[i] for i in range(3)]


def _norm(a):
    return math.sqrt(sum(v * v for v in a))


def _angle_deg(a, b):
    na, nb = _norm(a), _norm(b)
    if na == 0 or nb == 0:
        return 180.0
    cos = sum(a[i] * b[i] for i in range(3)) / (na * nb)
    return math.degrees(math.acos(
        max(-1.0, min(1.0, cos))))


def _duplicates(rows):
    counts = {}
    for row in rows:
        counts[row["id"]] = counts.get(row["id"], 0) + 1
    return sorted(k for k, v in counts.items() if v > 1)


def _by_id(rows):
    out = {}
    for row in rows:
        out.setdefault(row["id"], row)
    return out


def _label(item):
    return str(item.get("label") or "").strip()


def _piece_rows(pieces):
    rows = []
    for index, item in enumerate(pieces or []):
        if not isinstance(item, dict):
            raise ValueError("piece must be a dict")
        pid = str(item.get("id") or "").strip()
        if not pid:
            raise ValueError("piece needs id")
        size = item.get("size", item.get("radius"))
        if isinstance(size, (list, tuple)):
            dims = [_num(v, "piece size") for v in size]
            radius = max(dims) / 2.0 if dims else 0.0
        elif size is None:
            radius = 0.5
        else:
            radius = _num(size, "piece size")
        rows.append({
            "index": index, "id": pid,
            "label": _label(item),
            "kind": str(item.get("kind")
                        or "set").strip().lower(),
            "position": _vec(item.get("position"),
                             "piece position"),
            "radius": round(radius, 6)})
    return rows


def _actor_rows(actors):
    rows = []
    for index, item in enumerate(actors or []):
        if not isinstance(item, dict):
            raise ValueError("actor must be a dict")
        aid = str(item.get("id") or "").strip()
        if not aid:
            raise ValueError("actor needs id")
        rows.append({
            "index": index, "id": aid,
            "label": _label(item),
            "height": round(_num(
                item.get("height", 1.7),
                "actor height"), 6),
            "radius": round(_num(
                item.get("radius", 0.35),
                "actor radius"), 6)})
    return rows


def _mark_rows(marks):
    rows = []
    for index, item in enumerate(marks or []):
        if not isinstance(item, dict):
            raise ValueError("mark must be a dict")
        mid = str(item.get("id") or "").strip()
        if not mid:
            raise ValueError("mark needs id")
        rows.append({
            "index": index, "id": mid,
            "label": _label(item),
            "position": _vec(item.get("position"),
                             "mark position")})
    return rows


def _camera_rows(cameras):
    rows, bad = [], []
    for index, item in enumerate(cameras or []):
        if not isinstance(item, dict):
            raise ValueError("camera must be a dict")
        cid = str(item.get("id") or "").strip()
        if not cid:
            raise ValueError("camera needs id")
        position = _vec(item.get("position"),
                        "camera position")
        look_at = _vec(item.get("look_at"),
                       "camera look_at")
        fov = round(_num(item.get("fov", 50.0),
                         "camera fov"), 6)
        if not BLOCKOUT_FOV_RANGE[0] <= fov \
                <= BLOCKOUT_FOV_RANGE[1] \
                or _norm(_sub(look_at, position)) == 0:
            bad.append(cid)
        rows.append({
            "index": index, "id": cid,
            "label": _label(item),
            "position": position, "look_at": look_at,
            "fov": fov})
    return rows, bad


def _axis_pair(axis, actors_by_id):
    pair = []
    if axis is not None:
        if isinstance(axis, dict):
            pair = [str(axis.get("a") or "").strip(),
                    str(axis.get("b") or "").strip()]
        elif isinstance(axis, (list, tuple)) \
                and len(axis) == 2:
            pair = [str(axis[0] or "").strip(),
                    str(axis[1] or "").strip()]
        else:
            raise ValueError("axis must be a pair")
    unknown = [a for a in pair if a not in actors_by_id]
    return pair, unknown


def _beat_rows(beats, actors_by_id, marks_by_id,
               cameras_by_id, pieces_by_id):
    rows, unknown_refs = [], []
    used_marks, used_cameras, placed = set(), set(), set()
    for index, item in enumerate(beats or []):
        if not isinstance(item, dict):
            raise ValueError("beat must be a dict")
        bid = str(item.get("id") or "").strip()
        if not bid:
            raise ValueError("beat needs id")
        start = round(_num(
            item.get("start_s", item.get("start")),
            "beat start_s"), 6)
        end = round(_num(
            item.get("end_s", item.get("end")),
            "beat end_s"), 6)
        camera = str(item.get("camera") or "").strip()
        if camera:
            used_cameras.add(camera)
            if camera not in cameras_by_id:
                unknown_refs.append(
                    "%s:camera:%s" % (bid, camera))
        placements = {}
        raw_place = item.get("placements") or {}
        if not isinstance(raw_place, dict):
            raise ValueError("placements must be a dict")
        for aid in sorted(raw_place):
            spec = raw_place[aid]
            if isinstance(spec, dict):
                frm = str(spec.get("from")
                          or spec.get("mark") or "").strip()
                to = str(spec.get("to") or frm).strip()
            else:
                frm = to = str(spec or "").strip()
            placements[aid] = {"from": frm, "to": to}
            if aid not in actors_by_id:
                unknown_refs.append(
                    "%s:actor:%s" % (bid, aid))
            else:
                placed.add(aid)
            for mark in (frm, to):
                if mark:
                    used_marks.add(mark)
                if mark not in marks_by_id:
                    unknown_refs.append(
                        "%s:mark:%s" % (bid, mark))
        eyelines = {}
        raw_eye = item.get("eyelines") or {}
        if not isinstance(raw_eye, dict):
            raise ValueError("eyelines must be a dict")
        for aid in sorted(raw_eye):
            target = str(raw_eye[aid] or "").strip()
            eyelines[aid] = target
            if aid not in actors_by_id:
                unknown_refs.append(
                    "%s:eyeline-actor:%s" % (bid, aid))
            if target not in actors_by_id \
                    and target not in pieces_by_id:
                unknown_refs.append(
                    "%s:eyeline-target:%s" % (bid, target))
        rows.append({
            "index": index, "id": bid,
            "label": _label(item),
            "start_s": start, "end_s": end,
            "camera": camera,
            "placements": placements,
            "eyelines": eyelines})
    rows.sort(key=lambda r: (r["start_s"], r["index"]))
    return rows, unknown_refs, used_marks, \
        used_cameras, placed


def _actor_pos(beat, aid, frac, marks_by_id):
    place = beat["placements"].get(aid)
    if place is None:
        return None
    frm = marks_by_id.get(place["from"])
    to = marks_by_id.get(place["to"])
    if frm is None or to is None:
        return None
    return [round(frm["position"][i]
                  + frac * (to["position"][i]
                            - frm["position"][i]), 6)
            for i in range(3)]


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
    return rows, _covered(spans), fast


def _covered(spans):
    covered, cur = 0.0, None
    for start, end in sorted(spans):
        if end <= start:
            continue
        if cur is None or start > cur[1]:
            if cur is not None:
                covered += cur[1] - cur[0]
            cur = [start, end]
        else:
            cur[1] = max(cur[1], end)
    if cur is not None:
        covered += cur[1] - cur[0]
    return covered


def blockout_compile(title, pieces, actors, marks,
                     beats, cameras, duration_s,
                     captions=None, axis=None):
    """Compile a declared stage-blocking contract:
    set pieces, actors and floor marks at 3d positions
    and beats moving actors mark-to-mark under one
    camera setup each become measured moves/speeds,
    collision checks, per-actor frustum samples at
    start/mid/end, axis-of-action side (180-degree
    rule), eyeline/screen-direction continuity,
    near-to-far depth order with occlusion/overlap in
    camera view, and caption coverage/speed.
    Structural problems raise; contract violations are
    measured in stats for the gate."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("blockout title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s out of range")
    for name, value in (("pieces", pieces),
                        ("actors", actors),
                        ("marks", marks),
                        ("beats", beats),
                        ("cameras", cameras),
                        ("captions", captions)):
        _check_list(name, value)

    piece_rows = _piece_rows(pieces)
    actor_rows = _actor_rows(actors)
    mark_rows = _mark_rows(marks)
    camera_rows, bad_cameras = _camera_rows(cameras)
    pieces_by_id = _by_id(piece_rows)
    actors_by_id = _by_id(actor_rows)
    marks_by_id = _by_id(mark_rows)
    cameras_by_id = _by_id(camera_rows)
    axis_pair, unknown_axis = _axis_pair(
        axis, actors_by_id)
    beat_rows, unknown_refs, used_marks, \
        used_cameras, placed_actors = _beat_rows(
            beats, actors_by_id, marks_by_id,
            cameras_by_id, pieces_by_id)

    invalid_beats, overlapping_beats = [], []
    for i, beat in enumerate(beat_rows):
        if beat["start_s"] < 0 \
                or beat["end_s"] <= beat["start_s"] \
                or not beat["camera"] \
                or not beat["placements"]:
            invalid_beats.append(beat["id"])
        if i and beat["start_s"] \
                < beat_rows[i - 1]["end_s"] - 1e-9:
            overlapping_beats.append(beat["id"])

    timeline, axis_sides, eyeline_rows = [], [], []
    depth_rows = []
    axis_crossed, axis_near = [], []
    eyeline_mismatch, eyeline_centre = [], []
    screen_flips, occlusions, overlaps = [], [], []
    out_of_frame, tight_framing = [], []
    small_actors, collisions, fast_moves = [], [], []
    static_actors = set(placed_actors)
    total_move = {a: 0.0 for a in placed_actors}
    last_screen = {}
    established_side = None

    for beat in beat_rows:
        span = beat["end_s"] - beat["start_s"]
        camera = cameras_by_id.get(beat["camera"])
        moves = []
        for aid in sorted(beat["placements"]):
            start_pos = _actor_pos(
                beat, aid, 0.0, marks_by_id)
            end_pos = _actor_pos(
                beat, aid, 1.0, marks_by_id)
            if start_pos is None or end_pos is None:
                continue
            dist = _norm(_sub(end_pos, start_pos))
            speed = dist / span if span > 0 else 0.0
            moves.append({
                "actor": aid,
                "from_mark": beat["placements"][aid]["from"],
                "to_mark": beat["placements"][aid]["to"],
                "from_position": start_pos,
                "to_position": end_pos,
                "distance": round(dist, 6),
                "speed_mps": round(speed, 6)})
            total_move[aid] = total_move.get(aid, 0.0) + dist
            if dist > 1e-9:
                static_actors.discard(aid)
            if speed > BLOCKOUT_FAST_MPS:
                fast_moves.append("%s:%s" % (beat["id"], aid))
        for frac in (0.0, 0.5, 1.0):
            placed = [(aid, _actor_pos(
                beat, aid, frac, marks_by_id))
                for aid in sorted(beat["placements"])]
            placed = [(a, p) for a, p in placed
                      if p is not None
                      and a in actors_by_id]
            for i in range(len(placed)):
                for j in range(i + 1, len(placed)):
                    a_id, a_pos = placed[i]
                    b_id, b_pos = placed[j]
                    gap = _norm(_sub(a_pos, b_pos))
                    need = actors_by_id[a_id]["radius"] \
                        + actors_by_id[b_id]["radius"]
                    if gap < need:
                        collisions.append(
                            "%s:%s+%s" % (beat["id"],
                                          a_id, b_id))
        samples, depth = [], []
        if camera is not None:
            view = _sub(camera["look_at"],
                        camera["position"])
            # camera right = forward x world-up, xz part
            right = [-view[2], 0.0, view[0]]
            rnorm = _norm(right) or 1.0
            right = [v / rnorm for v in right]
            for aid in sorted(beat["placements"]):
                actor = actors_by_id.get(aid)
                if actor is None:
                    continue
                for frac in (0.0, 0.5, 1.0):
                    pos = _actor_pos(
                        beat, aid, frac, marks_by_id)
                    if pos is None:
                        continue
                    centre = [pos[0],
                              pos[1] + actor["height"] / 2.0,
                              pos[2]]
                    to_actor = _sub(centre,
                                    camera["position"])
                    distance = _norm(to_actor)
                    angle = _angle_deg(view, to_actor)
                    angular_h = 2.0 * math.degrees(
                        math.atan2(
                            actor["height"] / 2.0,
                            max(distance, 1e-9)))
                    samples.append({
                        "actor": aid, "frac": frac,
                        "t": round(beat["start_s"]
                                   + frac * span, 6),
                        "position": pos,
                        "distance": round(distance, 6),
                        "height_delta": round(
                            camera["position"][1]
                            - centre[1], 6),
                        "angle_deg": round(angle, 6),
                        "half_fov_deg": round(
                            camera["fov"] / 2.0, 6),
                        "in_frustum": angle
                        <= camera["fov"] / 2.0,
                        "angular_height_deg": round(
                            angular_h, 6)})
                    if angle > camera["fov"] / 2.0:
                        out_of_frame.append(
                            "%s:%s" % (beat["id"], aid))
                    elif angle > BLOCKOUT_TIGHT \
                            * camera["fov"] / 2.0:
                        tight_framing.append(
                            "%s:%s" % (beat["id"], aid))
                    if angular_h < BLOCKOUT_SMALL_DEG:
                        small_actors.append(
                            "%s:%s" % (beat["id"], aid))
            mid = {}
            for aid in sorted(beat["placements"]):
                pos = _actor_pos(
                    beat, aid, 0.5, marks_by_id)
                if pos is not None and aid in actors_by_id:
                    mid[aid] = pos
            entities = []
            for aid, pos in sorted(mid.items()):
                entities.append((
                    aid, "actor", pos,
                    actors_by_id[aid]["radius"]))
            for piece in piece_rows:
                entities.append((
                    piece["id"], piece["kind"],
                    piece["position"], piece["radius"]))
            for eid, kind, pos, radius in entities:
                depth.append({
                    "id": eid, "kind": kind,
                    "distance": round(_norm(_sub(
                        pos, camera["position"])), 6),
                    "radius": radius,
                    "position": list(pos)})
            depth.sort(key=lambda r: (r["distance"],
                                      r["id"]))
            for i in range(len(depth)):
                for j in range(i + 1, len(depth)):
                    near, far = depth[i], depth[j]
                    if far["kind"] != "actor":
                        continue
                    sep = _angle_deg(
                        _sub(near["position"],
                             camera["position"]),
                        _sub(far["position"],
                             camera["position"]))
                    near_ang = math.degrees(math.atan2(
                        max(near["radius"], 0.0),
                        max(near["distance"], 1e-9)))
                    far_ang = math.degrees(math.atan2(
                        max(far["radius"], 0.0),
                        max(far["distance"], 1e-9)))
                    if sep < near_ang + far_ang:
                        tag = "%s:%s>%s" % (
                            beat["id"], near["id"],
                            far["id"])
                        if sep < near_ang:
                            occlusions.append(tag)
                        else:
                            overlaps.append(tag)
            if len(axis_pair) == 2 and not unknown_axis:
                a_pos = _actor_pos(
                    beat, axis_pair[0], 0.5, marks_by_id)
                b_pos = _actor_pos(
                    beat, axis_pair[1], 0.5, marks_by_id)
                if a_pos is not None and b_pos is not None:
                    axis_vec = [b_pos[0] - a_pos[0],
                                b_pos[2] - a_pos[2]]
                    rel = [camera["position"][0] - a_pos[0],
                           camera["position"][2] - a_pos[2]]
                    cross = axis_vec[1] * rel[0] \
                        - axis_vec[0] * rel[1]
                    denom = (_norm([axis_vec[0], 0,
                                    axis_vec[1]])
                             * _norm([rel[0], 0, rel[1]]))
                    sine = cross / denom if denom else 0.0
                    side = ("left" if cross > 0 else
                            "right" if cross < 0
                            else "on-axis")
                    axis_sides.append({
                        "beat": beat["id"],
                        "camera": beat["camera"],
                        "side": side,
                        "sine": round(sine, 6)})
                    if abs(sine) < BLOCKOUT_AXIS_NEAR:
                        axis_near.append(beat["id"])
                    elif established_side is None:
                        established_side = side
                    elif side != established_side:
                        axis_crossed.append(beat["id"])
            for aid in sorted(beat["eyelines"]):
                target = beat["eyelines"][aid]
                a_pos = _actor_pos(
                    beat, aid, 0.5, marks_by_id)
                if target in actors_by_id:
                    t_pos = _actor_pos(
                        beat, target, 0.5, marks_by_id)
                elif target in pieces_by_id:
                    t_pos = pieces_by_id[target]["position"]
                else:
                    t_pos = None
                if a_pos is None or t_pos is None:
                    continue
                gaze = _sub(t_pos, a_pos)
                gn = _norm([gaze[0], 0, gaze[2]]) or 1.0
                dot = (gaze[0] * right[0]
                       + gaze[2] * right[2]) / gn
                direction = (
                    "right" if dot
                    > BLOCKOUT_EYELINE_CENTRE else
                    "left" if dot
                    < -BLOCKOUT_EYELINE_CENTRE
                    else "centre")
                eyeline_rows.append({
                    "beat": beat["id"], "actor": aid,
                    "target": target,
                    "screen_direction": direction,
                    "dot": round(dot, 6)})
                if direction == "centre":
                    eyeline_centre.append(
                        "%s:%s" % (beat["id"], aid))
                prev = last_screen.get((aid, target))
                if prev and direction != "centre" \
                        and prev != direction:
                    screen_flips.append(
                        "%s:%s" % (beat["id"], aid))
                if direction != "centre":
                    last_screen[(aid, target)] = direction
            pair_dirs = {}
            for row in eyeline_rows:
                if row["beat"] == beat["id"]:
                    pair_dirs[row["actor"]] = \
                        row["screen_direction"]
            if len(axis_pair) == 2:
                da = pair_dirs.get(axis_pair[0])
                db = pair_dirs.get(axis_pair[1])
                if da and db and da == db \
                        and da != "centre":
                    eyeline_mismatch.append(beat["id"])
        timeline.append({
            "beat": beat["id"], "label": beat["label"],
            "start_s": beat["start_s"],
            "end_s": beat["end_s"],
            "camera": beat["camera"],
            "moves": moves, "samples": samples,
            "depth_order": [r["id"] for r in depth]})
        depth_rows.append({"beat": beat["id"],
                           "order": depth})

    caption_rows, covered, fast_captions = \
        _caption_rows(captions, duration)
    beat_covered = _covered([
        (max(0.0, b["start_s"]),
         min(duration, b["end_s"])) for b in beat_rows])

    labels = {}
    for row in piece_rows + actor_rows + mark_rows \
            + camera_rows + beat_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "axis": list(axis_pair),
        "pieces": piece_rows, "actors": actor_rows,
        "marks": mark_rows, "beats": beat_rows,
        "cameras": camera_rows,
        "timeline": timeline,
        "axis_sides": axis_sides,
        "eyelines": eyeline_rows,
        "depth": depth_rows,
        "captions": caption_rows,
        "stats": {
            "pieces": len(piece_rows),
            "actors": len(actor_rows),
            "marks": len(mark_rows),
            "beats": len(beat_rows),
            "cameras": len(camera_rows),
            "placements": sum(
                len(b["placements"]) for b in beat_rows),
            "unknown_piece_kinds": [
                r["id"] for r in piece_rows
                if r["kind"] not in BLOCKOUT_PIECE_KINDS],
            "bad_sizes": [r["id"] for r in piece_rows
                          if r["radius"] <= 0] + [
                r["id"] for r in actor_rows
                if r["height"] <= 0 or r["radius"] <= 0],
            "bad_cameras": sorted(set(bad_cameras)),
            "duplicate_pieces": _duplicates(piece_rows),
            "duplicate_actors": _duplicates(actor_rows),
            "duplicate_marks": _duplicates(mark_rows),
            "duplicate_beats": _duplicates(beat_rows),
            "duplicate_cameras": _duplicates(camera_rows),
            "unknown_refs": sorted(set(unknown_refs)),
            "unknown_axis": unknown_axis,
            "invalid_beats": invalid_beats,
            "overlapping_beats": overlapping_beats,
            "timeline_outside": any(
                b["end_s"] > duration + 1e-9
                for b in beat_rows),
            "beat_coverage": round(
                beat_covered / duration, 6),
            "axis_side": established_side,
            "axis_crossed": axis_crossed,
            "axis_near": axis_near,
            "eyeline_mismatch": eyeline_mismatch,
            "eyeline_centre": eyeline_centre,
            "screen_flips": screen_flips,
            "occlusions": sorted(set(occlusions)),
            "overlaps": sorted(set(overlaps)),
            "out_of_frame": sorted(set(out_of_frame)),
            "tight_framing": sorted(set(tight_framing)),
            "small_actors": sorted(set(small_actors)),
            "collisions": sorted(set(collisions)),
            "fast_moves": sorted(set(fast_moves)),
            "static_actors": sorted(static_actors),
            "total_move": {k: round(v, 6) for k, v
                           in sorted(total_move.items())},
            "unused_marks": [r["id"] for r in mark_rows
                             if r["id"] not in used_marks],
            "unused_cameras": [r["id"]
                               for r in camera_rows
                               if r["id"]
                               not in used_cameras],
            "unplaced_actors": [r["id"]
                                for r in actor_rows
                                if r["id"]
                                not in placed_actors],
            "unlabelled": [r["id"] for r in
                           piece_rows + actor_rows
                           + mark_rows + camera_rows
                           + beat_rows if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "no_pieces": not piece_rows,
            "no_actors": not actor_rows,
            "no_marks": not mark_rows,
            "no_beats": not beat_rows,
            "no_cameras": not camera_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def blockout_at(title, pieces, actors, marks, beats,
                cameras, duration_s, time_s, **kwargs):
    """Active beat + interpolated actor positions +
    camera setup at one time; out-of-range refused."""
    req = blockout_compile(title, pieces, actors, marks,
                           beats, cameras, duration_s,
                           **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    active = None
    for entry in req["timeline"]:
        if entry["start_s"] <= t < entry["end_s"] or (
                t == req["duration_s"]
                and entry["end_s"] == req["duration_s"]
                and entry["start_s"] < t):
            active = entry
    if active is None:
        return {"t": round(t, 6), "beat": None,
                "camera": None, "positions": {},
                "depth_order": [], "progress": 0.0}
    span = active["end_s"] - active["start_s"]
    frac = (t - active["start_s"]) / span if span else 0.0
    positions = {}
    for move in active["moves"]:
        positions[move["actor"]] = [
            round(move["from_position"][i]
                  + frac * (move["to_position"][i]
                            - move["from_position"][i]), 6)
            for i in range(3)]
    return {"t": round(t, 6), "beat": active["beat"],
            "camera": active["camera"] or None,
            "positions": positions,
            "depth_order": list(active["depth_order"]),
            "progress": round(frac, 6)}


def blockout_chapters_text(title, pieces, actors, marks,
                           beats, cameras, duration_s,
                           **kwargs):
    """One chapter line per blocking beat + continuity."""
    req = blockout_compile(title, pieces, actors, marks,
                           beats, cameras, duration_s,
                           **kwargs)
    sides = {r["beat"]: r for r in req["axis_sides"]}
    rows = []
    for entry in req["timeline"]:
        side = sides.get(entry["beat"])
        moves = ",".join(
            "%s:%s>%s" % (m["actor"], m["from_mark"],
                          m["to_mark"])
            for m in entry["moves"])
        rows.append(
            "beat %s %.3f..%.3fs camera %s axis %s "
            "depth %s moves %s %s"
            % (entry["beat"], entry["start_s"],
               entry["end_s"], entry["camera"] or "none",
               side["side"] if side else "-",
               ">".join(entry["depth_order"]) or "none",
               moves or "none", entry["label"]))
    for row in req["eyelines"]:
        rows.append(
            "eyeline %s %s>%s screen %s"
            % (row["beat"], row["actor"], row["target"],
               row["screen_direction"]))
    return "\n".join(rows) + "\n"


def blockout_manifest_text(title, pieces, actors, marks,
                           beats, cameras, duration_s,
                           **kwargs):
    """Blocking manifest with stage/continuity counts."""
    req = blockout_compile(title, pieces, actors, marks,
                           beats, cameras, duration_s,
                           **kwargs)
    st = req["stats"]
    rows = ["# blockout %s %.3fs %d pieces %d actors "
            "%d marks %d beats %d cameras axis %s "
            "side %s captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["pieces"], st["actors"], st["marks"],
               st["beats"], st["cameras"],
               ">".join(req["axis"]) or "none",
               st["axis_side"] or "none",
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["pieces"]:
        rows.append(
            "piece %s %s pos %s radius %.2f %s"
            % (row["id"], row["kind"], row["position"],
               row["radius"], row["label"]))
    for row in req["actors"]:
        rows.append(
            "actor %s height %.2f radius %.2f "
            "moved %.2fm %s"
            % (row["id"], row["height"], row["radius"],
               st["total_move"].get(row["id"], 0.0),
               row["label"]))
    for row in req["marks"]:
        rows.append("mark %s pos %s %s"
                    % (row["id"], row["position"],
                       row["label"]))
    for row in req["cameras"]:
        rows.append(
            "camera %s pos %s look %s fov %.1f %s"
            % (row["id"], row["position"], row["look_at"],
               row["fov"], row["label"]))
    for entry in req["timeline"]:
        rows.append(
            "beat %s %.3f..%.3fs camera %s depth %s"
            % (entry["beat"], entry["start_s"],
               entry["end_s"], entry["camera"] or "none",
               ">".join(entry["depth_order"]) or "none"))
    rows.append(
        "axis-crossed %s eyeline-mismatch %s "
        "occlusions %s collisions %s"
        % (st["axis_crossed"] or "none",
           st["eyeline_mismatch"] or "none",
           st["occlusions"] or "none",
           st["collisions"] or "none"))
    return "\n".join(rows) + "\n"


def _stage_map(req, y0):
    """Top-down mapping fitted to pieces/marks/cameras."""
    points = [r["position"] for r in req["pieces"]]
    points += [r["position"] for r in req["marks"]]
    for cam in req["cameras"]:
        points.append(cam["position"])
        points.append(cam["look_at"])
    xs = [p[0] for p in points] or [0.0]
    zs = [p[2] for p in points] or [0.0]
    span_x = max(max(xs) - min(xs), 1.0)
    span_z = max(max(zs) - min(zs), 1.0)
    scale = min(560.0 / span_x, 300.0 / span_z)

    def _px(pos):
        return (80 + (pos[0] - min(xs)) * scale,
                y0 + (pos[2] - min(zs)) * scale)
    return _px, scale


def blockout_png_bytes(title, pieces, actors, marks,
                       beats, cameras, duration_s,
                       **kwargs):
    """Top-down stage sheet: pieces, marks, actor paths,
    cameras and the beat timeline."""
    from PIL import Image, ImageDraw
    req = blockout_compile(title, pieces, actors, marks,
                           beats, cameras, duration_s,
                           **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "blockout %s: %d pieces %d actors %d marks "
              "%d beats %d cameras axis %s"
              % (req["title"], st["pieces"], st["actors"],
                 st["marks"], st["beats"], st["cameras"],
                 st["axis_side"] or "none"),
              fill=(240, 240, 245))
    _px, scale = _stage_map(req, 100)
    draw.rectangle([40, 60, 700, 450],
                   outline=(200, 200, 215), width=2)
    for i, row in enumerate(req["pieces"][:24]):
        cx, cy = _px(row["position"])
        r = min(max(row["radius"] * scale, 6), 30)
        draw.rectangle([cx - r, cy - r, cx + r, cy + r],
                       fill=_PALETTE_RGB[
                           i % len(_PALETTE_RGB)])
        draw.text((cx + r + 3, cy - 6), row["id"][:12],
                  fill=(230, 230, 238))
    for row in req["marks"][:32]:
        cx, cy = _px(row["position"])
        draw.line([cx - 6, cy, cx + 6, cy],
                  fill=(240, 240, 245), width=2)
        draw.line([cx, cy - 6, cx, cy + 6],
                  fill=(240, 240, 245), width=2)
        draw.text((cx + 8, cy + 4), row["id"][:12],
                  fill=(180, 180, 195))
    actor_index = {r["id"]: i
                   for i, r in enumerate(req["actors"])}
    for entry in req["timeline"]:
        for move in entry["moves"]:
            colour = _PALETTE_RGB[actor_index.get(
                move["actor"], 0) % len(_PALETTE_RGB)]
            x0, y0 = _px(move["from_position"])
            x1, y1 = _px(move["to_position"])
            draw.line([x0, y0, x1, y1], fill=colour,
                      width=3)
            draw.ellipse([x1 - 6, y1 - 6, x1 + 6, y1 + 6],
                         fill=colour)
    for i, cam in enumerate(req["cameras"][:8]):
        colour = _PALETTE_RGB[(i + 3) % len(_PALETTE_RGB)]
        cx, cy = _px(cam["position"])
        lx, ly = _px(cam["look_at"])
        draw.line([cx, cy, lx, ly], fill=colour, width=1)
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5],
                     fill=colour)
        draw.text((cx + 8, cy - 6), cam["id"][:12],
                  fill=colour)
    y = 64
    for entry in req["timeline"][:14]:
        draw.text((730, y),
                  "%s %.1f..%.1fs %s"
                  % (entry["beat"], entry["start_s"],
                     entry["end_s"], entry["camera"]),
                  fill=(230, 230, 238))
        y += 22
    total = max(req["duration_s"], 0.001)
    draw.rectangle([30, 470, 1070, 520],
                   fill=(40, 40, 52))
    for i, entry in enumerate(req["timeline"]):
        tx0 = 30 + 1040 * entry["start_s"] / total
        tx1 = 30 + 1040 * entry["end_s"] / total
        if tx1 - tx0 < 2:
            continue
        draw.rectangle(
            [tx0, 474, max(tx1 - 2, tx0 + 2), 516],
            fill=_PALETTE_RGB[i % len(_PALETTE_RGB)])
        if tx1 - tx0 > 52:
            draw.text((tx0 + 4, 488),
                      entry["beat"][:12],
                      fill=(20, 20, 28))
    notes = [
        "depth %s" % " | ".join(
            ">".join(e["depth_order"])
            for e in req["timeline"])[:74],
        "axis-crossed %s eyeline-mismatch %s "
        "occlusions %s captions %.0f%%"
        % (st["axis_crossed"] or "none",
           st["eyeline_mismatch"] or "none",
           st["occlusions"] or "none",
           100 * st["caption_coverage"]),
        "blockout sha %s" % req["sha256"][:16]]
    y = 540
    for note in notes:
        draw.text((30, y), note[:78],
                  fill=(180, 240, 200))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def blockout_svg_text(title, pieces, actors, marks,
                      beats, cameras, duration_s,
                      **kwargs):
    """Top-down stage + actor paths + beats as SVG."""
    req = blockout_compile(title, pieces, actors, marks,
                           beats, cameras, duration_s,
                           **kwargs)
    st = req["stats"]
    _px, scale = _stage_map(req, 80)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="520">',
           '<rect width="1100" height="520" '
           'fill="#181820"/>',
           '<rect id="stage" x="40" y="40" width="660" '
           'height="390" fill="none" stroke="#c8c8d7"/>']
    for i, row in enumerate(req["pieces"][:24]):
        cx, cy = _px(row["position"])
        r = min(max(row["radius"] * scale, 6), 30)
        out.append(
            '<rect id="piece-%s" x="%.1f" y="%.1f" '
            'width="%.1f" height="%.1f" fill="%s"/>'
            % (row["id"], cx - r, cy - r, 2 * r, 2 * r,
               _PALETTE_HEX[i % len(_PALETTE_HEX)]))
        out.append(
            '<text x="%.1f" y="%.1f" fill="#e6e6ee" '
            'font-size="11">%s</text>'
            % (cx + r + 3, cy + 4, row["id"]))
    for row in req["marks"][:32]:
        cx, cy = _px(row["position"])
        out.append(
            '<circle id="mark-%s" cx="%.1f" cy="%.1f" '
            'r="4" fill="#f0f0f5"/>'
            % (row["id"], cx, cy))
        out.append(
            '<text x="%.1f" y="%.1f" fill="#b4b4c3" '
            'font-size="11">%s</text>'
            % (cx + 7, cy + 4, row["id"]))
    actor_index = {r["id"]: i
                   for i, r in enumerate(req["actors"])}
    for entry in req["timeline"]:
        for move in entry["moves"]:
            colour = _PALETTE_HEX[actor_index.get(
                move["actor"], 0) % len(_PALETTE_HEX)]
            x0, y0 = _px(move["from_position"])
            x1, y1 = _px(move["to_position"])
            out.append(
                '<line id="path-%s-%s" x1="%.1f" '
                'y1="%.1f" x2="%.1f" y2="%.1f" '
                'stroke="%s" stroke-width="3"/>'
                % (entry["beat"], move["actor"],
                   x0, y0, x1, y1, colour))
    for i, cam in enumerate(req["cameras"][:8]):
        colour = _PALETTE_HEX[(i + 3) % len(_PALETTE_HEX)]
        cx, cy = _px(cam["position"])
        lx, ly = _px(cam["look_at"])
        out.append(
            '<line id="view-%s" x1="%.1f" y1="%.1f" '
            'x2="%.1f" y2="%.1f" stroke="%s"/>'
            % (cam["id"], cx, cy, lx, ly, colour))
        out.append(
            '<circle id="camera-%s" cx="%.1f" '
            'cy="%.1f" r="6" fill="%s"/>'
            % (cam["id"], cx, cy, colour))
    y = 60
    for entry in req["timeline"][:14]:
        out.append(
            '<text x="730" y="%d" fill="#e6e6ee" '
            'font-size="11">%s %.1f..%.1fs %s</text>'
            % (y, entry["beat"], entry["start_s"],
               entry["end_s"], entry["camera"]))
        y += 20
    out.append(
        '<text x="30" y="490" fill="#b4f0c8" '
        'font-size="13">blockout %s: %d pieces, %d '
        'actors, %d marks, %d beats, axis %s</text>'
        % (req["title"], st["pieces"], st["actors"],
           st["marks"], st["beats"],
           st["axis_side"] or "none"))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "axis": d.get("axis")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("blockout-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence")
                  or "").strip().lower()
    if licence != "contract-only":
        add("blockout-licence", "error",
            "licence %r is not contract-only "
            "(Blockout Apache-2.0 per comparison "
            "listing only, licence unverified; host "
            "outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = blockout_compile(
            d.get("title"), d.get("pieces"),
            d.get("actors"), d.get("marks"),
            d.get("beats"), d.get("cameras"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("blockout-invalid-input", "error", str(exc),
            "declare blocking the compiler can hold",
            "stage")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"pieces": st["pieces"],
                 "actors": st["actors"],
                 "marks": st["marks"],
                 "beats": st["beats"],
                 "cameras": st["cameras"],
                 "axis_side": st["axis_side"],
                 "sha256": proof["sha256"]}
        if st["no_pieces"] or st["no_actors"] \
                or st["no_marks"] or st["no_beats"] \
                or st["no_cameras"]:
            add("blockout-empty-stage", "error",
                "pieces %d actors %d marks %d beats %d "
                "cameras %d declared"
                % (st["pieces"], st["actors"],
                   st["marks"], st["beats"],
                   st["cameras"]),
                "declare pieces, actors, marks, beats "
                "and cameras", "stage")
        if st["duplicate_pieces"] \
                or st["duplicate_actors"] \
                or st["duplicate_marks"] \
                or st["duplicate_beats"] \
                or st["duplicate_cameras"]:
            add("blockout-duplicate-id", "error",
                "duplicate piece(s) %s actor(s) %s "
                "mark(s) %s beat(s) %s camera(s) %s"
                % (st["duplicate_pieces"],
                   st["duplicate_actors"],
                   st["duplicate_marks"],
                   st["duplicate_beats"],
                   st["duplicate_cameras"]),
                "one id per stage item", "stage")
        if st["unknown_piece_kinds"] or st["bad_sizes"]:
            add("blockout-bad-stage-item", "error",
                "unknown piece kind %s bad size %s"
                % (st["unknown_piece_kinds"],
                   st["bad_sizes"]),
                "use known kinds and positive sizes",
                "stage")
        if st["bad_cameras"]:
            add("blockout-bad-camera", "error",
                "camera(s) with bad fov or "
                "look_at==position: %s"
                % (st["bad_cameras"],),
                "declare sane camera setups", "cameras")
        if st["unknown_refs"] or st["unknown_axis"]:
            add("blockout-unknown-ref", "error",
                "beat reference(s) %s axis %s"
                % (st["unknown_refs"],
                   st["unknown_axis"]),
                "point beats at declared actors, marks, "
                "cameras and axis pair", "blocking")
        if st["invalid_beats"] or st["overlapping_beats"]:
            add("blockout-invalid-beat", "error",
                "beat(s) invalid %s overlapping %s"
                % (st["invalid_beats"],
                   st["overlapping_beats"]),
                "beats need camera, placements and "
                "0 <= start < end, in order", "blocking")
        if st["collisions"]:
            add("blockout-collision", "error",
                "actors collide in %s"
                % (st["collisions"],),
                "separate the marks", "blocking")
        if st["axis_crossed"]:
            add("blockout-axis-crossed", "error",
                "camera crosses the axis of action "
                "in beat(s) %s" % (st["axis_crossed"],),
                "stay on the established side "
                "(180-degree rule)", "continuity")
        if st["eyeline_mismatch"]:
            add("blockout-eyeline-mismatch", "error",
                "axis pair eyelines read the same "
                "screen direction in beat(s) %s"
                % (st["eyeline_mismatch"],),
                "eyelines across a pair read opposite",
                "continuity")
        if st["screen_flips"]:
            add("blockout-screen-flip", "error",
                "screen direction flips for %s"
                % (st["screen_flips"],),
                "keep screen direction or re-block",
                "continuity")
        if st["occlusions"]:
            add("blockout-occluded", "error",
                "placed actor occluded in %s"
                % (st["occlusions"],),
                "move the occluder or the camera",
                "depth")
        if st["out_of_frame"]:
            add("blockout-out-of-frame", "error",
                "actor outside the frustum in %s"
                % (st["out_of_frame"],),
                "aim or widen the camera", "cameras")
        if st["timeline_outside"]:
            add("blockout-timeline-outside", "error",
                "beats run outside the %.3fs piece"
                % (proof["duration_s"],),
                "keep beats inside the duration",
                "blocking")
        if st["caption_coverage"] < 0.5:
            add("blockout-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("blockout-unlabelled", "warning",
                "unlabelled id(s) %s"
                % (st["unlabelled"],),
                "label every stage item", "stage")
        if st["axis_near"]:
            add("blockout-axis-near", "warning",
                "camera near the axis line in beat(s) %s"
                % (st["axis_near"],),
                "commit to one side of the axis",
                "continuity")
        if st["eyeline_centre"]:
            add("blockout-eyeline-centre", "warning",
                "eyeline reads centre for %s"
                % (st["eyeline_centre"],),
                "give the gaze a screen direction",
                "continuity")
        if st["overlaps"]:
            add("blockout-overlap", "warning",
                "depth overlap in camera view: %s"
                % (st["overlaps"],),
                "separate silhouettes in depth", "depth")
        if st["tight_framing"]:
            add("blockout-tight-framing", "warning",
                "actor near the frustum edge in %s"
                % (st["tight_framing"],),
                "give the actor headroom", "cameras")
        if st["small_actors"]:
            add("blockout-small-actor", "warning",
                "actor under 2 degrees in %s"
                % (st["small_actors"],),
                "move closer or zoom in", "cameras")
        if st["fast_moves"]:
            add("blockout-fast-move", "warning",
                "actor moves over 3 m/s in %s"
                % (st["fast_moves"],),
                "slow the cross or lengthen the beat",
                "blocking")
        if st["static_actors"]:
            add("blockout-static-actor", "warning",
                "actor(s) never move: %s"
                % (st["static_actors"],),
                "block a cross or accept stillness",
                "blocking")
        if st["unused_marks"] or st["unused_cameras"] \
                or st["unplaced_actors"]:
            add("blockout-unused", "warning",
                "unused mark(s) %s camera(s) %s "
                "unplaced actor(s) %s"
                % (st["unused_marks"],
                   st["unused_cameras"],
                   st["unplaced_actors"]),
                "use or drop declared stage items",
                "stage")
        if st["duplicate_labels"]:
            add("blockout-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_labels"],),
                "one label per stage item", "stage")
        if st["beats"] and not st["timeline_outside"] \
                and st["beat_coverage"] < 0.99:
            add("blockout-beat-gap", "warning",
                "beats cover only %.0f%% of the piece"
                % (100 * st["beat_coverage"]),
                "fill the duration or accept stillness",
                "blocking")
        if st["fast_captions"]:
            add("blockout-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("blockout-rendered-mismatch",
                    "error",
                    "rendered blockout compile "
                    "differs from blockout_compile "
                    "output",
                    "ship blockout_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in BLOCKOUT_STATUSES:
        add("blockout-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("blockout-output-failed", "error",
            "blockout marked failed",
            "recompile the blocking; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "blockout", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "blockout",
        ("board", "licence", "title", "pieces",
         "actors", "marks", "beats", "cameras",
         "duration_s"),
        _compile_kwargs)


def blockout_plan(d):
    """Plan the blockout gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "pieces", "actors", "marks", "beats", "cameras",
    "duration_s", "captions", "axis", "rendered":
    <blockout_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("blockout", _normalise,
                      _evaluate, d)


def blockout_check(plan):
    """Validate a :func:`blockout_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("blockout", "a",
                       _evaluate,
                       blockout_coverage, plan)


def blockout_report(plan):
    """Gate result + per-code counts for one blocking."""
    return _gate_report(blockout_check,
                        blockout_text, plan)


def blockout_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("blockout",
                      blockout_check, plan)


def blockout_coverage():
    """The seven blockout guarantees, all enforced,
    plus honest pipeline coverage: this module compiles
    the declared stage blocking itself (mark-to-mark
    moves, axis side, eyeline/screen direction, depth
    order/overlap, caption coverage); the blocking
    host (Blockout Apache-2.0 per comparison listing
    only, licence unverified, contract only), 3d
    viewport, rendering and host file write stay
    outside."""
    return _gate_coverage(
        BLOCKOUT_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("stage", "covered",
             "pieces, actors, marks, positions"),
            ("blocking", "covered",
             "mark-to-mark moves, speed, collision"),
            ("cameras", "covered",
             "setup per beat, frustum, distance"),
            ("continuity", "covered",
             "axis side, eyeline, screen direction"),
            ("depth", "covered",
             "near-to-far order, overlap, occlusion"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    pieces, actors, marks, beats, cameras,
    duration_s} فيُجمَّع البناء هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "blockout needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("pieces") is None \
                or bundle.get("actors") is None \
                or bundle.get("marks") is None \
                or bundle.get("beats") is None \
                or bundle.get("cameras") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "blockout needs rendered, or "
                "title+pieces+actors+marks+beats"
                "+cameras+duration_s")
        bundle["rendered"] = blockout_compile(
            bundle["title"], bundle["pieces"],
            bundle["actors"], bundle["marks"],
            bundle["beats"], bundle["cameras"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = blockout_report(blockout_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة الحجب المسرحي: مسرح معلن بقطع ديكور "
        "وممثلين وعلامات أرضية وضربات تنقل الممثلين "
        "من علامة إلى علامة تحت إعداد كاميرا لكل "
        "ضربة يُجمَّع إلى حركات وسرعات وتصادم وإطالة "
        "إطار وجانب محور الحركة قاعدة 180 وخطوط نظر "
        "واتجاه شاشة وترتيب عمق وحجب وتراكب، وعبور "
        "المحور واختلاف خط النظر وانقلاب الاتجاه "
        "والمحجوب وخارج الإطار يحظرون، وورقة مسرح "
        "علوية PNG ومخطط SVG وفصول وبيان قبل الشحن "
        "(blockout blocking stage marks beats axis "
        "eyeline screen direction depth occlusion "
        "continuity camera setup)",
        "board{name}, licence, title, pieces, "
        "actors, marks, beats, cameras, duration_s, "
        "captions?, axis?, rendered? | "
        "title+pieces+actors+marks+beats+cameras"
        "+duration_s, accepted?"),
}
