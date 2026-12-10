"""بوابة قراءة المخطط الراجعة (film.readback).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``readback`` في القلم الحي: الوكيل يرسم
مخططًا، والإنسان يعدّله بيده على لوحة حية، وقبل أن
يلمسه الوكيل ثانية يجب أن يقرأ الحالة الحالية
راجعًا — مقارنة بآخر نسخة له، وتغييرات الإنسان
مؤطَّرة، ونسخة ما قبل التعديل قابلة للاسترجاع.
فكرة مضيف مخططات مدروسة منها (رخصة المصدر غير
متحقق منها كما دوّنها القلم؛ المضيف نفسه غير
مضمّن) — عقد فقط، لا مضيف ولا كود منسوخ أو مطلوب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.feedback`` تدير ملاحظات الإنسان المثبّتة،
و``film.inklayer``/``film.cosprite`` ضربات وطبقات،
و``native_graph`` يرسم مخططات إنتاج؛ لا شيء قبلها
قارن سلسلة نسخ عقد/حواف أو أثبت أن الوكيل رأى
تعديلات الإنسان اليدوية قبل أن يكمل.

- :func:`readback_compile` قراءة راجعة ومقارنة.
- :func:`readback_svg_text` المخطط والتغييرات مؤطَّرة.
- :func:`readback_png_bytes` ورقة المخطط والملخص.
- البوابة ``readback_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, versions,
  read_back_version, outline_s, rendered, status,
  accepted} بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف المخططات يبقى خارجًا؛ البوابة تحكم
على سلسلة النسخ المعلنة هنا، لا تقرأ لوحة حية.
"""

import hashlib
import html
import io
import json
import math

from .gate_report import gate_report as _gate_report

CAPABILITY = "film.readback"

READBACK_GUARANTEES = (
    ("declared", "film declared; licence contract-only "
     "(source licence unverified, host stays outside)"),
    ("readback", "the version read back is the latest "
     "canvas state, hashed node/edge by node/edge"),
    ("diffed", "human edits since the agent's last "
     "version diffed: added/removed/moved/relabelled/"
     "resized nodes, added/removed/retargeted edges"),
    ("outlined", "every changed element outlined for a "
     "declared number of seconds with a change bbox"),
    ("restorable", "the agent's pre-edit version is "
     "pinned by hash; undo steps to it counted"),
    ("rendered", "read-back diagram rendered as a real "
     "PNG sheet and SVG with changes outlined"),
)
READBACK_STATUSES = ("completed", "failed")
READBACK_MAX_VERSIONS = 32
READBACK_MAX_NODES = 512
READBACK_MAX_EDGES = 1024


def _num(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("%s must be finite" % what)
    return number


def _digest(payload):
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True,
        separators=(",", ":")).encode("utf-8")).hexdigest()


def _canonical_version(raw):
    if not isinstance(raw, dict):
        raise ValueError("version must be a dict")
    vid = str(raw.get("id") or "").strip()
    author = str(raw.get("author") or "").strip().lower()
    if not vid:
        raise ValueError("version id required")
    if author not in ("agent", "human"):
        raise ValueError(
            "version %s author agent/human" % vid)
    nodes_raw = raw.get("nodes")
    if not isinstance(nodes_raw, list) or not nodes_raw \
            or len(nodes_raw) > READBACK_MAX_NODES:
        raise ValueError(
            "version %s nodes 1..%d"
            % (vid, READBACK_MAX_NODES))
    nodes = {}
    for node in nodes_raw:
        if not isinstance(node, dict):
            raise ValueError("node must be a dict")
        nid = str(node.get("id") or "").strip()
        if not nid or nid in nodes:
            raise ValueError(
                "version %s node ids unique" % vid)
        width = _num(node.get("w", 120), "node w")
        height = _num(node.get("h", 48), "node h")
        if width <= 0 or height <= 0:
            raise ValueError("node %s w/h > 0" % nid)
        nodes[nid] = {
            "id": nid,
            "label": str(node.get("label") or "").strip(),
            "shape": str(node.get("shape")
                         or "rect").strip().lower(),
            "x": _num(node.get("x"), "node x"),
            "y": _num(node.get("y"), "node y"),
            "w": width, "h": height}
    edges_raw = raw.get("edges") or []
    if not isinstance(edges_raw, list) \
            or len(edges_raw) > READBACK_MAX_EDGES:
        raise ValueError(
            "version %s edges 0..%d"
            % (vid, READBACK_MAX_EDGES))
    edges = {}
    for edge in edges_raw:
        if not isinstance(edge, dict):
            raise ValueError("edge must be a dict")
        eid = str(edge.get("id") or "").strip()
        source = str(edge.get("source") or "").strip()
        target = str(edge.get("target") or "").strip()
        if not eid or eid in edges:
            raise ValueError(
                "version %s edge ids unique" % vid)
        if source not in nodes or target not in nodes:
            raise ValueError(
                "edge %s endpoints must be nodes" % eid)
        if source == target:
            raise ValueError(
                "edge %s is a self-loop" % eid)
        edges[eid] = {
            "id": eid, "source": source, "target": target,
            "label": str(edge.get("label") or "").strip()}
    canonical = {
        "id": vid, "author": author,
        "nodes": [nodes[key] for key in sorted(nodes)],
        "edges": [edges[key] for key in sorted(edges)]}
    canonical["sha256"] = _digest(canonical)
    return canonical


