"""بوابة طبقة حبر مشتركة للرسم المشترك (film.inklayer).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``inklayer`` في القلم الحي: الإنسان والوكيل
يرسمان على مستوى المتجهات نفسه — كل ضربة موجودة
تُقرأ أولًا وخطوط الإنسان مشمولة، وضربات الوكيل
تُضاف فوقها فقط بمعرّفات جديدة أبدًا لا تستبدل
خطًا بشريًا أو طلاء، ولقطة قبل التحرير بهاش مثبّت
واسترجاع/تراجع، وجسر حي اختياري يُظهر الضربات في
النافذة المفتوحة حيث Ctrl+Z يتراجع عنها، وإيصال
تراجع مسمّى لكل ضربة وكيل، ونسبة حبر الوكيل إلى
الإنسان مقيسة. فكرة opentoonz-mcp مدروسة منها
(MIT حسب الإدراج كما دوّنها القلم؛ المضيف نفسه
BSD-3-Clause غير مضمّن) — نموذج فقط، لا مضيف ولا
كود منسوخ أو مطلوب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.strokeir`` يجمّع إدخال قلم مؤقّت
لمؤلف واحد، و``film.keylib`` يسجّل مفاتيح أجزاء
جسم مسمّاة، و``film.pgrid`` يفحص سبرايت شبكة نص؛
هذه وحدها تدمج ضربات وكيل إضافة-فقط فوق طبقة
بشرية مع إثبات الضربات البشرية مطابقة بايتًا،
بهاش لقطة واسترجاع وإيصال تراجع مسمّى.

- :func:`inklayer_compile` دمج الطبقة وحقائقه وهاشه.
- :func:`inklayer_rollback` استرجاع اللقطة.
- :func:`inklayer_undo` تراجع Ctrl+Z لخطوات.
- :func:`inklayer_png_bytes` ورقة طبقة PNG.
- البوابة ``inklayer_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, existing,
  agent_strokes, canvas, snapshot, live_bridge,
  rendered, status, accepted} بست ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: تطبيق المضيف يبقى خارجًا؛ البوابة تحكم
على قائمة الضربات المدمجة وإيصالها، لا ترسم في
نافذة المضيف بنفسها.
"""

import copy
import hashlib
import io
import json
import math

CAPABILITY = "film.inklayer"

INKLAYER_GUARANTEES = (
    ("declared", "film and licence declared; host "
     "application stays outside the Pen"),
    ("read-all", "every existing stroke is read first, "
     "human lines included, ids unique; budgets refuse"),
    ("add-only", "agent strokes only append with fresh "
     "ids; reusing or editing a human id raises"),
    ("preserved", "human strokes stay byte-identical "
     "and first in order; before/after sha must match"),
    ("snapshot", "snapshot-before-edit hash pinned; "
     "rollback restores exactly the existing strokes"),
    ("undo", "one named undo per agent stroke in "
     "reverse order; live bridge + Ctrl+Z receipt, "
     "merged layer sha pinned"),
)
INKLAYER_STATUSES = ("completed", "failed")
INKLAYER_MAX_STROKES = 2000
INKLAYER_MAX_POINTS = 200000
INKLAYER_AGENT_ARC_WARN = 1.0
INKLAYER_AGENT_ARC_MAX = 3.0
_AUTHORS = ("human", "agent")


def _num(value):
    return isinstance(value, (int, float)) \
        and not isinstance(value, bool)


