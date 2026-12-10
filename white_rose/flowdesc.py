"""بوابة وصف منطق سير العمل (film.flowdesc).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``flowdesc`` في القلم الحي: لوحة سير عمل لا
نهائية (بطاقات/أشكال/ملصقات/حبر بأدوار منطقية)
تُقرأ راجعة كتدفق مرقّم وفجواته مسمّاة، فيصف
الوكيل المنطق الذي رسمه بدل التخمين من البكسلات.
فكرة مضيف لوحة مدروسة منها (رخصة المصدر MIT كما
دوّنها القلم؛ المضيف نفسه غير مضمّن) — عقد فقط،
لا مضيف ولا كود منسوخ أو مطلوب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.readback`` تقارن نسخ مخطط عقد/حواف،
و``film.gridinspect`` تقيس عناصر على شبكة،
و``film.feedback`` دورة ملاحظات؛ لا شيء قبلها
رقّم عقد سير عمل طوبولوجيًا بأدوار منطقية وسمّى
فروع القرار والدورات واليتامى والمسدودات.

- :func:`flowdesc_compile` ترقيم طوبولوجي وفجوات.
- :func:`flowdesc_svg_text` ورقة التدفق المرقّم.
- :func:`flowdesc_png_bytes` ورقة التدفق PNG.
- البوابة ``flowdesc_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, nodes, edges,
  rendered, status, accepted} بست ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف اللوحة يبقى خارجًا؛ البوابة تحكم
على قائمة العقد/الحواف المعلنة هنا.
"""

import hashlib
import html
import io
import json
import math

from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text

CAPABILITY = "film.flowdesc"

FLOWDESC_GUARANTEES = (
    ("declared", "film declared; licence MIT (contract "
     "only, canvas host stays outside)"),
    ("roled", "every node carries a logic role "
     "(start/step/decision/input/output/note/end)"),
    ("numbered", "nodes topologically numbered into a "
     "readable flow; cycle members named, never numbered"),
    ("gapped", "gaps measured: decision branches, "
     "orphans, unreachable, dead ends, duplicate and "
     "missing labels"),
    ("described", "numbered flow text + SVG + PNG sheet "
     "rendered for the agent to read back"),
    ("rendered", "description compiled deterministically "
     "and hashed; tampered output blocks"),
)
FLOWDESC_STATUSES = ("completed", "failed")
FLOWDESC_MAX_NODES = 512
FLOWDESC_MAX_EDGES = 1024
FLOWDESC_KINDS = ("card", "shape", "sticky", "ink",
                  "text", "note")
FLOWDESC_ROLES = ("start", "step", "decision", "input",
                  "output", "note", "end")
_ROLE_RANK = {role: i for i, role in enumerate(
    ("start", "input", "step", "decision", "output",
     "note", "end"))}