def _diff_versions(old, new):
    old_nodes = {n["id"]: n for n in old["nodes"]}
    new_nodes = {n["id"]: n for n in new["nodes"]}
    old_edges = {e["id"]: e for e in old["edges"]}
    new_edges = {e["id"]: e for e in new["edges"]}
    moved, relabelled, resized = [], [], []
    for nid in sorted(old_nodes.keys() & new_nodes.keys()):
        before, after = old_nodes[nid], new_nodes[nid]
        distance = math.hypot(after["x"] - before["x"],
                              after["y"] - before["y"])
        if distance > 0.5:
            moved.append({
                "id": nid,
                "from": [before["x"], before["y"]],
                "to": [after["x"], after["y"]],
                "distance": round(distance, 2)})
        if before["label"] != after["label"]:
            relabelled.append({
                "id": nid, "from": before["label"],
                "to": after["label"]})
        if (before["w"], before["h"], before["shape"]) \
                != (after["w"], after["h"],
                    after["shape"]):
            resized.append({
                "id": nid,
                "from": [before["w"], before["h"],
                         before["shape"]],
                "to": [after["w"], after["h"],
                       after["shape"]]})
    retargeted, edge_relabelled = [], []
    for eid in sorted(old_edges.keys() & new_edges.keys()):
        before, after = old_edges[eid], new_edges[eid]
        if (before["source"], before["target"]) != \
                (after["source"], after["target"]):
            retargeted.append({
                "id": eid,
                "from": [before["source"],
                         before["target"]],
                "to": [after["source"], after["target"]]})
        if before["label"] != after["label"]:
            edge_relabelled.append({
                "id": eid, "from": before["label"],
                "to": after["label"]})
    diff = {
        "nodes_added": sorted(
            new_nodes.keys() - old_nodes.keys()),
        "nodes_removed": sorted(
            old_nodes.keys() - new_nodes.keys()),
        "nodes_moved": moved,
        "nodes_relabelled": relabelled,
        "nodes_resized": resized,
        "edges_added": sorted(
            new_edges.keys() - old_edges.keys()),
        "edges_removed": sorted(
            old_edges.keys() - new_edges.keys()),
        "edges_retargeted": retargeted,
        "edges_relabelled": edge_relabelled}
    diff["changed_nodes"] = sorted(
        set(diff["nodes_added"])
        | set(diff["nodes_removed"])
        | {entry["id"] for entry in moved}
        | {entry["id"] for entry in relabelled}
        | {entry["id"] for entry in resized})
    diff["changed_edges"] = sorted(
        set(diff["edges_added"])
        | set(diff["edges_removed"])
        | {entry["id"] for entry in retargeted}
        | {entry["id"] for entry in edge_relabelled})
    diff["change_count"] = len(diff["changed_nodes"]) \
        + len(diff["changed_edges"])
    return diff


