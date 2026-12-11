"""بوابة عقد كانفس الستوري بورد العقدي (film.storycanvas).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``storycanvas`` في القلم الحي (run 133،
baccfc4..64bdde3): عقد كانفس معلنة (معرّف/عنوان/
نوع/موضع/حجم/مدة) وحواف مكتوبة الأنواع تُجمَّع
هنا محليًا إلى رسم عقدي مُتحقق منه: ترتيب
طوبولوجي مع كشف الدورات، وصول من عقد البداية،
حساب اليتامى والنهايات الميتة، فحص تداخل التخطيط
والحدود، تقاطعات الحواف، أطول مسار بالمدة،
تبليط خط زمني من الترتيب الطوبولوجي وتغطية
التعليقات. نموذج ganbo-gab/open-storyboard-canvas
مدروس منها (رخصة غير موثقة كما دوّن القلم؛ المضيف
نفسه غير مضمّن) — عقد فقط، لا مضيف ولا كود
منسوخ، ولا يُدّعى أن مسرح مخرج ثلاثي الأبعاد أو
أدوات رسم حقيقية نُفّذت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـstorycanvas في الوردة):
``film.shot_board`` جدول لقطات خطي؛
``film.animatic`` توقيت لوحات متسلسلة؛
``film.algostory`` قصة خوارزمية بلا كانفس؛
لا شيء قبلها جمّع كانفس عقد بحواف مكتوبة
وترتيب طوبولوجي وأطول مسار وتبليط زمني.

- :func:`storycanvas_compile` تجميع الرسم وقياسه.
- :func:`storycanvas_at` العقدة النشطة عند زمن.
- :func:`storycanvas_png_bytes` ورقة الكانفس PNG.
- :func:`storycanvas_svg_text` رسم العقد SVG.
- :func:`storycanvas_chapters_text` فصول الخطوات.
- :func:`storycanvas_manifest_text` بيان التجميع.
- البوابة ``storycanvas_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, nodes, edges, duration_s, captions,
  canvas, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف ganbo-gab/open-storyboard-canvas
(رخصة غير موثقة، عقد فقط) ومسرح المخرج ثلاثي
الأبعاد وأدوات الرسم وكتابة ملفات المضيف يبقون
خارجًا؛ البوابة تجمّع وتقيس وتحكم هنا محليًا.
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

CAPABILITY = "film.storycanvas"

STORYCANVAS_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(ganbo-gab/open-storyboard-canvas licence "
     "unverified; host stays outside, no code copied)"),
    ("placed", "every declared node has one id, a kind, "
     "a position and a size on the canvas; bounds and "
     "overlaps measured"),
    ("wired", "edges join declared nodes with a declared "
     "kind; unknown endpoints, self-loops, duplicates "
     "and branch labels measured"),
    ("ordered", "nodes topologically ordered with cycle "
     "members named; reachability from start nodes, "
     "orphans, dead ends and the longest-duration "
     "path measured"),
    ("timed", "the topological order tiles one timeline "
     "from zero with exact node start/end times"),
    ("captioned", "caption coverage and reading "
     "speed are measured; captions under half block"),
    ("rendered", "canvas sheet, SVG node graph, "
     "chapters and manifest compiled deterministically "
     "and hashed; tampered blocks"),
)
STORYCANVAS_STATUSES = ("completed", "failed")
STORYCANVAS_MAX_ITEMS = 65536
STORYCANVAS_NODE_KINDS = ("start", "shot", "scene",
                          "decision", "note",
                          "reference", "end")
STORYCANVAS_EDGE_KINDS = ("flow", "branch", "merge",
                          "reference")

_PALETTE_RGB = {"start": (62, 155, 79),
                "shot": (176, 48, 64),
                "scene": (242, 194, 48),
                "decision": (150, 110, 200),
                "note": (244, 234, 216),
                "reference": (135, 206, 235),
                "end": (120, 120, 140)}
_PALETTE_HEX = {"start": "#3e9b4f", "shot": "#b03040",
                "scene": "#f2c230",
                "decision": "#966ec8",
                "note": "#f4ead8",
                "reference": "#87ceeb",
                "end": "#78788c"}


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
            or len(value) > STORYCANVAS_MAX_ITEMS):
        raise ValueError("%s must be a list" % name)


def _duplicates(rows):
    counts = {}
    for row in rows:
        counts[row["id"]] = counts.get(row["id"], 0) + 1
    return sorted(k for k, v in counts.items() if v > 1)


def _node_rows(nodes):
    rows, unknown = [], set()
    for index, item in enumerate(nodes or []):
        if not isinstance(item, dict):
            raise ValueError("node must be a dict")
        nid = str(item.get("id") or "").strip()
        if not nid:
            raise ValueError("node needs id")
        kind = str(item.get("kind")
                   or "shot").strip().lower()
        if kind not in STORYCANVAS_NODE_KINDS:
            unknown.add(kind or "(empty)")
        width = _num(item.get("width", 220),
                     "node width")
        height = _num(item.get("height", 140),
                       "node height")
        if width <= 0 or height <= 0:
            raise ValueError(
                "node size must be positive")
        hold = _num(item.get("duration_s", 0),
                    "node duration_s")
        if not 0 <= hold <= 3600:
            raise ValueError(
                "node duration_s must be in [0, 3600]")
        rows.append({
            "index": index, "id": nid,
            "label": str(item.get("label")
                         or "").strip(),
            "kind": kind,
            "x": round(_num(item.get("x", 0),
                            "node x"), 3),
            "y": round(_num(item.get("y", 0),
                            "node y"), 3),
            "width": round(width, 3),
            "height": round(height, 3),
            "duration_s": round(hold, 6)})
    return rows, unknown


def _edge_rows(edges, by_id, order_in):
    rows, unknown_kinds = [], set()
    unknown_endpoints, self_loops = [], []
    seen, duplicate_edges = {}, []
    out_edges = {nid: [] for nid in order_in}
    in_edges = {nid: [] for nid in order_in}
    for index, item in enumerate(edges or []):
        if not isinstance(item, dict):
            raise ValueError("edge must be a dict")
        src = str(item.get("from") or "").strip()
        dst = str(item.get("to") or "").strip()
        kind = str(item.get("kind")
                   or "flow").strip().lower()
        if kind not in STORYCANVAS_EDGE_KINDS:
            unknown_kinds.add(kind or "(empty)")
        row = {"index": index,
               "id": str(item.get("id") or "").strip()
               or "e%d" % index,
               "from": src, "to": dst, "kind": kind,
               "label": str(item.get("label")
                            or "").strip(),
               "known": src in by_id and dst in by_id}
        rows.append(row)
        key = (src, dst, kind)
        if key in seen:
            duplicate_edges.append("%s->%s:%s" % key)
        seen[key] = seen.get(key, 0) + 1
        if not row["known"]:
            unknown_endpoints.append(
                "%s->%s" % (src or "?", dst or "?"))
            continue
        if src == dst:
            self_loops.append(src)
        out_edges[src].append(row)
        in_edges[dst].append(row)
    return (rows, unknown_kinds, unknown_endpoints,
            self_loops, duplicate_edges,
            out_edges, in_edges)


def _topo_order(order_in, by_id, in_edges, out_edges):
    """Kahn order; canvas position breaks ties."""
    def key(nid):
        row = by_id[nid]
        return (row["x"], row["y"], nid)
    indegree = {nid: len(in_edges[nid])
                for nid in order_in}
    ready = sorted([n for n in order_in
                    if indegree[n] == 0], key=key)
    topo, depth = [], {nid: 0 for nid in order_in}
    while ready:
        nid = ready.pop(0)
        topo.append(nid)
        for edge in out_edges[nid]:
            dst = edge["to"]
            depth[dst] = max(depth[dst],
                             depth[nid] + 1)
            indegree[dst] -= 1
            if indegree[dst] == 0:
                ready.append(dst)
        ready.sort(key=key)
    return topo, depth


def _longest_path(topo, by_id, in_edges):
    best = {}
    for nid in topo:
        preds = [e["from"] for e in in_edges[nid]
                 if e["from"] in best]
        if preds:
            prev = max(preds, key=lambda p: best[p][0])
            best[nid] = (best[prev][0]
                         + by_id[nid]["duration_s"],
                         best[prev][1] + [nid])
        else:
            best[nid] = (by_id[nid]["duration_s"],
                         [nid])
    if not best:
        return 0.0, []
    return max(best.values(),
               key=lambda v: (v[0], len(v[1])))


def _overlaps(unique_rows):
    overlaps, area = [], 0.0
    for i, a in enumerate(unique_rows):
        for b in unique_rows[i + 1:]:
            ox = min(a["x"] + a["width"],
                     b["x"] + b["width"]) \
                - max(a["x"], b["x"])
            oy = min(a["y"] + a["height"],
                     b["y"] + b["height"]) \
                - max(a["y"], b["y"])
            if ox > 0 and oy > 0:
                overlaps.append(
                    {"a": a["id"], "b": b["id"],
                     "area": round(ox * oy, 3)})
                area += ox * oy
    return overlaps, area


def _crossings(known_edges, by_id):
    def centre(nid):
        row = by_id[nid]
        return (row["x"] + row["width"] / 2.0,
                row["y"] + row["height"] / 2.0)

    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) \
            - (b[1] - a[1]) * (c[0] - a[0])

    def crosses(p, q, r, s):
        d1, d2 = orient(r, s, p), orient(r, s, q)
        d3, d4 = orient(p, q, r), orient(p, q, s)
        return ((d1 > 0) != (d2 > 0)
                and (d3 > 0) != (d4 > 0)
                and d1 and d2 and d3 and d4)

    total = 0
    for i, a in enumerate(known_edges):
        for b in known_edges[i + 1:]:
            if len({a["from"], a["to"],
                    b["from"], b["to"]}) < 4:
                continue
            if crosses(centre(a["from"]),
                       centre(a["to"]),
                       centre(b["from"]),
                       centre(b["to"])):
                total += 1
    return total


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


def storycanvas_compile(title, nodes, edges, duration_s,
                        captions=None, canvas=None):
    """Compile a storyboard node-canvas contract:
    declared canvas nodes and typed edges become a
    validated node graph — topological order with
    cycle detection, reachability from start nodes,
    orphan/dead-end accounting, layout overlap and
    bounds, edge crossings, the longest-duration
    path, timeline tiling from the topological
    order and caption coverage. Structural problems
    raise; contract violations are measured in
    stats for the gate."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("storycanvas title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s out of range")
    for name, value in (("nodes", nodes),
                        ("edges", edges),
                        ("captions", captions)):
        _check_list(name, value)
    canvas = canvas or {}
    if not isinstance(canvas, dict):
        raise ValueError("canvas must be a dict")
    canvas_w = _num(canvas.get("width", 1600),
                    "canvas width")
    canvas_h = _num(canvas.get("height", 900),
                    "canvas height")
    if canvas_w <= 0 or canvas_h <= 0:
        raise ValueError("canvas size out of range")

    node_rows, unknown_node_kinds = _node_rows(nodes)
    by_id = {}
    for row in node_rows:
        by_id.setdefault(row["id"], row)
    order_in = [row["id"] for row in node_rows
                if by_id[row["id"]] is row]
    unique_rows = [by_id[n] for n in order_in]

    (edge_rows, unknown_edge_kinds, unknown_endpoints,
     self_loops, duplicate_edges,
     out_edges, in_edges) = _edge_rows(
         edges, by_id, order_in)

    topo, depth = _topo_order(order_in, by_id,
                              in_edges, out_edges)
    in_cycle = sorted(set(order_in) - set(topo))

    starts = [n for n in order_in
              if by_id[n]["kind"] == "start"]
    roots = [n for n in order_in if not in_edges[n]]
    reachable, stack = set(), list(starts or roots)
    while stack:
        nid = stack.pop()
        if nid in reachable:
            continue
        reachable.add(nid)
        stack.extend(e["to"] for e in out_edges[nid])
    unreachable = [n for n in order_in
                   if n not in reachable
                   and by_id[n]["kind"] != "note"]
    orphans = [n for n in order_in
               if not in_edges[n] and not out_edges[n]
               and len(order_in) > 1]
    dead_ends = [n for n in order_in
                 if not out_edges[n]
                 and by_id[n]["kind"]
                 not in ("end", "note")]
    ends = [n for n in order_in
            if by_id[n]["kind"] == "end"]
    branches = [n for n in order_in
                if len(out_edges[n]) > 1]
    merges = [n for n in order_in
              if len(in_edges[n]) > 1]
    branch_unlabelled = [
        "%s->%s" % (e["from"], e["to"])
        for n in branches for e in out_edges[n]
        if not e["label"]]

    longest_s, longest_path = _longest_path(
        topo, by_id, in_edges)

    out_of_bounds = [
        row["id"] for row in node_rows
        if row["x"] < 0 or row["y"] < 0
        or row["x"] + row["width"] > canvas_w
        or row["y"] + row["height"] > canvas_h]
    overlaps, overlap_area = _overlaps(unique_rows)
    known_edges = [e for e in edge_rows if e["known"]
                   and e["from"] != e["to"]]
    crossings = _crossings(known_edges, by_id)

    timeline, clock = [], 0.0
    for step, nid in enumerate(topo):
        hold = by_id[nid]["duration_s"]
        timeline.append({
            "step": step, "node": nid,
            "kind": by_id[nid]["kind"],
            "label": by_id[nid]["label"],
            "depth": depth[nid],
            "start_s": round(clock, 6),
            "end_s": round(clock + hold, 6),
            "duration_s": hold})
        clock += hold
    timeline_s = clock

    caption_rows, covered, fast = _caption_rows(
        captions, duration)

    labels = {}
    for row in unique_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(
                    row["id"])
    node_area = sum(r["width"] * r["height"]
                    for r in unique_rows)
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "canvas": {"width": round(canvas_w, 3),
                   "height": round(canvas_h, 3)},
        "nodes": node_rows, "edges": edge_rows,
        "order": topo, "timeline": timeline,
        "captions": caption_rows,
        "stats": {
            "nodes": len(node_rows),
            "edges": len(edge_rows),
            "known_edges": len(known_edges),
            "order": topo,
            "in_cycle": in_cycle,
            "starts": starts, "roots": roots,
            "ends": ends,
            "reachable": sorted(reachable),
            "unreachable": unreachable,
            "orphans": orphans,
            "dead_ends": dead_ends,
            "branches": branches, "merges": merges,
            "branch_unlabelled": branch_unlabelled,
            "max_depth": max(depth.values())
            if depth else 0,
            "longest_path": longest_path,
            "longest_path_s": round(longest_s, 6),
            "timeline_s": round(timeline_s, 6),
            "timeline_coverage": round(
                timeline_s / duration, 6),
            "timeline_outside":
                timeline_s > duration + 1e-9,
            "out_of_bounds": out_of_bounds,
            "overlaps": overlaps,
            "overlap_count": len(overlaps),
            "overlap_area": round(overlap_area, 3),
            "crossings": crossings,
            "duplicate_nodes": _duplicates(node_rows),
            "duplicate_edges": sorted(duplicate_edges),
            "unknown_node_kinds":
                sorted(unknown_node_kinds),
            "unknown_edge_kinds":
                sorted(unknown_edge_kinds),
            "unknown_endpoints": unknown_endpoints,
            "self_loops": sorted(set(self_loops)),
            "unlabelled": [r["id"]
                           for r in unique_rows
                           if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "zero_duration_shots": [
                r["id"] for r in unique_rows
                if r["kind"] in ("shot", "scene")
                and r["duration_s"] == 0],
            "long_nodes": [r["id"]
                           for r in unique_rows
                           if r["duration_s"] > 10],
            "node_area": round(node_area, 3),
            "canvas_coverage": round(
                node_area / (canvas_w * canvas_h), 6),
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast,
            "no_nodes": not node_rows,
            "no_edges": not edge_rows,
            "no_start": not starts}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def storycanvas_at(title, nodes, edges, duration_s,
                   time_s, **kwargs):
    """Active timeline node at one time with node
    progress; out-of-range refused."""
    req = storycanvas_compile(title, nodes, edges,
                              duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    active = None
    for entry in req["timeline"]:
        if entry["start_s"] <= t < entry["end_s"] or (
                t == req["duration_s"]
                and entry["end_s"] == t
                and entry["duration_s"] > 0):
            active = entry
    if active is None:
        return {"t": round(t, 6), "node": None,
                "kind": None, "step": None,
                "progress": 0.0}
    span = active["end_s"] - active["start_s"]
    return {"t": round(t, 6), "node": active["node"],
            "kind": active["kind"],
            "label": active["label"],
            "step": active["step"],
            "depth": active["depth"],
            "progress": round(
                (t - active["start_s"]) / span, 6)
            if span else 0.0}


def storycanvas_chapters_text(title, nodes, edges,
                              duration_s, **kwargs):
    """One chapter line per timeline node + edges."""
    req = storycanvas_compile(title, nodes, edges,
                              duration_s, **kwargs)
    rows = []
    for entry in req["timeline"]:
        rows.append(
            "step %d %.3f..%.3fs node %s %s %s"
            % (entry["step"], entry["start_s"],
               entry["end_s"], entry["node"],
               entry["kind"], entry["label"]))
    for edge in req["edges"]:
        rows.append(
            "  edge %s %s->%s %s %s"
            % (edge["id"], edge["from"], edge["to"],
               edge["kind"], edge["label"]))
    return "\n".join(rows) + ("\n" if rows else "")


def storycanvas_manifest_text(title, nodes, edges,
                              duration_s, **kwargs):
    """Node/edge manifest with graph accounting."""
    req = storycanvas_compile(title, nodes, edges,
                              duration_s, **kwargs)
    st = req["stats"]
    rows = ["# storycanvas %s %.3fs %d nodes %d edges "
            "order %s longest %.3fs timeline %.3fs "
            "captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["nodes"], st["edges"],
               ",".join(st["order"]),
               st["longest_path_s"], st["timeline_s"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for node in req["nodes"]:
        rows.append(
            "node %s %s %g,%g %gx%g %.3fs %s"
            % (node["id"], node["kind"], node["x"],
               node["y"], node["width"],
               node["height"], node["duration_s"],
               node["label"]))
    for edge in req["edges"]:
        rows.append("edge %s %s->%s %s %s"
                    % (edge["id"], edge["from"],
                       edge["to"], edge["kind"],
                       edge["label"]))
    rows.append(
        "orphans %s dead-ends %s unreachable %s "
        "overlaps %d crossings %d"
        % (st["orphans"] or "none",
           st["dead_ends"] or "none",
           st["unreachable"] or "none",
           st["overlap_count"], st["crossings"]))
    return "\n".join(rows) + "\n"


def storycanvas_png_bytes(title, nodes, edges,
                          duration_s, **kwargs):
    """Canvas sheet: node boxes, edges, timeline."""
    from PIL import Image, ImageDraw
    req = storycanvas_compile(title, nodes, edges,
                              duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "storycanvas %s: %d nodes %d edges "
              "longest %.3fs"
              % (req["title"], st["nodes"],
                 st["edges"], st["longest_path_s"]),
              fill=(240, 240, 245))
    cw = max(req["canvas"]["width"], 1.0)
    ch = max(req["canvas"]["height"], 1.0)
    scale = min(1040.0 / cw, 380.0 / ch)
    by_id = {}
    for node in req["nodes"]:
        by_id.setdefault(node["id"], node)

    def box(node):
        x0 = 30 + node["x"] * scale
        y0 = 60 + node["y"] * scale
        return (x0, y0,
                x0 + max(node["width"] * scale, 8),
                y0 + max(node["height"] * scale, 8))

    for edge in req["edges"]:
        if not edge["known"]:
            continue
        a = box(by_id[edge["from"]])
        b = box(by_id[edge["to"]])
        draw.line([(a[2], (a[1] + a[3]) / 2.0),
                   (b[0], (b[1] + b[3]) / 2.0)],
                  fill=(200, 200, 215), width=2)
    for node in req["nodes"]:
        rect = box(node)
        draw.rectangle(rect, fill=_PALETTE_RGB.get(
            node["kind"], (120, 120, 140)))
        draw.text((rect[0] + 4, rect[1] + 4),
                  node["id"][:14], fill=(20, 20, 28))
        draw.text((rect[0] + 4, rect[1] + 20),
                  node["label"][:18],
                  fill=(20, 20, 28))
    total = max(req["duration_s"], st["timeline_s"],
                0.001)
    draw.rectangle([30, 470, 1070, 520],
                   fill=(40, 40, 52))
    for entry in req["timeline"]:
        if entry["duration_s"] <= 0:
            continue
        tx0 = 30 + 1040 * entry["start_s"] / total
        tx1 = 30 + 1040 * entry["end_s"] / total
        draw.rectangle(
            [tx0, 474, max(tx1 - 2, tx0 + 2), 516],
            fill=_PALETTE_RGB.get(
                entry["kind"], (120, 120, 140)))
        if tx1 - tx0 > 40:
            draw.text((tx0 + 4, 488),
                      entry["node"][:12],
                      fill=(20, 20, 28))
    notes = [
        "order %s" % ",".join(st["order"])[:64],
        "timeline %.3fs of %.3fs, longest %s %.3fs"
        % (st["timeline_s"], req["duration_s"],
           ",".join(st["longest_path"])[:36],
           st["longest_path_s"]),
        "orphans %s dead-ends %s overlaps %d "
        "crossings %d captions %.0f%%"
        % (st["orphans"] or "none",
           st["dead_ends"] or "none",
           st["overlap_count"], st["crossings"],
           100 * st["caption_coverage"]),
        "storycanvas sha %s" % req["sha256"][:16]]
    y = 540
    for note in notes:
        draw.text((30, y), note[:78],
                  fill=(180, 240, 200))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def storycanvas_svg_text(title, nodes, edges,
                         duration_s, **kwargs):
    """The node graph as SVG boxes and edge lines."""
    req = storycanvas_compile(title, nodes, edges,
                              duration_s, **kwargs)
    st = req["stats"]
    cw = max(req["canvas"]["width"], 1.0)
    ch = max(req["canvas"]["height"], 1.0)
    scale = min(1080.0 / cw, 420.0 / ch)
    by_id = {}
    for node in req["nodes"]:
        by_id.setdefault(node["id"], node)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="1100" height="520">',
             '<rect width="1100" height="520" '
             'fill="#181820"/>']
    for edge in req["edges"]:
        if not edge["known"]:
            continue
        a, b = by_id[edge["from"]], by_id[edge["to"]]
        parts.append(
            '<line id="edge-%s" x1="%.1f" y1="%.1f" '
            'x2="%.1f" y2="%.1f" stroke="#c8c8d7"/>'
            % (edge["id"],
               10 + (a["x"] + a["width"]) * scale,
               10 + (a["y"] + a["height"] / 2.0)
               * scale,
               10 + b["x"] * scale,
               10 + (b["y"] + b["height"] / 2.0)
               * scale))
    for node in req["nodes"]:
        x = 10 + node["x"] * scale
        y = 10 + node["y"] * scale
        parts.append(
            '<rect id="node-%s" x="%.1f" y="%.1f" '
            'width="%.1f" height="%.1f" fill="%s"/>'
            % (node["id"], x, y,
               max(node["width"] * scale, 8),
               max(node["height"] * scale, 8),
               _PALETTE_HEX.get(node["kind"],
                                "#78788c")))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="#14141c" '
            'font-size="12">%s</text>'
            % (x + 4, y + 16, node["id"]))
    parts.append(
        '<text x="10" y="490" fill="#b4f0c8" '
        'font-size="13">storycanvas %s: %d nodes, '
        '%d edges, order %s, longest %.3fs</text>'
        % (req["title"], st["nodes"], st["edges"],
           ",".join(st["order"]),
           st["longest_path_s"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "canvas": d.get("canvas")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("storycanvas-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence")
                  or "").strip().lower()
    if licence != "contract-only":
        add("storycanvas-licence", "error",
            "licence %r is not contract-only "
            "(ganbo-gab/open-storyboard-canvas licence "
            "unverified; host outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = storycanvas_compile(
            d.get("title"), d.get("nodes"),
            d.get("edges"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("storycanvas-invalid-input", "error",
            str(exc),
            "declare nodes/edges the compiler can hold",
            "placed")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"nodes": st["nodes"],
                 "edges": st["edges"],
                 "order": st["order"],
                 "longest_path_s":
                     st["longest_path_s"],
                 "timeline_s": st["timeline_s"],
                 "sha256": proof["sha256"]}
        if st["no_nodes"]:
            add("storycanvas-no-nodes", "error",
                "no nodes declared",
                "declare the canvas nodes", "placed")
        if st["no_edges"]:
            add("storycanvas-no-edges", "error",
                "no edges declared",
                "wire the nodes together", "wired")
        if st["duplicate_nodes"] \
                or st["duplicate_edges"]:
            add("storycanvas-duplicate-id", "error",
                "duplicate node(s) %s edge(s) %s"
                % (st["duplicate_nodes"],
                   st["duplicate_edges"]),
                "one id per node, one edge per pair",
                "placed")
        if st["unknown_node_kinds"] \
                or st["unknown_edge_kinds"]:
            add("storycanvas-unknown-kind", "error",
                "unknown node kind(s) %s edge kind(s) %s"
                % (st["unknown_node_kinds"],
                   st["unknown_edge_kinds"]),
                "use declared node/edge kinds",
                "placed")
        if st["unknown_endpoints"]:
            add("storycanvas-unknown-endpoint",
                "error",
                "edge(s) to undeclared node(s): %s"
                % (st["unknown_endpoints"],),
                "wire only declared nodes", "wired")
        if st["self_loops"]:
            add("storycanvas-self-loop", "error",
                "node(s) wired to themselves: %s"
                % (st["self_loops"],),
                "remove self-loops", "wired")
        if st["in_cycle"]:
            add("storycanvas-cycle", "error",
                "node(s) in a cycle, never ordered: %s"
                % (st["in_cycle"],),
                "break the cycle", "ordered")
        if st["no_start"]:
            add("storycanvas-no-start", "error",
                "no start node declared",
                "declare where the board begins",
                "ordered")
        if st["unreachable"]:
            add("storycanvas-unreachable", "error",
                "node(s) unreachable from start: %s"
                % (st["unreachable"],),
                "wire every node into the flow",
                "ordered")
        if st["out_of_bounds"]:
            add("storycanvas-out-of-bounds", "error",
                "node(s) outside the canvas: %s"
                % (st["out_of_bounds"],),
                "keep every node on the canvas",
                "placed")
        if st["timeline_outside"]:
            add("storycanvas-timeline-outside",
                "error",
                "timeline tiles %.3fs past the %.3fs "
                "piece" % (st["timeline_s"],
                           proof["duration_s"]),
                "keep the timeline inside the duration",
                "timed")
        if st["caption_coverage"] < 0.5:
            add("storycanvas-caption-coverage",
                "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("storycanvas-unlabelled", "warning",
                "unlabelled node id(s) %s"
                % (st["unlabelled"],),
                "label every node", "placed")
        if st["orphans"]:
            add("storycanvas-orphan", "warning",
                "isolated node(s): %s"
                % (st["orphans"],),
                "wire or drop isolated nodes",
                "ordered")
        if st["dead_ends"]:
            add("storycanvas-dead-end", "warning",
                "node(s) end nowhere: %s"
                % (st["dead_ends"],),
                "wire dead ends onward or mark end",
                "ordered")
        if not st["ends"]:
            add("storycanvas-no-end", "warning",
                "no end node declared",
                "declare where the board finishes",
                "ordered")
        if st["overlaps"]:
            add("storycanvas-overlap", "warning",
                "%d node pair(s) overlap on the "
                "canvas: %s"
                % (st["overlap_count"],
                   st["overlaps"][:4]),
                "spread overlapping nodes apart",
                "placed")
        if st["branch_unlabelled"]:
            add("storycanvas-branch-unlabelled",
                "warning",
                "branch edge(s) without a label: %s"
                % (st["branch_unlabelled"],),
                "label every branch choice", "wired")
        if st["crossings"]:
            add("storycanvas-crossing", "warning",
                "%d edge crossing(s) on the canvas"
                % st["crossings"],
                "reroute crossing edges", "placed")
        if st["zero_duration_shots"]:
            add("storycanvas-zero-duration",
                "warning",
                "shot/scene node(s) with no duration: %s"
                % (st["zero_duration_shots"],),
                "give every shot screen time", "timed")
        if st["long_nodes"]:
            add("storycanvas-long-node", "warning",
                "node(s) held over 10s: %s"
                % (st["long_nodes"],),
                "split long nodes", "timed")
        if st["duplicate_labels"]:
            add("storycanvas-duplicate-label",
                "warning",
                "label(s) shared by nodes: %s"
                % (st["duplicate_labels"],),
                "one label per node", "placed")
        if st["timeline_s"] \
                and not st["timeline_outside"] \
                and st["timeline_coverage"] < 0.99:
            add("storycanvas-timeline-gap", "warning",
                "timeline tiles only %.0f%% of the piece"
                % (100 * st["timeline_coverage"]),
                "tile the whole duration", "timed")
        if st["fast_captions"]:
            add("storycanvas-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("storycanvas-rendered-mismatch",
                    "error",
                    "rendered storycanvas compile "
                    "differs from storycanvas_compile "
                    "output",
                    "ship storycanvas_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in STORYCANVAS_STATUSES:
        add("storycanvas-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("storycanvas-output-failed", "error",
            "storycanvas marked failed",
            "recompile the canvas; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "storycanvas", raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "storycanvas",
        ("board", "licence", "title", "nodes",
         "edges", "duration_s"),
        _compile_kwargs)


def storycanvas_plan(d):
    """Plan the storycanvas gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "nodes", "edges", "duration_s", "captions",
    "canvas", "rendered": <storycanvas_compile
    output>, "status", "accepted": [...]}. Ready
    needs zero errors AND completeness AND
    verification."""
    return _gate_plan("storycanvas", _normalise,
                      _evaluate, d)


def storycanvas_check(plan):
    """Validate a :func:`storycanvas_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("storycanvas", "a",
                       _evaluate,
                       storycanvas_coverage, plan)


def storycanvas_report(plan):
    """Gate result + per-code counts for one canvas."""
    return _gate_report(storycanvas_check,
                        storycanvas_text, plan)


def storycanvas_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("storycanvas",
                      storycanvas_check, plan)


def storycanvas_coverage():
    """The seven storycanvas guarantees, all
    enforced, plus honest pipeline coverage: this
    module compiles the declared nodes/edges itself
    (topological order, cycles, reachability,
    orphans/dead ends, layout overlap/bounds,
    crossings, longest-duration path, timeline
    tiling, caption coverage); the canvas host
    (ganbo-gab/open-storyboard-canvas licence
    unverified, contract only), the 3D director
    stage, drawing tools and host file write stay
    outside."""
    return _gate_coverage(
        STORYCANVAS_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("placed", "covered",
             "node kinds, bounds, overlaps"),
            ("wired", "covered",
             "edge kinds, endpoints, branches"),
            ("ordered", "covered",
             "topo order, cycles, reachability"),
            ("timed", "covered",
             "timeline tiling, longest path"),
            ("captioned", "covered",
             "coverage, reading speed"),
            ("rendered", "covered",
             "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    nodes, edges, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "storycanvas needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("nodes") is None \
                or bundle.get("edges") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "storycanvas needs rendered, or "
                "title+nodes+edges+duration_s")
        bundle["rendered"] = storycanvas_compile(
            bundle["title"], bundle["nodes"],
            bundle["edges"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = storycanvas_report(
        storycanvas_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد كانفس الستوري بورد العقدي: عقد "
        "كانفس معلنة وحواف مكتوبة الأنواع تُجمَّع "
        "إلى رسم عقدي بترتيب طوبولوجي وكشف دورات "
        "ووصول من البداية ويتامى ونهايات ميتة "
        "وتداخل وحدود وتقاطعات وأطول مسار بالمدة "
        "وتبليط خط زمني، والدوري والمجهول وخارج "
        "الكانفس وخارج الخط يحظرون، وتغطية "
        "التعليقات تُقاس، وورقة PNG ورسم SVG "
        "وفصول وبيان قبل الشحن (storycanvas "
        "storyboard canvas node graph topological "
        "cycle branch merge longest path)",
        "board{name}, licence, title, nodes, "
        "edges, duration_s, captions?, canvas?, "
        "rendered? | title+nodes+edges+duration_s, "
        "accepted?"),
}