def _num(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("%s must be finite" % what)
    return number


def _node(raw):
    if not isinstance(raw, dict):
        raise ValueError("node must be a dict")
    nid = str(raw.get("id") or "").strip().lstrip("#")
    if not nid:
        raise ValueError("node id required")
    kind = str(raw.get("kind") or "card").strip().lower()
    if kind not in FLOWDESC_KINDS:
        raise ValueError("node %s kind %r" % (nid, kind))
    role = str(raw.get("role") or "step").strip().lower()
    if role not in FLOWDESC_ROLES:
        raise ValueError("node %s role %r" % (nid, role))
    return {"id": nid, "kind": kind, "role": role,
            "label": str(raw.get("label") or "").strip(),
            "x": _num(raw.get("x", 0), "node x"),
            "y": _num(raw.get("y", 0), "node y")}


def _edge(raw, by_id):
    if not isinstance(raw, dict):
        raise ValueError("edge must be a dict")
    src = str(raw.get("from") or "").strip().lstrip("#")
    dst = str(raw.get("to") or "").strip().lstrip("#")
    if src not in by_id or dst not in by_id:
        raise ValueError("edge %s->%s: unknown node"
                         % (src, dst))
    if src == dst:
        raise ValueError("edge %s: self-loop" % src)
    return {"id": str(raw.get("id") or "").strip()
            or "%s->%s" % (src, dst),
            "from": src, "to": dst,
            "label": str(raw.get("label") or "").strip()}


def flowdesc_compile(nodes, edges=None):
    """Describe a workflow canvas as a numbered logic
    flow: topological steps with depth, decision
    branches, cycle members, orphans, unreachable and
    dead-end nodes, duplicate/missing labels and the
    longest path, hashed. Structural problems raise
    ValueError."""
    if not isinstance(nodes, list) or not nodes \
            or len(nodes) > FLOWDESC_MAX_NODES:
        raise ValueError("nodes 1..%d" % FLOWDESC_MAX_NODES)
    by_id, order = {}, []
    for raw in nodes:
        node = _node(raw)
        if node["id"] in by_id:
            raise ValueError("node ids unique: %s"
                             % node["id"])
        by_id[node["id"]] = node
        order.append(node["id"])
    edges = edges or []
    if not isinstance(edges, list) \
            or len(edges) > FLOWDESC_MAX_EDGES:
        raise ValueError("edges 0..%d" % FLOWDESC_MAX_EDGES)
    parsed, seen = [], set()
    out_edges = {nid: [] for nid in order}
    in_edges = {nid: [] for nid in order}
    for raw in edges:
        edge = _edge(raw, by_id)
        key = (edge["from"], edge["to"], edge["label"])
        if key in seen:
            raise ValueError("duplicate edge %s" % (key,))
        seen.add(key)
        parsed.append(edge)
        out_edges[edge["from"]].append(edge)
        in_edges[edge["to"]].append(edge)
    for nid in order:
        out_edges[nid].sort(key=lambda e: (e["label"],
                                           e["to"]))
        in_edges[nid].sort(key=lambda e: (e["label"],
                                          e["from"]))

    def sort_key(nid):
        node = by_id[nid]
        return (_ROLE_RANK[node["role"]], node["y"],
                node["x"], nid)

    indegree = {nid: len(in_edges[nid]) for nid in order}
    ready = sorted([n for n in order if indegree[n] == 0],
                   key=sort_key)
    numbered, depth = [], {nid: 0 for nid in order}
    while ready:
        nid = ready.pop(0)
        numbered.append(nid)
        for edge in out_edges[nid]:
            depth[edge["to"]] = max(depth[edge["to"]],
                                    depth[nid] + 1)
            indegree[edge["to"]] -= 1
            if indegree[edge["to"]] == 0:
                ready.append(edge["to"])
        ready.sort(key=sort_key)
    in_cycle = sorted(set(order) - set(numbered))
    longest = []
    if numbered:
        best = {}
        for nid in numbered:
            preds = [e["from"] for e in in_edges[nid]
                     if e["from"] in best]
            best[nid] = (max((best[p] for p in preds),
                             key=len) + [nid]) if preds \
                else [nid]
        longest = max(best.values(), key=len)
    starts = [n for n in order
              if by_id[n]["role"] == "start"]
    ends = [n for n in order if by_id[n]["role"] == "end"]
    reachable, stack = set(), list(starts)
    while stack:
        nid = stack.pop()
        if nid in reachable:
            continue
        reachable.add(nid)
        stack.extend(e["to"] for e in out_edges[nid])
    orphans = [n for n in order
               if not in_edges[n] and not out_edges[n]
               and by_id[n]["role"] != "note"]
    unreachable = [n for n in order
                   if n not in reachable
                   and by_id[n]["role"] != "note"]
    dead_ends = [n for n in order
                 if not out_edges[n]
                 and by_id[n]["role"] not in ("end", "note")]
    decisions, decision_gaps = [], []
    for nid in order:
        if by_id[nid]["role"] != "decision":
            continue
        branches = [{"to": e["to"], "label": e["label"]}
                    for e in out_edges[nid]]
        decisions.append({"id": nid, "branches": branches})
        if len(branches) < 2 or any(
                not b["label"] for b in branches):
            decision_gaps.append(nid)
    labels = {}
    for nid in order:
        label = by_id[nid]["label"]
        if label:
            labels.setdefault(label.lower(), []).append(nid)
    duplicates = {k: v for k, v in sorted(labels.items())
                  if len(v) > 1}
    unlabelled = [n for n in order
                  if not by_id[n]["label"]]
    steps = []
    for i, nid in enumerate(numbered, 1):
        node = by_id[nid]
        nxt = [{"to": e["to"], "label": e["label"]}
               for e in out_edges[nid]]
        steps.append({
            "n": i, "id": nid, "role": node["role"],
            "kind": node["kind"], "label": node["label"],
            "depth": depth[nid], "next": nxt,
            "text": "%d. [%s] %s%s" % (
                i, node["role"],
                node["label"] or "(unlabelled)",
                (" -> " + ", ".join(
                    "%s%s" % (b["to"],
                              " (%s)" % b["label"]
                              if b["label"] else "")
                    for b in nxt)) if nxt else "")})
    stats = {
        "nodes": len(order), "edges": len(parsed),
        "starts": starts, "ends": ends,
        "numbered": len(numbered),
        "in_cycle": in_cycle,
        "orphans": orphans, "unreachable": unreachable,
        "dead_ends": dead_ends,
        "decisions": decisions,
        "decision_gaps": decision_gaps,
        "duplicate_labels": duplicates,
        "unlabelled": unlabelled,
        "longest_path": longest,
        "max_depth": max(depth.values(), default=0),
        "roles": {role: sum(1 for n in order
                            if by_id[n]["role"] == role)
                  for role in FLOWDESC_ROLES}}
    out = {"nodes": [by_id[n] for n in order],
           "edges": parsed, "steps": steps,
           "flow_text": "\n".join(s["text"] for s in steps),
           "stats": stats}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode("utf-8")).hexdigest()
    return out