def _graph_stats(read):
    parent = {n["id"]: n["id"] for n in read["nodes"]}

    def find(node_id):
        while parent[node_id] != node_id:
            parent[node_id] = parent[parent[node_id]]
            node_id = parent[node_id]
        return node_id

    degree = {n["id"]: 0 for n in read["nodes"]}
    for edge in read["edges"]:
        degree[edge["source"]] += 1
        degree[edge["target"]] += 1
        root_a, root_b = find(edge["source"]), \
            find(edge["target"])
        if root_a != root_b:
            parent[root_a] = root_b
    components = len({find(n["id"]) for n in read["nodes"]})
    return components, degree


def readback_compile(versions, read_back_version=None,
                     outline_s=3.0):
    """Read back a diagram after human hand edits.

    ``versions`` is the version chain [{id, author
    agent/human, nodes [{id,label,x,y,w,h,shape}], edges
    [{id,source,target,label}]}]. The read-back version
    (default latest) is diffed against the agent's last
    version at or before it; changed elements are
    outlined for ``outline_s`` seconds; the agent
    version is pinned for restore. Structural problems
    raise ValueError."""
    outline_s = _num(outline_s, "outline_s")
    if not 0.5 <= outline_s <= 30.0:
        raise ValueError("outline_s 0.5..30")
    if not isinstance(versions, list) \
            or not 2 <= len(versions) \
            <= READBACK_MAX_VERSIONS:
        raise ValueError(
            "versions 2..%d" % READBACK_MAX_VERSIONS)
    chain = [_canonical_version(v) for v in versions]
    ids = [v["id"] for v in chain]
    if len(set(ids)) != len(ids):
        raise ValueError("version ids unique")
    if read_back_version is None:
        read_idx = len(chain) - 1
    elif read_back_version in ids:
        read_idx = ids.index(read_back_version)
    else:
        raise ValueError(
            "read_back_version %r not in chain"
            % (read_back_version,))
    read = chain[read_idx]
    agent_idx = next(
        (i for i in range(read_idx, -1, -1)
         if chain[i]["author"] == "agent"), None)
    if agent_idx is None:
        raise ValueError(
            "no agent version at or before read-back")
    agent = chain[agent_idx]
    diff = _diff_versions(agent, read)
    components, degree = _graph_stats(read)
    read_nodes = {n["id"]: n for n in read["nodes"]}
    agent_nodes = {n["id"]: n for n in agent["nodes"]}
    boxes = []
    for nid in diff["changed_nodes"]:
        node = read_nodes.get(nid) or agent_nodes[nid]
        boxes.append((node["x"], node["y"],
                      node["x"] + node["w"],
                      node["y"] + node["h"]))
    bbox = [min(b[0] for b in boxes),
            min(b[1] for b in boxes),
            max(b[2] for b in boxes),
            max(b[3] for b in boxes)] if boxes else None
    stats = {
        "versions": len(chain),
        "read_back_version": read["id"],
        "read_back_author": read["author"],
        "is_latest": read_idx == len(chain) - 1,
        "agent_version": agent["id"],
        "human_versions_since_agent":
            read_idx - agent_idx,
        "nodes": len(read["nodes"]),
        "edges": len(read["edges"]),
        "components": components,
        "orphans": sorted(
            nid for nid, deg in degree.items() if deg == 0),
        "unlabelled": sorted(
            n["id"] for n in read["nodes"]
            if not n["label"]),
        "max_degree": max(degree.values()),
        "cycle_rank": len(read["edges"])
        - len(read["nodes"]) + components,
        "change_count": diff["change_count"],
        "changed_share": round(
            diff["change_count"] / max(
                1, len(read["nodes"]) + len(read["edges"])),
            4),
        "outlined": diff["change_count"],
        "outline_s": outline_s,
        "change_bbox": bbox,
        "restore_to": agent["id"],
        "restore_sha256": agent["sha256"],
        "undo_steps": read_idx - agent_idx}
    out = {
        "versions": [{"id": v["id"],
                      "author": v["author"],
                      "nodes": len(v["nodes"]),
                      "edges": len(v["edges"]),
                      "sha256": v["sha256"]}
                     for v in chain],
        "read_back": read,
        "diff": diff,
        "stats": stats}
    out["sha256"] = _digest(out)
    return out