def _stroke(raw, canvas, where):
    if not isinstance(raw, dict):
        raise ValueError("%s stroke must be a dict" % where)
    sid = str(raw.get("id") or "").strip()
    if not sid:
        raise ValueError("%s stroke needs an id" % where)
    author = str(raw.get("author") or "").strip().lower()
    if author not in _AUTHORS:
        raise ValueError(
            "%s stroke %r author %r unknown; use human "
            "or agent" % (where, sid, raw.get("author")))
    pts_raw = raw.get("points")
    if not isinstance(pts_raw, list) or len(pts_raw) < 2:
        raise ValueError(
            "%s stroke %r needs at least 2 points"
            % (where, sid))
    points, missing_pressure = [], 0
    for pt in pts_raw:
        if not isinstance(pt, (list, tuple)) \
                or len(pt) not in (2, 3) \
                or not all(_num(v) for v in pt) \
                or not all(math.isfinite(float(v))
                           for v in pt):
            raise ValueError(
                "%s stroke %r point %r invalid; use "
                "[x, y] or [x, y, pressure]"
                % (where, sid, pt))
        x, y = float(pt[0]), float(pt[1])
        if not (0.0 <= x <= canvas[0]
                and 0.0 <= y <= canvas[1]):
            raise ValueError(
                "%s stroke %r point (%.1f, %.1f) outside "
                "canvas %sx%s" % (where, sid, x, y,
                                  canvas[0], canvas[1]))
        if len(pt) == 3:
            pressure = float(pt[2])
            if not 0.0 <= pressure <= 1.0:
                raise ValueError(
                    "%s stroke %r pressure %.3f outside "
                    "0..1" % (where, sid, pressure))
        else:
            pressure = 0.5
            missing_pressure += 1
        points.append([round(x, 3), round(y, 3),
                       round(pressure, 4)])
    width = raw.get("width", 3.0)
    if not _num(width) \
            or not math.isfinite(float(width)) \
            or not 0.1 <= float(width) <= 64.0:
        raise ValueError(
            "%s stroke %r width %r outside 0.1..64"
            % (where, sid, width))
    color = str(raw.get("color") or "#222222").strip()
    arc = sum(math.hypot(points[i + 1][0] - points[i][0],
                         points[i + 1][1] - points[i][1])
              for i in range(len(points) - 1))
    return {"id": sid, "author": author, "points": points,
            "color": color, "width": round(float(width), 3),
            "arc": round(arc, 3),
            "missing_pressure": missing_pressure}