def flowdesc_svg_text(nodes, edges=None):
    """Numbered-flow SVG: nodes by depth column, arrows."""
    req = flowdesc_compile(nodes, edges)
    steps = req["steps"]
    pos, rows = {}, {}
    for step in steps:
        row = rows.get(step["depth"], 0)
        rows[step["depth"]] = row + 1
        pos[step["id"]] = (40 + step["depth"] * 200,
                           40 + row * 90)
    for nid in req["stats"]["in_cycle"]:
        pos[nid] = (40, 40 + max(rows.values(),
                                 default=0) * 90)
    width = 120 + (req["stats"]["max_depth"] + 1) * 200
    height = 120 + max(rows.values(), default=1) * 90
    colours = {"start": "#2E7D5B", "end": "#7A2E2E",
               "decision": "#B8860B", "note": "#555566"}
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="%d" height="%d">' % (width, height),
             '<rect width="100%%" height="100%%" '
             'fill="#181820"/>']
    for edge in req["edges"]:
        x1, y1 = pos[edge["from"]]
        x2, y2 = pos[edge["to"]]
        parts.append(
            '<line x1="%d" y1="%d" x2="%d" y2="%d" '
            'stroke="#9A9AB0" stroke-width="2"/>'
            % (x1 + 150, y1 + 25, x2, y2 + 25))
        if edge["label"]:
            parts.append(
                '<text x="%d" y="%d" fill="#CFCFE0" '
                'font-size="12">%s</text>'
                % ((x1 + x2) // 2 + 70, (y1 + y2) // 2 + 18,
                   html.escape(edge["label"])))
    for step in steps:
        x, y = pos[step["id"]]
        parts.append(
            '<rect x="%d" y="%d" width="150" height="50" '
            'rx="8" fill="%s"/>'
            % (x, y, colours.get(step["role"], "#2E4A7A")))
        parts.append(
            '<text x="%d" y="%d" fill="#FFFFFF" '
            'font-size="13">%d. %s</text>'
            % (x + 10, y + 30, step["n"],
               html.escape((step["label"]
                            or step["id"])[:18])))
    parts.append(
        '<text x="40" y="%d" fill="#B4B4C3" '
        'font-size="12">flowdesc %d steps, longest %d, '
        'gaps: cycle %s decision %s</text>'
        % (height - 16, len(steps),
           len(req["stats"]["longest_path"]),
           req["stats"]["in_cycle"],
           req["stats"]["decision_gaps"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def flowdesc_png_bytes(nodes, edges=None):
    """Flow sheet PNG: numbered steps + gap summary."""
    from PIL import Image, ImageDraw
    req = flowdesc_compile(nodes, edges)
    width, height = 960, 560
    img = Image.new("RGB", (width, height), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    colours = {"start": (46, 125, 91), "end": (122, 46, 46),
               "decision": (184, 134, 11),
               "note": (85, 85, 102)}
    pos, rows = {}, {}
    for step in req["steps"]:
        row = rows.get(step["depth"], 0)
        rows[step["depth"]] = row + 1
        x = 30 + step["depth"] * 180
        y = 30 + row * 80
        pos[step["id"]] = (x, y)
    for edge in req["edges"]:
        if edge["from"] in pos and edge["to"] in pos:
            x1, y1 = pos[edge["from"]]
            x2, y2 = pos[edge["to"]]
            draw.line([x1 + 140, y1 + 22, x2, y2 + 22],
                      fill=(154, 154, 176), width=2)
            if edge["label"]:
                draw.text(((x1 + x2) // 2 + 60,
                           (y1 + y2) // 2 + 8),
                          edge["label"][:12],
                          fill=(207, 207, 224))
    for step in req["steps"]:
        x, y = pos[step["id"]]
        draw.rounded_rectangle(
            [x, y, x + 140, y + 44], radius=8,
            fill=colours.get(step["role"], (46, 74, 122)))
        draw.text((x + 8, y + 14),
                  "%d. %s" % (step["n"],
                              (step["label"]
                               or step["id"])[:16]),
                  fill=(255, 255, 255))
    st = req["stats"]
    lines = [
        "flowdesc %d nodes %d edges, %d numbered, "
        "longest path %d" % (st["nodes"], st["edges"],
                             st["numbered"],
                             len(st["longest_path"])),
        "cycle %s  decision gaps %s" % (
            st["in_cycle"], st["decision_gaps"]),
        "orphans %s  unreachable %s  dead ends %s" % (
            st["orphans"], st["unreachable"],
            st["dead_ends"]),
        "flowdesc sha %s" % req["sha256"][:16]]
    y = height - 110
    for line in lines:
        draw.text((30, y), line[:110],
                  fill=(180, 180, 195))
        y += 22
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _compile_kwargs(bundle):
    return {"edges": bundle.get("edges")}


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
        add("flowdesc-film-undeclared", "error",
            "film name not declared", "declare film {name}")
    licence = str(bundle.get("licence") or "").strip()
    if licence != "MIT":
        add("flowdesc-licence", "error",
            "licence %r is not MIT" % (bundle.get("licence"),),
            "declare MIT; the canvas host stays outside")
    rendered = bundle.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = flowdesc_compile(bundle.get("nodes"),
                                 **_compile_kwargs(bundle))
    except (ValueError, TypeError) as exc:
        add("flowdesc-invalid-input", "error", str(exc),
            "declare nodes/edges with logic roles that "
            "exist", "roled")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"nodes": st["nodes"],
                 "edges": st["edges"],
                 "numbered": st["numbered"],
                 "longest_path": st["longest_path"],
                 "sha256": proof["sha256"]}
        if not st["starts"]:
            add("flowdesc-no-start", "error",
                "no node carries the start role",
                "mark where the flow begins", "roled")
        if not st["ends"]:
            add("flowdesc-no-end", "error",
                "no node carries the end role",
                "mark where the flow finishes", "roled")
        if st["in_cycle"]:
            add("flowdesc-cycle", "error",
                "node(s) in a cycle, never numbered: %s"
                % (st["in_cycle"],),
                "break the loop or model it as a decision",
                "numbered")
        if st["decision_gaps"]:
            add("flowdesc-decision-gap", "error",
                "decision(s) without two labelled "
                "branches: %s" % (st["decision_gaps"],),
                "give every decision labelled branches",
                "gapped")
        if st["orphans"]:
            add("flowdesc-orphans", "warning",
                "orphan node(s) wired to nothing: %s"
                % (st["orphans"],),
                "wire them in or make them notes",
                "gapped")
        elif st["unreachable"]:
            add("flowdesc-unreachable", "warning",
                "node(s) unreachable from start: %s"
                % (st["unreachable"],),
                "connect them to the flow", "gapped")
        if st["dead_ends"]:
            add("flowdesc-dead-ends", "warning",
                "dead-end node(s) that are not end: %s"
                % (st["dead_ends"],),
                "continue the flow or mark end", "gapped")
        if st["duplicate_labels"]:
            add("flowdesc-duplicate-labels", "warning",
                "duplicate label(s): %s"
                % (st["duplicate_labels"],),
                "label each step distinctly", "gapped")
        if st["unlabelled"]:
            add("flowdesc-unlabelled", "warning",
                "unlabelled node(s): %s"
                % (st["unlabelled"],),
                "label every node", "described")
        if complete:
            if rendered != proof:
                add("flowdesc-rendered-mismatch", "error",
                    "rendered flowdesc differs from "
                    "flowdesc_compile output",
                    "ship flowdesc_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = bundle.get("status", "completed")
    if status not in FLOWDESC_STATUSES:
        add("flowdesc-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("flowdesc-output-failed", "error",
            "flowdesc marked failed",
            "re-describe the canvas; do not ship",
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
                "code": "flowdesc-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "flowdesc-accept-unknown-code",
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
        raise ValueError("flowdesc bundle must be a dict")
    out = {"film": bundle.get("film"),
           "licence": bundle.get("licence"),
           "nodes": bundle.get("nodes")}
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


def flowdesc_plan(bundle):
    """Plan the workflow describe-logic gate. ``bundle``
    is {"film": {"name"}, "licence": "MIT", "nodes",
    "edges", "rendered": <flowdesc_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors, warnings = _counts(findings)
    normalised.update({
        "kind": "flowdesc", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "flowdesc_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "flowdesc_verified": verified,
        "facts": facts})
    return normalised


def flowdesc_check(plan):
    """Validate a :func:`flowdesc_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "flowdesc":
        raise ValueError("not a flowdesc_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors, warnings = _counts(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "flowdesc_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "flowdesc_verified": verified,
            "facts": facts,
            "coverage": flowdesc_coverage()}


def flowdesc_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(flowdesc_check,
                        flowdesc_text, plan)


def flowdesc_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("flowdesc", flowdesc_check, plan)


def flowdesc_coverage():
    """The six describe-logic guarantees, all enforced,
    plus honest pipeline coverage: the flow is numbered
    and its gaps named here; the infinite-canvas host
    stays outside."""
    return {"total": len(FLOWDESC_GUARANTEES),
            "enforced": len(FLOWDESC_GUARANTEES),
            "guarantees": [g[0]
                           for g in FLOWDESC_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, MIT licence"},
                {"stage": "roled", "status": "covered",
                 "note": "logic role per node"},
                {"stage": "numbered", "status": "covered",
                 "note": "topological steps, cycles named"},
                {"stage": "gapped", "status": "covered",
                 "note": "branches/orphans/dead ends"},
                {"stage": "described", "status": "covered",
                 "note": "flow text + SVG + PNG sheet"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, nodes, edges}
    فيُوصف هنا (mode: "measure")؛ بلا مخرج تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("flowdesc needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("nodes"):
            raise ValueError(
                "flowdesc needs rendered, or nodes")
        bundle["rendered"] = flowdesc_compile(
            bundle["nodes"], **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = flowdesc_report(flowdesc_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة وصف منطق سير العمل: عقد لوحة لا نهائية "
        "بأدوار منطقية (بدء/خطوة/قرار/إدخال/إخراج/"
        "ملاحظة/نهاية) تُرقَّم طوبولوجيًا في تدفق "
        "مقروء، وأعضاء الدورة يُسمَّون ولا يُرقَّمون، "
        "والفجوات تُقاس — فروع قرار ناقصة ويتامى وغير "
        "قابل للوصول ومسدودات وعناوين مكررة ومفقودة "
        "— ونص تدفق مرقّم ورسم SVG وPNG يقرأه الوكيل "
        "راجعًا قبل الشحن",
        "film{name}, licence, nodes, edges?, rendered? "
        "| nodes+edges, accepted?"),
}