def readback_svg_text(versions, read_back_version=None,
                      outline_s=3.0):
    """SVG of the read-back diagram, changes outlined."""
    req = readback_compile(versions, read_back_version,
                           outline_s)
    read = req["read_back"]
    changed = set(req["diff"]["changed_nodes"])
    changed_edges = set(req["diff"]["changed_edges"])
    nodes = {n["id"]: n for n in read["nodes"]}
    pad = 30
    width = max(n["x"] + n["w"]
                for n in read["nodes"]) + pad
    height = max(n["y"] + n["h"]
                 for n in read["nodes"]) + pad + 24
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="%d" height="%d">'
             % (width, height),
             '<rect width="100%" height="100%" '
             'fill="#181824"/>']
    for edge in read["edges"]:
        a, b = nodes[edge["source"]], nodes[edge["target"]]
        colour = "#E4572E" if edge["id"] in changed_edges \
            else "#8A8AA3"
        parts.append(
            '<line x1="%.1f" y1="%.1f" x2="%.1f" '
            'y2="%.1f" stroke="%s" stroke-width="2"/>'
            % (a["x"] + a["w"] / 2, a["y"] + a["h"] / 2,
               b["x"] + b["w"] / 2, b["y"] + b["h"] / 2,
               colour))
    for node in read["nodes"]:
        stroke = "#E4572E" if node["id"] in changed \
            else "#F2C14E"
        dash = ' stroke-dasharray="6 3"' \
            if node["id"] in changed else ""
        parts.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" '
            'height="%.1f" rx="8" fill="#23233A" '
            'stroke="%s" stroke-width="2"%s/>'
            % (node["x"], node["y"], node["w"],
               node["h"], stroke, dash))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="#EDEDF2" '
            'font-size="13" text-anchor="middle">%s'
            '</text>'
            % (node["x"] + node["w"] / 2,
               node["y"] + node["h"] / 2 + 4,
               html.escape(node["label"] or node["id"])))
    st = req["stats"]
    parts.append(
        '<text x="12" y="%.1f" fill="#B4B4C3" '
        'font-size="12">readback %s: %d change(s) '
        'outlined %.0fs, restore %s</text>'
        % (height - 8, st["read_back_version"],
           st["change_count"], st["outline_s"],
           st["restore_to"]))
    parts.append("</svg>")
    return "\n".join(parts)


