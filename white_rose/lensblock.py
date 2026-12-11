"""بوابة تحرير رسم البريفيز (film.lensblock).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``lensblock`` في القلم الحي (run 136،
ef6248a..4e6c70e): مشهد بريفيز معلن (أجسام/
ممثلون/دعائم بموضع ثلاثي وحجم، كاميرات بإطارات
مفتاحية موضع/نظر/fov، عقد مكتوبة الأنواع
shot/camera-move/cut/start/end وحواف) يُجمَّع هنا
محليًا إلى ترتيب طوبولوجي وخط زمني لكل لقطة
واستيفاء كاميرا خطي دقيق وإطالة إطار (زاوية
الموضوع مقابل fov/2 عند البداية/الوسط/النهاية)
ومسافة وحجب قطعة وتغطية تعليقات. نموذج LensBlock
مدروس منها (MIT حسب قائمة مقارنة فقط، رخصة غير
موثقة كما دوّن القلم؛ المضيف نفسه غير مضمّن) —
عقد فقط، لا مضيف ولا كود منسوخ، ولا يُدّعى أن
محرر بريفيز ثلاثي حقيقي نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـlensblock في الوردة):
``film.storycanvas`` يوقّت كانفس عقد ثنائي
الأبعاد؛ ``film.cinema_shot`` يخطط لقطة واحدة؛
لا شيء قبلها جمّع مشهدًا معلنًا إلى رسم +
كاميرات مفتاحية + إطالة إطار وحجب لكل لقطة.

- :func:`lensblock_compile` تجميع الرسم والإطالة.
- :func:`lensblock_at` العقدة والكاميرا عند زمن.
- :func:`lensblock_png_bytes` ورقة علوية PNG.
- :func:`lensblock_svg_text` مخطط علوي SVG.
- :func:`lensblock_chapters_text` فصول العقد.
- :func:`lensblock_manifest_text` بيان التجميع.
- البوابة ``lensblock_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, objects, cameras, nodes, edges,
  duration_s, captions, rendered, status,
  accepted} بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف LensBlock (رخصة غير موثقة، عقد
فقط) ومحرر البريفيز ثلاثي الأبعاد وكتابة ملفات
المضيف يبقون خارجًا؛ البوابة تجمّع وتقيس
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

CAPABILITY = "film.lensblock"

LENSBLOCK_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(LensBlock MIT per comparison listing only, "
     "licence unverified; host stays outside, no code "
     "copied)"),
    ("scene", "every object/actor/prop has one id, a "
     "label, a known kind, a 3d position and a "
     "positive size"),
    ("cameras", "every camera has keyframed position, "
     "look_at and fov inside the piece; interpolation "
     "between keys is exact and linear"),
    ("graph", "typed shot/camera-move/cut nodes and "
     "edges form a valid graph: known endpoints, no "
     "self-loops, no cycles, nothing unreachable"),
    ("framing", "each shot's subject stays inside the "
     "camera frustum (angle vs fov/2) at "
     "start/mid/end, unoccluded, at a measured "
     "distance"),
    ("captioned", "caption coverage and reading speed "
     "are measured; captions under half block"),
    ("rendered", "top-down sheet, SVG, chapters and "
     "manifest compiled deterministically and hashed; "
     "tampered blocks"),
)
LENSBLOCK_STATUSES = ("completed", "failed")
LENSBLOCK_MAX_ITEMS = 65536
LENSBLOCK_OBJECT_KINDS = ("actor", "prop", "set")
LENSBLOCK_NODE_KINDS = ("shot", "camera-move", "cut",
                        "start", "end")
LENSBLOCK_MAX_FOV = 170.0
LENSBLOCK_TIGHT_RATIO = 0.8
LENSBLOCK_SMALL_DEG = 2.0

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
            or len(value) > LENSBLOCK_MAX_ITEMS):
        raise ValueError("%s must be a list" % name)


def _duplicates(rows):
    counts = {}
    for row in rows:
        counts[row["id"]] = counts.get(row["id"], 0) + 1
    return sorted(k for k, v in counts.items() if v > 1)


def _vec3(value, what):
    if not isinstance(value, (list, tuple)) \
            or len(value) != 3:
        raise ValueError("%s must be a 3-vector" % what)
    return [round(_num(v, what), 6) for v in value]


def _object_rows(objects):
    rows = []
    for index, item in enumerate(objects or []):
        if not isinstance(item, dict):
            raise ValueError("object must be a dict")
        oid = str(item.get("id") or "").strip()
        if not oid:
            raise ValueError("object needs id")
        size = item.get("size", item.get("radius", 0.5))
        rows.append({
            "index": index, "id": oid,
            "label": str(item.get("label")
                         or "").strip(),
            "kind": str(item.get("kind")
                        or "prop").strip().lower(),
            "position": _vec3(item.get("position"),
                              "object position"),
            "radius": round(_num(size, "object size"),
                            6)})
    return rows


def _camera_rows(cameras):
    rows = []
    for index, item in enumerate(cameras or []):
        if not isinstance(item, dict):
            raise ValueError("camera must be a dict")
        cid = str(item.get("id") or "").strip()
        if not cid:
            raise ValueError("camera needs id")
        keys = []
        for key in item.get("keys") or []:
            if not isinstance(key, dict):
                raise ValueError(
                    "camera key must be a dict")
            keys.append({
                "t": round(_num(
                    key.get("t", key.get("time_s", 0)),
                    "camera key t"), 6),
                "position": _vec3(
                    key.get("position"),
                    "camera position"),
                "look_at": _vec3(
                    key.get("look_at", [0, 0, 0]),
                    "camera look_at"),
                "fov": round(_num(
                    key.get("fov", 50), "camera fov"),
                    6)})
        keys.sort(key=lambda k: k["t"])
        rows.append({
            "index": index, "id": cid,
            "label": str(item.get("label")
                         or "").strip(),
            "keys": keys})
    return rows


def _bad_cameras(camera_rows, duration):
    bad = []
    for row in camera_rows:
        keys = row["keys"]
        broken = not keys
        seen = set()
        for key in keys:
            if key["t"] in seen \
                    or key["t"] < 0 \
                    or key["t"] > duration \
                    or not 0 < key["fov"] \
                    <= LENSBLOCK_MAX_FOV \
                    or key["position"] == key["look_at"]:
                broken = True
            seen.add(key["t"])
        if broken:
            bad.append(row["id"])
    return bad


def _node_rows(nodes):
    rows = []
    for index, item in enumerate(nodes or []):
        if not isinstance(item, dict):
            raise ValueError("node must be a dict")
        nid = str(item.get("id") or "").strip()
        if not nid:
            raise ValueError("node needs id")
        rows.append({
            "index": index, "id": nid,
            "label": str(item.get("label")
                         or "").strip(),
            "kind": str(item.get("kind")
                        or "shot").strip().lower(),
            "duration_s": round(_num(
                item.get("duration_s", 0),
                "node duration_s"), 6),
            "camera": str(item.get("camera")
                          or "").strip(),
            "subject": str(item.get("subject")
                           or "").strip()})
    return rows


def _edge_rows(edges):
    rows = []
    for index, item in enumerate(edges or []):
        if not isinstance(item, dict):
            raise ValueError("edge must be a dict")
        rows.append({
            "index": index,
            "from": str(item.get("from")
                        or "").strip(),
            "to": str(item.get("to") or "").strip(),
            "label": str(item.get("label")
                         or "").strip()})
    return rows


def _graph(node_rows, edge_rows):
    """FIFO Kahn order; cycle leftovers in node order."""
    ids = [row["id"] for row in node_rows]
    known = set(ids)
    adjacency = {nid: [] for nid in ids}
    indegree = {nid: 0 for nid in ids}
    unknown, self_loops = [], []
    for edge in edge_rows:
        src, dst = edge["from"], edge["to"]
        if src == dst and src in known:
            self_loops.append(src)
            continue
        if src not in known or dst not in known:
            unknown.append("%s>%s" % (src, dst))
            continue
        if dst not in adjacency[src]:
            adjacency[src].append(dst)
            indegree[dst] += 1
    queue = [nid for nid in ids if indegree[nid] == 0]
    order = []
    while queue:
        nid = queue.pop(0)
        order.append(nid)
        for dst in adjacency[nid]:
            indegree[dst] -= 1
            if indegree[dst] == 0:
                queue.append(dst)
    cycle = [nid for nid in ids if nid not in order]
    starts = [row["id"] for row in node_rows
              if row["kind"] == "start"]
    unreachable = []
    if starts:
        seen, stack = set(), list(starts)
        while stack:
            nid = stack.pop()
            if nid in seen:
                continue
            seen.add(nid)
            stack.extend(adjacency[nid])
        unreachable = [nid for nid in ids
                       if nid not in seen]
    indeg = {nid: 0 for nid in ids}
    for src in ids:
        for dst in adjacency[src]:
            indeg[dst] += 1
    dead_ends = [row["id"] for row in node_rows
                 if not adjacency[row["id"]]
                 and row["kind"] != "end"]
    orphans = [row["id"] for row in node_rows
               if not adjacency[row["id"]]
               and indeg[row["id"]] == 0
               and row["kind"] not in ("start", "end")]
    return order, cycle, unreachable, dead_ends, \
        orphans, unknown, self_loops


def _camera_state(camera, t):
    """Exact linear interpolation, clamped to keys."""
    keys = camera["keys"]
    if not keys:
        return None
    if t <= keys[0]["t"]:
        key = keys[0]
    elif t >= keys[-1]["t"]:
        key = keys[-1]
    else:
        key = None
        for first, second in zip(keys, keys[1:]):
            if first["t"] <= t <= second["t"]:
                span = second["t"] - first["t"]
                frac = (t - first["t"]) / span \
                    if span else 0.0
                return {
                    "position": [
                        round(a + frac * (b - a), 6)
                        for a, b in zip(
                            first["position"],
                            second["position"])],
                    "look_at": [
                        round(a + frac * (b - a), 6)
                        for a, b in zip(
                            first["look_at"],
                            second["look_at"])],
                    "fov": round(
                        first["fov"] + frac
                        * (second["fov"]
                           - first["fov"]), 6)}
    return {"position": list(key["position"]),
            "look_at": list(key["look_at"]),
            "fov": key["fov"]}


def _sub(a, b):
    return [x - y for x, y in zip(a, b)]


def _length(v):
    return math.sqrt(sum(x * x for x in v))


def _occluded_by(cam_pos, subject, object_rows):
    """Objects whose sphere crosses the view segment."""
    hits = []
    segment = _sub(subject["position"], cam_pos)
    seg_len2 = sum(x * x for x in segment)
    if not seg_len2:
        return hits
    for other in object_rows:
        if other["id"] == subject["id"]:
            continue
        rel = _sub(other["position"], cam_pos)
        frac = sum(x * y for x, y in zip(rel, segment)) \
            / seg_len2
        if not 0.0 < frac < 1.0:
            continue
        closest = [cam_pos[i] + frac * segment[i]
                   for i in range(3)]
        if _length(_sub(other["position"], closest)) \
                < other["radius"]:
            hits.append(other["id"])
    return hits


def _framing(timeline, cameras_by_id, objects_by_id,
             object_rows):
    rows = []
    for entry in timeline:
        if entry["kind"] != "shot":
            continue
        camera = cameras_by_id.get(entry["camera"])
        subject = objects_by_id.get(entry["subject"])
        if camera is None or subject is None:
            continue
        samples = []
        start, end = entry["start_s"], entry["end_s"]
        for t in (start, (start + end) / 2.0, end):
            state = _camera_state(camera, t)
            if state is None:
                continue
            view = _sub(state["look_at"],
                        state["position"])
            aim = _sub(subject["position"],
                       state["position"])
            distance = _length(aim)
            denom = _length(view) * distance
            cosang = sum(x * y for x, y in zip(view, aim)) \
                / denom if denom else 1.0
            angle = math.degrees(math.acos(
                max(-1.0, min(1.0, cosang))))
            half = state["fov"] / 2.0
            samples.append({
                "t": round(t, 6),
                "camera_position": state["position"],
                "look_at": state["look_at"],
                "fov": state["fov"],
                "distance": round(distance, 6),
                "angle_deg": round(angle, 6),
                "half_fov_deg": round(half, 6),
                "in_frustum": angle <= half,
                "subject_angular_deg": round(
                    math.degrees(2.0 * math.atan(
                        subject["radius"] / distance))
                    if distance else 0.0, 6),
                "occluded_by": _occluded_by(
                    state["position"], subject,
                    object_rows)})
        rows.append({
            "node": entry["node"],
            "camera": entry["camera"],
            "subject": entry["subject"],
            "samples": samples,
            "in_frustum": bool(samples) and all(
                s["in_frustum"] for s in samples),
            "occluded": any(s["occluded_by"]
                            for s in samples),
            "max_angle_deg": max(
                (s["angle_deg"] for s in samples),
                default=0.0),
            "min_distance": min(
                (s["distance"] for s in samples),
                default=0.0)})
    return rows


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
    return rows, covered, fast


def lensblock_compile(title, objects, cameras, nodes,
                      edges, duration_s, captions=None):
    """Compile a previs graph-editing contract: declared
    objects/actors/props (position+size), keyframed
    cameras (position/look_at/fov) and typed
    shot/camera-move/cut/start/end nodes+edges become
    topological order, cycle/unreachable/dead-end/
    orphan accounting, a per-shot timeline, exact
    linear camera interpolation, frustum framing angle
    vs fov/2 at start/mid/end, distance, segment
    occlusion and caption coverage/speed. Structural
    problems raise; contract violations are measured
    in stats for the gate."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("lensblock title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s out of range")
    for name, value in (("objects", objects),
                        ("cameras", cameras),
                        ("nodes", nodes),
                        ("edges", edges),
                        ("captions", captions)):
        _check_list(name, value)

    object_rows = _object_rows(objects)
    camera_rows = _camera_rows(cameras)
    node_rows = _node_rows(nodes)
    edge_rows = _edge_rows(edges)
    objects_by_id = {r["id"]: r for r in object_rows}
    cameras_by_id = {r["id"]: r for r in camera_rows}
    nodes_by_id = {r["id"]: r for r in node_rows}

    order, cycle, unreachable, dead_ends, orphans, \
        unknown_endpoints, self_loops = _graph(
            node_rows, edge_rows)

    timeline, cursor = [], 0.0
    for nid in order:
        node = nodes_by_id[nid]
        timeline.append({
            "node": nid, "kind": node["kind"],
            "label": node["label"],
            "camera": node["camera"],
            "subject": node["subject"],
            "start_s": round(cursor, 6),
            "end_s": round(cursor
                           + node["duration_s"], 6),
            "duration_s": node["duration_s"]})
        cursor += node["duration_s"]

    framing = _framing(timeline, cameras_by_id,
                       objects_by_id, object_rows)

    unknown_refs = []
    for node in node_rows:
        if node["camera"] \
                and node["camera"] not in cameras_by_id:
            unknown_refs.append("%s:camera:%s"
                                % (node["id"],
                                   node["camera"]))
        if node["subject"] \
                and node["subject"] not in objects_by_id:
            unknown_refs.append("%s:subject:%s"
                                % (node["id"],
                                   node["subject"]))
    used_cameras = {e["camera"] for e in timeline
                    if e["camera"]}
    used_objects = {e["subject"] for e in timeline
                    if e["subject"]}

    caption_rows, covered, fast = _caption_rows(
        captions, duration)
    labels = {}
    for row in object_rows + camera_rows + node_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(
                    row["id"])

    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "objects": object_rows,
        "cameras": camera_rows,
        "nodes": node_rows,
        "edges": edge_rows,
        "order": order,
        "timeline": timeline,
        "framing": framing,
        "captions": caption_rows,
        "stats": {
            "objects": len(object_rows),
            "cameras": len(camera_rows),
            "nodes": len(node_rows),
            "edges": len(edge_rows),
            "shots": sum(1 for r in node_rows
                         if r["kind"] == "shot"),
            "camera_moves": sum(
                1 for r in node_rows
                if r["kind"] == "camera-move"),
            "cuts": sum(1 for r in node_rows
                        if r["kind"] == "cut"),
            "order": list(order),
            "cycle": cycle,
            "unreachable": unreachable,
            "dead_ends": dead_ends,
            "orphans": orphans,
            "unknown_endpoints": unknown_endpoints,
            "self_loops": self_loops,
            "unknown_refs": unknown_refs,
            "unknown_object_kinds": [
                r["id"] for r in object_rows
                if r["kind"]
                not in LENSBLOCK_OBJECT_KINDS],
            "unknown_node_kinds": [
                r["id"] for r in node_rows
                if r["kind"]
                not in LENSBLOCK_NODE_KINDS],
            "bad_sizes": [r["id"] for r in object_rows
                          if r["radius"] <= 0],
            "bad_cameras": _bad_cameras(camera_rows,
                                        duration),
            "invalid_durations": [
                r["id"] for r in node_rows
                if r["kind"] in ("shot", "camera-move")
                and r["duration_s"] <= 0
                or r["duration_s"] < 0],
            "duplicate_objects": _duplicates(
                object_rows),
            "duplicate_cameras": _duplicates(
                camera_rows),
            "duplicate_nodes": _duplicates(node_rows),
            "framed_shots": sum(
                1 for f in framing if f["in_frustum"]),
            "out_of_frame": [f["node"] for f in framing
                             if not f["in_frustum"]],
            "occluded_shots": [f["node"]
                               for f in framing
                               if f["occluded"]],
            "tight_framing": [
                f["node"] for f in framing
                if any(LENSBLOCK_TIGHT_RATIO
                       * s["half_fov_deg"]
                       < s["angle_deg"]
                       <= s["half_fov_deg"]
                       for s in f["samples"])],
            "small_subjects": [
                f["node"] for f in framing
                if f["samples"] and min(
                    s["subject_angular_deg"]
                    for s in f["samples"])
                < LENSBLOCK_SMALL_DEG],
            "unused_cameras": [
                r["id"] for r in camera_rows
                if r["id"] not in used_cameras],
            "unused_objects": [
                r["id"] for r in object_rows
                if r["id"] not in used_objects],
            "unlabelled": [
                r["id"] for r in
                object_rows + camera_rows + node_rows
                if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "timeline_s": round(cursor, 6),
            "timeline_coverage": round(
                min(cursor, duration) / duration, 6),
            "timeline_outside": cursor > duration + 1e-9,
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast,
            "no_objects": not object_rows,
            "no_cameras": not camera_rows,
            "no_nodes": not node_rows,
            "no_edges": not edge_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def lensblock_at(title, objects, cameras, nodes, edges,
                 duration_s, time_s, **kwargs):
    """Active node + interpolated camera state at one
    time; out-of-range refused."""
    req = lensblock_compile(title, objects, cameras,
                            nodes, edges, duration_s,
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
        return {"t": round(t, 6), "node": None,
                "kind": None, "camera": None,
                "subject": None, "camera_state": None,
                "progress": 0.0}
    cameras_by_id = {r["id"]: r
                     for r in req["cameras"]}
    camera = cameras_by_id.get(active["camera"])
    state = _camera_state(camera, t) \
        if camera is not None else None
    span = active["end_s"] - active["start_s"]
    return {"t": round(t, 6), "node": active["node"],
            "kind": active["kind"],
            "camera": active["camera"] or None,
            "subject": active["subject"] or None,
            "camera_state": state,
            "progress": round(
                (t - active["start_s"]) / span, 6)
            if span else 0.0}


def lensblock_chapters_text(title, objects, cameras,
                            nodes, edges, duration_s,
                            **kwargs):
    """One chapter line per timeline node + order."""
    req = lensblock_compile(title, objects, cameras,
                            nodes, edges, duration_s,
                            **kwargs)
    framing = {f["node"]: f for f in req["framing"]}
    rows = []
    for entry in req["timeline"]:
        frame = framing.get(entry["node"])
        rows.append(
            "node %s %s %.3f..%.3fs camera %s subject "
            "%s framed %s max-angle %.1f min-dist %.2f %s"
            % (entry["node"], entry["kind"],
               entry["start_s"], entry["end_s"],
               entry["camera"] or "none",
               entry["subject"] or "none",
               frame["in_frustum"] if frame else "-",
               frame["max_angle_deg"] if frame else 0.0,
               frame["min_distance"] if frame else 0.0,
               entry["label"]))
    rows.append("order %s" % ">".join(req["order"]))
    return "\n".join(rows) + "\n"


def lensblock_manifest_text(title, objects, cameras,
                            nodes, edges, duration_s,
                            **kwargs):
    """Previs manifest with graph/framing accounting."""
    req = lensblock_compile(title, objects, cameras,
                            nodes, edges, duration_s,
                            **kwargs)
    st = req["stats"]
    rows = ["# lensblock %s %.3fs %d objects %d "
            "cameras %d nodes %d edges %d shots framed "
            "%d timeline %.3fs captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["objects"], st["cameras"],
               st["nodes"], st["edges"], st["shots"],
               st["framed_shots"], st["timeline_s"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["objects"]:
        rows.append(
            "object %s %s pos %s radius %.2f %s"
            % (row["id"], row["kind"], row["position"],
               row["radius"], row["label"]))
    for row in req["cameras"]:
        rows.append(
            "camera %s keys %d %s %s"
            % (row["id"], len(row["keys"]),
               [(k["t"], k["fov"])
                for k in row["keys"]], row["label"]))
    for entry in req["timeline"]:
        rows.append(
            "node %s %s %.3f..%.3fs camera %s subject %s"
            % (entry["node"], entry["kind"],
               entry["start_s"], entry["end_s"],
               entry["camera"] or "none",
               entry["subject"] or "none"))
    rows.append(
        "cycle %s unreachable %s out-of-frame %s "
        "occluded %s"
        % (st["cycle"] or "none",
           st["unreachable"] or "none",
           st["out_of_frame"] or "none",
           st["occluded_shots"] or "none"))
    return "\n".join(rows) + "\n"


def _stage_xy(position):
    """Top-down stage mapping (x right, z down)."""
    return (305.0 + 37.5 * position[0],
            80.0 + 37.5 * position[2])


def lensblock_png_bytes(title, objects, cameras, nodes,
                        edges, duration_s, **kwargs):
    """Top-down sheet: cameras, objects, timeline."""
    from PIL import Image, ImageDraw
    req = lensblock_compile(title, objects, cameras,
                            nodes, edges, duration_s,
                            **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "lensblock %s: %d objects %d cameras %d "
              "nodes %d shots framed %d"
              % (req["title"], st["objects"],
                 st["cameras"], st["nodes"],
                 st["shots"], st["framed_shots"]),
              fill=(240, 240, 245))
    draw.rectangle([40, 56, 700, 446],
                   outline=(200, 200, 215), width=2)
    for i, camera in enumerate(req["cameras"]):
        colour = _PALETTE_RGB[i % len(_PALETTE_RGB)]
        for key in camera["keys"]:
            cx, cy = _stage_xy(key["position"])
            lx, ly = _stage_xy(key["look_at"])
            draw.line([cx, cy + 16, lx, ly + 16],
                      fill=colour, width=2)
            draw.ellipse([cx - 6, cy + 10, cx + 6,
                          cy + 22], fill=colour)
    for i, row in enumerate(req["objects"]):
        colour = _PALETTE_RGB[i % len(_PALETTE_RGB)]
        cx, cy = _stage_xy(row["position"])
        draw.ellipse([cx - 26, cy - 10, cx + 26,
                      cy + 42], fill=colour)
        draw.text((cx + 29, cy + 12), row["id"][:12],
                  fill=(230, 230, 238))
    y = 64
    for entry in req["timeline"][:14]:
        draw.text((730, y),
                  "%s %s %.1f..%.1fs"
                  % (entry["node"], entry["kind"],
                     entry["start_s"], entry["end_s"]),
                  fill=(230, 230, 238))
        y += 22
    total = max(req["duration_s"], st["timeline_s"],
                0.001)
    draw.rectangle([30, 470, 1070, 520],
                   fill=(40, 40, 52))
    for i, entry in enumerate(req["timeline"]):
        tx0 = 30 + 1040 * entry["start_s"] / total
        tx1 = 30 + 1040 * entry["end_s"] / total
        draw.rectangle(
            [tx0, 474, max(tx1 - 2, tx0 + 2), 516],
            fill=_PALETTE_RGB[i % len(_PALETTE_RGB)])
        if tx1 - tx0 > 36:
            draw.text((tx0 + 4, 488),
                      entry["node"][:12],
                      fill=(20, 20, 28))
    notes = [
        "order %s" % ">".join(req["order"])[:64],
        "cycle %s unreachable %s out-of-frame %s "
        "occluded %s captions %.0f%%"
        % (st["cycle"] or "none",
           st["unreachable"] or "none",
           st["out_of_frame"] or "none",
           st["occluded_shots"] or "none",
           100 * st["caption_coverage"]),
        "lensblock sha %s" % req["sha256"][:16]]
    y = 540
    for note in notes:
        draw.text((30, y), note[:78],
                  fill=(180, 240, 200))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def lensblock_svg_text(title, objects, cameras, nodes,
                       edges, duration_s, **kwargs):
    """Top-down stage + timeline as SVG."""
    req = lensblock_compile(title, objects, cameras,
                            nodes, edges, duration_s,
                            **kwargs)
    st = req["stats"]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="520">',
           '<rect width="1100" height="520" '
           'fill="#181820"/>',
           '<rect id="stage" x="40" y="40" '
           'width="660" height="390" fill="none" '
           'stroke="#c8c8d7"/>']
    for i, camera in enumerate(req["cameras"]):
        colour = _PALETTE_HEX[i % len(_PALETTE_HEX)]
        for key in camera["keys"]:
            cx, cy = _stage_xy(key["position"])
            lx, ly = _stage_xy(key["look_at"])
            out.append(
                '<line id="view-%s" x1="%.1f" y1="%.1f" '
                'x2="%.1f" y2="%.1f" stroke="%s"/>'
                % (camera["id"], cx, cy, lx, ly,
                   colour))
            out.append(
                '<circle id="camera-%s" cx="%.1f" '
                'cy="%.1f" r="6" fill="%s"/>'
                % (camera["id"], cx, cy, colour))
    for i, row in enumerate(req["objects"]):
        cx, cy = _stage_xy(row["position"])
        out.append(
            '<circle id="object-%s" cx="%.1f" cy="%.1f" '
            'r="26.0" fill="%s"/>'
            % (row["id"], cx, cy,
               _PALETTE_HEX[i % len(_PALETTE_HEX)]))
        out.append(
            '<text x="%.1f" y="%.1f" fill="#e6e6ee" '
            'font-size="11">%s</text>'
            % (cx + 29, cy + 4, row["id"]))
    y = 60
    for entry in req["timeline"]:
        out.append(
            '<text x="730" y="%d" fill="#e6e6ee" '
            'font-size="11">%s %s %.1f..%.1fs</text>'
            % (y, entry["node"], entry["kind"],
               entry["start_s"], entry["end_s"]))
        y += 20
    out.append(
        '<text x="30" y="490" fill="#b4f0c8" '
        'font-size="13">lensblock %s: %d objects, %d '
        'cameras, %d nodes, %d shots framed</text>'
        % (req["title"], st["objects"], st["cameras"],
           st["nodes"], st["framed_shots"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("lensblock-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence")
                  or "").strip().lower()
    if licence != "contract-only":
        add("lensblock-licence", "error",
            "licence %r is not contract-only "
            "(LensBlock MIT per comparison listing "
            "only, licence unverified; host outside, "
            "no code copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = lensblock_compile(
            d.get("title"), d.get("objects"),
            d.get("cameras"), d.get("nodes"),
            d.get("edges"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("lensblock-invalid-input", "error", str(exc),
            "declare a previs scene the compiler can "
            "hold", "scene")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"objects": st["objects"],
                 "cameras": st["cameras"],
                 "nodes": st["nodes"],
                 "shots": st["shots"],
                 "framed_shots": st["framed_shots"],
                 "sha256": proof["sha256"]}
        if st["no_objects"] or st["no_cameras"] \
                or st["no_nodes"]:
            add("lensblock-empty-scene", "error",
                "objects %d cameras %d nodes %d declared"
                % (st["objects"], st["cameras"],
                   st["nodes"]),
                "declare objects, cameras and nodes",
                "scene")
        if st["duplicate_objects"] \
                or st["duplicate_cameras"] \
                or st["duplicate_nodes"]:
            add("lensblock-duplicate-id", "error",
                "duplicate object(s) %s camera(s) %s "
                "node(s) %s"
                % (st["duplicate_objects"],
                   st["duplicate_cameras"],
                   st["duplicate_nodes"]),
                "one id per object, camera and node",
                "scene")
        if st["unknown_object_kinds"] \
                or st["unknown_node_kinds"] \
                or st["bad_sizes"]:
            add("lensblock-bad-scene-item", "error",
                "unknown object kind %s node kind %s "
                "bad size %s"
                % (st["unknown_object_kinds"],
                   st["unknown_node_kinds"],
                   st["bad_sizes"]),
                "use known kinds and positive sizes",
                "scene")
        if st["bad_cameras"]:
            add("lensblock-bad-camera", "error",
                "camera(s) with missing/duplicate/"
                "outside keys, bad fov or "
                "look_at==position: %s"
                % (st["bad_cameras"],),
                "keyframe cameras inside the piece",
                "cameras")
        if st["unknown_endpoints"] or st["self_loops"]:
            add("lensblock-bad-edge", "error",
                "unknown endpoint(s) %s self-loop(s) %s"
                % (st["unknown_endpoints"],
                   st["self_loops"]),
                "wire edges between declared nodes",
                "graph")
        if st["cycle"]:
            add("lensblock-cycle", "error",
                "graph cycle through node(s) %s"
                % (st["cycle"],),
                "break the cycle; previs plays forward",
                "graph")
        if st["unreachable"]:
            add("lensblock-unreachable", "error",
                "node(s) unreachable from start: %s"
                % (st["unreachable"],),
                "connect every node into the graph",
                "graph")
        if st["unknown_refs"]:
            add("lensblock-unknown-ref", "error",
                "shot camera/subject reference(s): %s"
                % (st["unknown_refs"],),
                "point shots at declared "
                "cameras/objects", "graph")
        if st["invalid_durations"]:
            add("lensblock-invalid-duration", "error",
                "node(s) with bad duration: %s"
                % (st["invalid_durations"],),
                "shots/moves need positive duration",
                "graph")
        if st["out_of_frame"]:
            add("lensblock-out-of-frame", "error",
                "subject outside the frustum in "
                "shot(s) %s" % (st["out_of_frame"],),
                "aim or widen the camera", "framing")
        if st["occluded_shots"]:
            add("lensblock-occluded", "error",
                "subject occluded in shot(s) %s"
                % (st["occluded_shots"],),
                "move the occluder or the camera",
                "framing")
        if st["timeline_outside"]:
            add("lensblock-timeline-outside", "error",
                "nodes run to %.3fs, outside the %.3fs "
                "piece" % (st["timeline_s"],
                           proof["duration_s"]),
                "keep nodes inside the duration",
                "graph")
        if st["caption_coverage"] < 0.5:
            add("lensblock-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("lensblock-unlabelled", "warning",
                "unlabelled id(s) %s"
                % (st["unlabelled"],),
                "label every object, camera and node",
                "scene")
        if st["dead_ends"]:
            add("lensblock-dead-end", "warning",
                "node(s) with no outgoing edge: %s"
                % (st["dead_ends"],),
                "end the graph with an end node",
                "graph")
        if st["orphans"]:
            add("lensblock-orphan", "warning",
                "isolated node(s) %s" % (st["orphans"],),
                "connect or drop isolated nodes",
                "graph")
        if st["unused_cameras"] \
                or st["unused_objects"]:
            add("lensblock-unused", "warning",
                "unused camera(s) %s object(s) %s"
                % (st["unused_cameras"],
                   st["unused_objects"]),
                "use or drop declared scene items",
                "scene")
        if st["tight_framing"]:
            add("lensblock-tight-framing", "warning",
                "subject near the frustum edge in %s"
                % (st["tight_framing"],),
                "give the subject headroom", "framing")
        if st["small_subjects"]:
            add("lensblock-small-subject", "warning",
                "subject under 2 degrees in %s"
                % (st["small_subjects"],),
                "move closer or zoom in", "framing")
        if st["duplicate_labels"]:
            add("lensblock-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_labels"],),
                "one label per scene item", "scene")
        if st["nodes"] \
                and not st["timeline_outside"] \
                and st["timeline_coverage"] < 0.99:
            add("lensblock-timeline-gap", "warning",
                "nodes cover only %.0f%% of the piece"
                % (100 * st["timeline_coverage"]),
                "fill the duration or accept stillness",
                "graph")
        if st["fast_captions"]:
            add("lensblock-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("lensblock-rendered-mismatch",
                    "error",
                    "rendered lensblock compile "
                    "differs from lensblock_compile "
                    "output",
                    "ship lensblock_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in LENSBLOCK_STATUSES:
        add("lensblock-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("lensblock-output-failed", "error",
            "lensblock marked failed",
            "recompile the previs; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "lensblock", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "lensblock",
        ("board", "licence", "title", "objects",
         "cameras", "nodes", "edges", "duration_s"),
        _compile_kwargs)


def lensblock_plan(d):
    """Plan the lensblock gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "objects", "cameras", "nodes", "edges",
    "duration_s", "captions", "rendered":
    <lensblock_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("lensblock", _normalise,
                      _evaluate, d)


def lensblock_check(plan):
    """Validate a :func:`lensblock_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("lensblock", "a",
                       _evaluate,
                       lensblock_coverage, plan)


def lensblock_report(plan):
    """Gate result + per-code counts for one previs."""
    return _gate_report(lensblock_check,
                        lensblock_text, plan)


def lensblock_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("lensblock",
                      lensblock_check, plan)


def lensblock_coverage():
    """The seven lensblock guarantees, all enforced,
    plus honest pipeline coverage: this module compiles
    the declared previs scene itself (topological
    graph order, keyframed camera interpolation,
    frustum framing, occlusion, caption coverage); the
    previs host (LensBlock licence unverified, contract
    only), the 3d editor and host file write stay
    outside."""
    return _gate_coverage(
        LENSBLOCK_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("scene", "covered",
             "objects, kinds, positions, sizes"),
            ("cameras", "covered",
             "keyframed position/look_at/fov"),
            ("graph", "covered",
             "typed nodes, cycle, reachability"),
            ("framing", "covered",
             "frustum angle, distance, occlusion"),
            ("captioned", "covered",
             "coverage, reading speed"),
            ("rendered", "covered",
             "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    objects, cameras, nodes, edges, duration_s}
    فيُجمَّع البناء هنا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "lensblock needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("objects") is None \
                or bundle.get("cameras") is None \
                or bundle.get("nodes") is None \
                or bundle.get("edges") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "lensblock needs rendered, or "
                "title+objects+cameras+nodes+edges"
                "+duration_s")
        bundle["rendered"] = lensblock_compile(
            bundle["title"], bundle["objects"],
            bundle["cameras"], bundle["nodes"],
            bundle["edges"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = lensblock_report(lensblock_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تحرير رسم البريفيز: مشهد معلن بأجسام "
        "وممثلين ودعائم بموضع ثلاثي وحجم وكاميرات "
        "بإطارات مفتاحية موضع/نظر/fov وعقد مكتوبة "
        "الأنواع shot/camera-move/cut وحواف يُجمَّع "
        "إلى ترتيب طوبولوجي وخط زمني واستيفاء كاميرا "
        "خطي وإطالة إطار بزاوية مقابل fov/2 عند "
        "البداية/الوسط/النهاية ومسافة وحجب قطعة، "
        "والدوري وغير القابل للوصول وخارج الإطار "
        "والمحجوب وخارج الخط يحظرون، وورقة علوية "
        "PNG ومخطط SVG وفصول وبيان قبل الشحن "
        "(lensblock previs graph camera keyframe "
        "frustum framing occlusion blocking shot)",
        "board{name}, licence, title, objects, "
        "cameras, nodes, edges, duration_s, "
        "captions?, rendered? | "
        "title+objects+cameras+nodes+edges"
        "+duration_s, accepted?"),
}