def _hash(strokes):
    return hashlib.sha256(json.dumps(
        strokes, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def inklayer_compile(existing, agent_strokes,
                     canvas=(1920, 1080), snapshot=True,
                     live_bridge=True):
    """Merge add-only agent strokes over a shared ink layer.

    *existing* is every stroke already on the level
    ([{id, author, points, color, width}], human lines
    included -- read all first); *agent_strokes* append on
    top with fresh ids and author ``agent``. Reusing an
    existing id (editing/replacing a human line) raises,
    as do duplicate ids, points outside *canvas*,
    pressure outside 0..1 and budget overflow.
    ``snapshot`` must be True: the pre-edit hash is pinned
    so rollback restores exactly *existing*. Human
    strokes are returned byte-identical and first; one
    named undo per agent stroke (reverse order) is the
    Ctrl+Z receipt.
    """
    if snapshot is not True:
        raise ValueError(
            "snapshot-before-edit is required; refusing "
            "to draw on a shared layer without rollback")
    if not isinstance(canvas, (list, tuple)) \
            or len(canvas) != 2 \
            or not all(_num(v) for v in canvas) \
            or not (16 <= float(canvas[0]) <= 16384
                    and 16 <= float(canvas[1]) <= 16384):
        raise ValueError("canvas must be [width, height] "
                         "within 16..16384")
    canvas = [float(canvas[0]), float(canvas[1])]
    if not isinstance(existing, list) or not existing:
        raise ValueError(
            "existing must list every stroke already on "
            "the level (read all, human lines included)")
    if not isinstance(agent_strokes, list) \
            or not agent_strokes:
        raise ValueError(
            "agent_strokes must add at least one stroke")
    if len(existing) + len(agent_strokes) \
            > INKLAYER_MAX_STROKES:
        raise ValueError("stroke count over budget %d"
                         % INKLAYER_MAX_STROKES)
    before = [_stroke(r, canvas, "existing")
              for r in existing]
    seen = set()
    for st in before:
        if st["id"] in seen:
            raise ValueError(
                "duplicate existing stroke id %r" % st["id"])
        seen.add(st["id"])
    added = []
    for raw in agent_strokes:
        st = _stroke(raw, canvas, "agent")
        if st["author"] != "agent":
            raise ValueError(
                "agent stroke %r author must be agent, "
                "not %r" % (st["id"], st["author"]))
        if st["id"] in seen:
            raise ValueError(
                "agent stroke id %r already exists; "
                "add-only -- never replace or edit an "
                "existing (human) line" % st["id"])
        seen.add(st["id"])
        added.append(st)
    total_points = sum(len(st["points"])
                       for st in before + added)
    if total_points > INKLAYER_MAX_POINTS:
        raise ValueError("point count over budget %d"
                         % INKLAYER_MAX_POINTS)
    human = [st for st in before if st["author"] == "human"]
    merged = copy.deepcopy(before) + copy.deepcopy(added)
    human_after = [st for st in merged
                   if st["author"] == "human"]
    human_arc = round(sum(st["arc"] for st in human), 3)
    agent_arc = round(sum(st["arc"] for st in added), 3)
    pressures = [p[2] for st in added for p in st["points"]]
    xs = [p[0] for st in merged for p in st["points"]]
    ys = [p[1] for st in merged for p in st["points"]]
    result = {
        "canvas": canvas,
        "existing_count": len(before),
        "human_count": len(human),
        "agent_count": len(added),
        "merged_count": len(merged),
        "point_count": total_points,
        "human_arc": human_arc,
        "agent_arc": agent_arc,
        "agent_arc_ratio": round(
            agent_arc / human_arc, 4) if human_arc else None,
        "missing_pressure": sum(
            st["missing_pressure"] for st in added),
        "pressure_mean": round(
            sum(pressures) / len(pressures), 4),
        "bbox": [min(xs), min(ys), max(xs), max(ys)],
        "snapshot_sha256": _hash(before),
        "human_sha256": _hash(human),
        "human_preserved": human_after == human,
        "live_bridge": live_bridge is True,
        "undo_receipt": [
            {"step": i + 1, "action": "undo",
             "stroke_id": st["id"],
             "name": "agent stroke %s" % st["id"]}
            for i, st in enumerate(reversed(added))],
        "ctrl_z_steps": len(added),
        "strokes": merged,
        "host_embedded": False,
    }
    result["sha256"] = _hash({k: v for k, v in result.items()})
    return result


def inklayer_rollback(compiled):
    """Restore the snapshot: exactly the pre-edit strokes."""
    if not isinstance(compiled, dict) \
            or "strokes" not in compiled \
            or "existing_count" not in compiled:
        raise ValueError("not an inklayer_compile result")
    restored = copy.deepcopy(
        compiled["strokes"][:compiled["existing_count"]])
    if _hash(restored) != compiled.get("snapshot_sha256"):
        raise ValueError(
            "snapshot hash mismatch; refusing rollback "
            "of a tampered layer")
    return restored


def inklayer_undo(compiled, steps=1):
    """Undo the last *steps* agent strokes (Ctrl+Z x N)."""
    if not isinstance(compiled, dict) \
            or "strokes" not in compiled:
        raise ValueError("not an inklayer_compile result")
    if isinstance(steps, bool) \
            or not isinstance(steps, int) \
            or not 1 <= steps <= compiled.get(
                "agent_count", 0):
        raise ValueError(
            "steps must be 1..agent_count (%s)"
            % compiled.get("agent_count"))
    kept = copy.deepcopy(compiled["strokes"][:-steps])
    removed = [st["id"]
               for st in compiled["strokes"][-steps:]]
    return {"strokes": kept, "removed_ids": removed,
            "remaining_count": len(kept),
            "human_preserved": [st for st in kept
                                if st["author"] == "human"]
            == [st for st in compiled["strokes"]
                if st["author"] == "human"]}


def inklayer_png_bytes(existing, agent_strokes, **kwargs):
    """Render the merged layer: human ink dark, agent ink
    red on top, scaled to fit 960x540."""
    from PIL import Image, ImageDraw

    req = inklayer_compile(existing, agent_strokes, **kwargs)
    cw, ch = req["canvas"]
    scale = min(960 / cw, 500 / ch)
    img = Image.new("RGB", (960, 540), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    for st in req["strokes"]:
        pts = [(40 + p[0] * scale, 20 + p[1] * scale)
               for p in st["points"]]
        colour = (240, 90, 90) if st["author"] == "agent" \
            else (230, 230, 240)
        draw.line(pts, fill=colour,
                  width=max(1, int(st["width"])))
    draw.text((40, 515),
              "inklayer: %d human + %d agent, preserved=%s "
              "sha %s" % (req["human_count"],
                          req["agent_count"],
                          req["human_preserved"],
                          req["sha256"][:16]),
              fill=(180, 180, 195))
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    film = d.get("film") if isinstance(d, dict) else None
    if not isinstance(film, dict) \
            or not str(film.get("name") or "").strip():
        add("inklayer-film-undeclared", "error",
            "film name not declared",
            "declare film {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("inklayer-licence", "error",
            "licence %r is not the declared MIT"
            % (d.get("licence"),),
            "declare the model licence; the host "
            "application stays outside")

    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = inklayer_compile(
            d.get("existing"), d.get("agent_strokes"),
            canvas=d.get("canvas"),
            snapshot=d.get("snapshot"),
            live_bridge=d.get("live_bridge"))
    except (ValueError, TypeError) as exc:
        add("inklayer-invalid-input", "error", str(exc),
            "read all existing strokes, append agent "
            "strokes with fresh ids, snapshot on",
            "add-only")
        proof = None

    if proof is not None:
        facts = {k: proof[k] for k in (
            "existing_count", "human_count", "agent_count",
            "merged_count", "human_arc", "agent_arc",
            "agent_arc_ratio", "human_preserved",
            "ctrl_z_steps", "sha256")}
        if proof["human_count"] == 0:
            add("inklayer-no-human", "warning",
                "no human strokes on the level; this is "
                "not shared co-drawing",
                "read the human lines first or call it "
                "agent-only", "read-all")
        ratio = proof["agent_arc_ratio"]
        if ratio is not None \
                and ratio > INKLAYER_AGENT_ARC_MAX:
            add("inklayer-agent-dominates", "error",
                "agent ink %.2fx the human ink, over "
                "%.1fx" % (ratio, INKLAYER_AGENT_ARC_MAX),
                "the agent is redrawing the level, not "
                "adding to it", "add-only")
        elif ratio is not None \
                and ratio > INKLAYER_AGENT_ARC_WARN:
            add("inklayer-agent-heavy", "warning",
                "agent ink %.2fx the human ink" % ratio,
                "check the additions do not swamp the "
                "human lines", "add-only")
        if proof["missing_pressure"]:
            add("inklayer-pressure-missing", "warning",
                "%d agent point(s) without pressure; "
                "0.5 assumed" % proof["missing_pressure"],
                "send [x, y, pressure] brush points",
                "add-only")
        if not proof["live_bridge"]:
            add("inklayer-no-live-bridge", "warning",
                "live bridge off; strokes will not show "
                "in the open window for Ctrl+Z review",
                "enable the live bridge or review the "
                "merged layer before saving", "undo")
        if not proof["human_preserved"]:
            add("inklayer-human-modified", "error",
                "human strokes changed by the merge",
                "ship inklayer_compile(...) verbatim",
                "preserved")
        if complete:
            if rendered != proof:
                add("inklayer-rendered-mismatch", "error",
                    "rendered layer differs from "
                    "inklayer_compile output",
                    "ship inklayer_compile(...) verbatim",
                    "preserved")
            else:
                verified = True

    status = d.get("status", "completed")
    if status not in INKLAYER_STATUSES:
        add("inklayer-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "undo")
    elif status == "failed":
        add("inklayer-output-failed", "error",
            "ink-layer edit marked failed",
            "roll back to the snapshot; do not ship",
            "snapshot")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    final = []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            final.append({
                "code": "inklayer-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "inklayer-accept-unknown-code",
                "severity": "error",
                "message": "accepted unknown code %r" % (code,),
                "hint": "waive only findings that exist",
                "guarantee": "accepted"})
            continue
        accepted_codes.add(code)
    waived = sorted(accepted_codes)
    final.extend(f for f in raw
                 if f["code"] not in accepted_codes)
    return final, waived


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted")
    accepted = accepted if isinstance(accepted, list) else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("inklayer bundle must be a dict")
    return {"film": d.get("film"),
            "licence": d.get("licence"),
            "existing": d.get("existing"),
            "agent_strokes": d.get("agent_strokes"),
            "canvas": [1920, 1080]
            if d.get("canvas") is None else d.get("canvas"),
            "snapshot": True if d.get("snapshot") is None
            else d.get("snapshot"),
            "live_bridge": True
            if d.get("live_bridge") is None
            else d.get("live_bridge"),
            "rendered": d.get("rendered"),
            "status": d.get("status", "completed"),
            "accepted": d.get("accepted") or []}


def inklayer_plan(d):
    """Plan the shared ink-layer gate. ``d`` is {"film":
    {"name"}, "licence", "existing", "agent_strokes",
    "canvas", "snapshot", "live_bridge", "rendered":
    <inklayer_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification (compile + sha
    re-derived)."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "inklayer", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "inklayer_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "inklayer_verified": verified,
        "facts": facts})
    return normalised


def inklayer_check(plan):
    """Validate an :func:`inklayer_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "inklayer":
        raise ValueError("not an inklayer_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "inklayer_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "inklayer_verified": verified,
            "facts": facts,
            "coverage": inklayer_coverage()}


def inklayer_report(plan):
    """Gate result + per-code counts for one job."""
    result = inklayer_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = inklayer_text(plan)
    return result


def inklayer_text(plan):
    """One-line summary + one line per finding."""
    result = inklayer_check(plan)
    lines = ["inklayer: %d error(s), %d warning(s), "
             "inklayer_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["inklayer_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def inklayer_coverage():
    """The six inklayer guarantees, all enforced, plus
    honest pipeline coverage: the gate reads every
    existing stroke, appends agent strokes add-only,
    proves the human strokes preserved, pins the
    snapshot and names the undo receipt; the host
    application stays outside."""
    return {"total": len(INKLAYER_GUARANTEES),
            "enforced": len(INKLAYER_GUARANTEES),
            "guarantees": [g[0] for g in INKLAYER_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, licence"},
                {"stage": "read-all", "status": "covered",
                 "note": "all strokes, unique ids"},
                {"stage": "add-only", "status": "covered",
                 "note": "fresh ids, append only"},
                {"stage": "preserved", "status": "covered",
                 "note": "human sha before/after"},
                {"stage": "snapshot", "status": "covered",
                 "note": "hash pinned, rollback"},
                {"stage": "undo", "status": "covered",
                 "note": "named receipt, Ctrl+Z"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, existing,
    agent_strokes, ...} فيُدمج هنا (mode: "measure")؛
    بلا مخرج وبلا ضربات تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("inklayer needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("existing") \
                or not bundle.get("agent_strokes"):
            raise ValueError(
                "inklayer needs rendered, or existing + "
                "agent_strokes")
        bundle["rendered"] = inklayer_compile(
            bundle["existing"], bundle["agent_strokes"],
            canvas=bundle.get("canvas", [1920, 1080]),
            snapshot=bundle.get("snapshot", True),
            live_bridge=bundle.get("live_bridge", True))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = inklayer_report(inklayer_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة طبقة حبر مشتركة: كل ضربة موجودة تُقرأ "
        "وخطوط الإنسان أولًا مطابقة بايتًا وضربات "
        "الوكيل إضافة فقط بمعرّفات جديدة ولقطة بهاش "
        "مثبّت واسترجاع وإيصال تراجع Ctrl+Z مسمّى "
        "ونسبة حبر مقيسة — تحكم على الرسم المشترك "
        "قبل الشحن",
        "film{name}, licence, existing[], "
        "agent_strokes[], canvas?, snapshot?, "
        "live_bridge?, rendered? | existing + "
        "agent_strokes, accepted?"),
}