def readback_png_bytes(versions, read_back_version=None,
                       outline_s=3.0):
    """PNG sheet of the read-back diagram + diff summary."""
    from PIL import Image, ImageDraw
    req = readback_compile(versions, read_back_version,
                           outline_s)
    read = req["read_back"]
    changed = set(req["diff"]["changed_nodes"])
    changed_edges = set(req["diff"]["changed_edges"])
    nodes = {n["id"]: n for n in read["nodes"]}
    img = Image.new("RGB", (960, 540), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    max_x = max(n["x"] + n["w"] for n in read["nodes"])
    max_y = max(n["y"] + n["h"] for n in read["nodes"])
    scale = min(900 / max(1.0, max_x),
                400 / max(1.0, max_y))

    def pt(x, y):
        return (30 + x * scale, 30 + y * scale)

    for edge in read["edges"]:
        a, b = nodes[edge["source"]], nodes[edge["target"]]
        draw.line(
            [pt(a["x"] + a["w"] / 2, a["y"] + a["h"] / 2),
             pt(b["x"] + b["w"] / 2, b["y"] + b["h"] / 2)],
            fill=(228, 87, 46)
            if edge["id"] in changed_edges
            else (138, 138, 163), width=2)
    for node in read["nodes"]:
        x0, y0 = pt(node["x"], node["y"])
        x1, y1 = pt(node["x"] + node["w"],
                    node["y"] + node["h"])
        outline = (228, 87, 46) if node["id"] in changed \
            else (242, 193, 78)
        draw.rounded_rectangle(
            [x0, y0, x1, y1], radius=8,
            fill=(35, 35, 58), outline=outline, width=3)
        label = node["label"] or node["id"]
        draw.text(((x0 + x1) / 2 - 4 * len(label),
                   (y0 + y1) / 2 - 6),
                  label, fill=(237, 237, 242))
    st, diff = req["stats"], req["diff"]
    lines = [
        "readback %s (agent %s): %d node(s), %d edge(s), "
        "%d component(s)"
        % (st["read_back_version"], st["agent_version"],
           st["nodes"], st["edges"], st["components"]),
        "human changes: +%s -%s moved %s relabelled %s"
        % (diff["nodes_added"], diff["nodes_removed"],
           [m["id"] for m in diff["nodes_moved"]],
           [m["id"] for m in diff["nodes_relabelled"]]),
        "outlined %d for %.0fs; restore %s sha %s"
        % (st["outlined"], st["outline_s"],
           st["restore_to"], st["restore_sha256"][:16]),
        "readback sha %s" % req["sha256"][:16]]
    y = 450
    for line in lines:
        draw.text((30, y), line[:110],
                  fill=(180, 180, 195))
        y += 22
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _compile_kwargs(bundle):
    return {"read_back_version":
            bundle.get("read_back_version"),
            "outline_s": bundle.get("outline_s", 3.0)}


def _raw_findings(bundle):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = bundle.get("film") \
        if isinstance(bundle, dict) else None
    if not isinstance(film, dict) \
            or not str(film.get("name") or "").strip():
        add("readback-film-undeclared", "error",
            "film name not declared", "declare film {name}")
    licence = str(bundle.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("readback-licence", "error",
            "licence %r is not contract-only (source "
            "licence unverified)" % (bundle.get("licence"),),
            "declare contract-only; the diagram host "
            "stays outside")
    rendered = bundle.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = readback_compile(bundle.get("versions"),
                                 **_compile_kwargs(bundle))
    except (ValueError, TypeError) as exc:
        add("readback-invalid-input", "error", str(exc),
            "declare a version chain with valid "
            "nodes/edges", "readback")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"read_back_version":
                     st["read_back_version"],
                 "agent_version": st["agent_version"],
                 "change_count": st["change_count"],
                 "nodes": st["nodes"],
                 "edges": st["edges"],
                 "sha256": proof["sha256"]}
        if not st["is_latest"]:
            add("readback-stale", "error",
                "read back %s but the canvas has moved "
                "on; the agent is editing blind"
                % st["read_back_version"],
                "read back the latest version first",
                "readback")
        if st["human_versions_since_agent"] == 0:
            add("readback-no-human-edit", "warning",
                "no human version since the agent's; "
                "nothing was hand-edited",
                "confirm the human finished editing",
                "diffed")
        elif st["change_count"] == 0:
            add("readback-empty-diff", "warning",
                "human version(s) changed nothing",
                "check the human edits saved", "diffed")
        if st["changed_share"] > 0.5:
            add("readback-heavy-rewrite", "warning",
                "human changed %.0f%% of elements"
                % (100 * st["changed_share"]),
                "re-plan around the human diagram",
                "diffed")
        if st["orphans"]:
            add("readback-orphans", "warning",
                "orphan node(s) with no edges: %s"
                % (st["orphans"],),
                "connect or remove orphans", "diffed")
        if st["components"] > 1:
            add("readback-disconnected", "warning",
                "diagram has %d disconnected components"
                % st["components"],
                "connect the components", "diffed")
        if st["unlabelled"]:
            add("readback-unlabelled", "warning",
                "unlabelled node(s): %s"
                % (st["unlabelled"],),
                "label every node", "readback")
        if complete:
            if rendered != proof:
                add("readback-rendered-mismatch", "error",
                    "rendered readback differs from "
                    "readback_compile output",
                    "ship readback_compile(...) verbatim",
                    "readback")
            else:
                verified = True
    status = bundle.get("status", "completed")
    if status not in READBACK_STATUSES:
        add("readback-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("readback-output-failed", "error",
            "readback marked failed",
            "re-read the canvas; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    final = []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason")
                           or "").strip():
            final.append({
                "code": "readback-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "readback-accept-unknown-code",
                "severity": "error",
                "message": "accepted unknown code %r"
                           % (code,),
                "hint": "waive only findings that exist",
                "guarantee": "accepted"})
            continue
        accepted_codes.add(code)
    waived = sorted(accepted_codes)
    final.extend(f for f in raw
                 if f["code"] not in accepted_codes)
    return final, waived


def _evaluate(bundle):
    raw, complete, verified, facts = _raw_findings(bundle)
    accepted = bundle.get("accepted")
    accepted = accepted if isinstance(accepted, list) \
        else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(bundle):
    if not isinstance(bundle, dict):
        raise ValueError("readback bundle must be a dict")
    out = {"film": bundle.get("film"),
           "licence": bundle.get("licence"),
           "versions": bundle.get("versions")}
    out.update(_compile_kwargs(bundle))
    out.update({"rendered": bundle.get("rendered"),
                "status": bundle.get("status", "completed"),
                "accepted": bundle.get("accepted") or []})
    return out


def _counts(findings):
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return errors, warnings


def readback_plan(bundle):
    """Plan the diagram read-back gate. ``bundle`` is
    {"film": {"name"}, "licence": "contract-only",
    "versions", "read_back_version", "outline_s",
    "rendered": <readback_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors, warnings = _counts(findings)
    normalised.update({
        "kind": "readback", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "readback_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "readback_verified": verified,
        "facts": facts})
    return normalised


def readback_check(plan):
    """Validate a :func:`readback_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "readback":
        raise ValueError("not a readback_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors, warnings = _counts(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "readback_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "readback_verified": verified,
            "facts": facts,
            "coverage": readback_coverage()}


def readback_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(readback_check, readback_text,
                        plan)


def readback_text(plan):
    """One-line summary + one line per finding."""
    result = readback_check(plan)
    lines = ["readback: %d error(s), %d warning(s), "
             "readback_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["readback_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for finding in result["findings"]:
        lines.append("[%s] %s"
                     % (finding["code"],
                        finding["message"]))
    return "\n".join(lines)


def readback_coverage():
    """The six diagram read-back guarantees, all
    enforced, plus honest pipeline coverage: the chain
    is diffed and rendered PNG+SVG here; the diagram
    host stays outside."""
    return {"total": len(READBACK_GUARANTEES),
            "enforced": len(READBACK_GUARANTEES),
            "guarantees": [g[0]
                           for g in READBACK_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, contract-only licence"},
                {"stage": "readback", "status": "covered",
                 "note": "latest version, hashed chain"},
                {"stage": "diffed", "status": "covered",
                 "note": "human edits vs agent version"},
                {"stage": "outlined", "status": "covered",
                 "note": "changed ids + bbox + seconds"},
                {"stage": "restorable", "status": "covered",
                 "note": "agent version pinned, undo steps"},
                {"stage": "rendered", "status": "covered",
                 "note": "PNG sheet + SVG outlined"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, versions} فيُقاس
    هنا (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما
    هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("readback needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("versions"):
            raise ValueError(
                "readback needs rendered, or versions")
        bundle["rendered"] = readback_compile(
            bundle["versions"], **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = readback_report(readback_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة قراءة المخطط الراجعة: آخر نسخة تُقرأ "
        "وتُهشَّم عقدة عقدة وحافة حافة وتُقارن بآخر "
        "نسخة للوكيل — المضاف والمحذوف والمنقول "
        "والمعاد تسميته والمغيَّر حجمه وحوافه — "
        "والتغييرات مؤطَّرة بثوانٍ معلنة وصندوق "
        "تغيير، ونسخة الوكيل مثبّتة بالهاش للاسترجاع "
        "وخطوات التراجع تُعدّ، ورسم PNG وSVG "
        "بالتغييرات مؤطَّرة — تحكم على أن الوكيل رأى "
        "تعديلات الإنسان قبل أن يكمل",
        "film{name}, licence, versions, "
        "read_back_version?, outline_s?, rendered? | "
        "versions, accepted?"),
}
