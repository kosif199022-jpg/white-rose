"""بوابة اللوحة المشتركة الحية (film.liveboard).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``liveboard`` في القلم الحي: لوحة مشتركة حية
يحرّرها مشاركون بعمليات (إضافة/تحديث/نقل/حذف) تصل
بأي ترتيب؛ هنا يُعاد تشغيل سجل العمليات بترتيب
لامبورت/فاعل/تسلسل فيتقارب الجميع إلى اللوحة نفسها
مهما اختلف ترتيب الوصول، والعملية المكررة تُطبق
مرة واحدة وتُسمّى، والكتابة على أساس قديم أو على
عنصر محذوف تُقاس تعارضًا لا تُدمج صامتة، ونشاط كل
مشارك ومؤشره يُقاسان.
فكرة مضيف لوحة مدروسة منها (رخصة المصدر MIT كما
دوّنها القلم؛ المضيف نفسه غير مضمّن) — عقد فقط،
لا مضيف ولا كود منسوخ أو مطلوب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.flowdesc`` تقرأ سير عمل كمنطق مرقّم، ودهان
الوايت بورد يرتب عناصر رسم، و``film.readback``
تقارن نسخ مخطط؛ لا شيء قبلها أعاد تشغيل سجل
عمليات لوحة مشتركة حتى التقارب وسمّى تعارضاته.

- :func:`liveboard_compile` إعادة تشغيل العمليات.
- :func:`liveboard_svg_text` اللوحة المتقاربة SVG.
- :func:`liveboard_png_bytes` ورقة اللوحة PNG.
- البوابة ``liveboard_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, title,
  participants, ops, width, height, rendered,
  status, accepted} بست ضمانات. الإعفاءات بكود
  دقيق + سبب.

حد صريح: مضيف اللوحة يبقى خارجًا؛ البوابة تحكم
على سجل العمليات المعلن هنا وتعيد تشغيله محليًا.
"""

import hashlib
import io
import json
import math

from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text

CAPABILITY = "film.liveboard"

LIVEBOARD_GUARANTEES = (
    ("declared", "film declared; licence MIT "
     "(board host stays outside, no code copied)"),
    ("converged", "ops replayed in lamport/actor/seq "
     "order; arrival order never changes the final "
     "board"),
    ("idempotent", "a repeated op id is applied once "
     "and named, never double-applied"),
    ("conflicts", "stale-base writes and writes to "
     "deleted elements measured, never silently "
     "merged"),
    ("presence", "every participant's activity and "
     "cursor measured; idle or cursorless named"),
    ("rendered", "final board compiled "
     "deterministically and hashed; tampered output "
     "blocks"),
)
LIVEBOARD_STATUSES = ("completed", "failed")
LIVEBOARD_OPS = ("add", "update", "move", "delete")
LIVEBOARD_KINDS = ("rect", "text", "note", "stroke",
                   "image")
LIVEBOARD_MAX_OPS = 512
LIVEBOARD_MAX_PARTICIPANTS = 32


def _num(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(
            "%s must be a finite number" % what)
    return number


def _element(raw, what):
    if not isinstance(raw, dict):
        raise ValueError(
            "%s element must be a dict" % what)
    eid = str(raw.get("id") or "").strip()
    kind = str(raw.get("kind") or "").strip().lower()
    if not eid:
        raise ValueError("%s element id required" % what)
    if kind not in LIVEBOARD_KINDS:
        raise ValueError("%s element kind %r unknown"
                         % (what, kind))
    el = {"id": eid, "kind": kind,
          "x": _num(raw.get("x", 0), what + " x"),
          "y": _num(raw.get("y", 0), what + " y"),
          "w": _num(raw.get("w", 0), what + " w"),
          "h": _num(raw.get("h", 0), what + " h"),
          "text": str(raw.get("text") or "").strip(),
          "color": str(raw.get("color") or "").strip()}
    if el["w"] < 0 or el["h"] < 0:
        raise ValueError(
            "%s element size negative" % what)
    return el


def liveboard_compile(title, participants, ops,
                      width=1280, height=720):
    """Replay a live shared-board op log to
    convergence. ``participants`` is [{id, name,
    cursor:{x,y}}]; ``ops`` is [{id, actor, seq,
    lamport, op, element, base_version}] with op in
    add/update/move/delete. Ops are applied in
    (lamport, actor, seq) order whatever their
    arrival order, a repeated op id is applied once,
    element versions increment per applied write, and
    stale-base or post-delete writes are measured as
    conflicts. Structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("liveboard title required")
    width = _num(width, "width")
    height = _num(height, "height")
    if width <= 0 or height <= 0:
        raise ValueError("board size must be positive")
    if not isinstance(participants, (list, tuple)) \
            or not 1 <= len(participants) \
            <= LIVEBOARD_MAX_PARTICIPANTS:
        raise ValueError("participants 1..%d"
                         % LIVEBOARD_MAX_PARTICIPANTS)
    people, order = {}, []
    for raw in participants:
        if not isinstance(raw, dict):
            raise ValueError(
                "participant must be a dict")
        pid = str(raw.get("id") or "").strip()
        if not pid or pid in people:
            raise ValueError(
                "participant id missing/duplicate: %r"
                % (pid,))
        cursor = raw.get("cursor")
        point = None
        if isinstance(cursor, dict):
            point = {"x": _num(cursor.get("x"),
                               "cursor x"),
                     "y": _num(cursor.get("y"),
                               "cursor y")}
        people[pid] = {
            "id": pid,
            "name": str(raw.get("name") or pid).strip(),
            "cursor": point, "ops": 0}
        order.append(pid)
    if not isinstance(ops, (list, tuple)) \
            or not 1 <= len(ops) <= LIVEBOARD_MAX_OPS:
        raise ValueError("ops 1..%d" % LIVEBOARD_MAX_OPS)
    parsed = []
    for pos, raw in enumerate(ops):
        if not isinstance(raw, dict):
            raise ValueError("op %d must be a dict" % pos)
        oid = str(raw.get("id") or "").strip()
        actor = str(raw.get("actor") or "").strip()
        kind = str(raw.get("op") or "").strip().lower()
        if not oid:
            raise ValueError("op %d id required" % pos)
        if actor not in people:
            raise ValueError("op %s actor %r unknown"
                             % (oid, actor))
        if kind not in LIVEBOARD_OPS:
            raise ValueError("op %s kind %r unknown"
                             % (oid, kind))
        seq, lamport = raw.get("seq"), raw.get("lamport")
        for name, value in (("seq", seq),
                            ("lamport", lamport)):
            if isinstance(value, bool) \
                    or not isinstance(value, int) \
                    or value < 0:
                raise ValueError(
                    "op %s %s must be int >= 0"
                    % (oid, name))
        base = raw.get("base_version")
        if base is not None and (
                isinstance(base, bool)
                or not isinstance(base, int) or base < 0):
            raise ValueError(
                "op %s base_version must be int >= 0"
                % oid)
        element = _element(raw.get("element"),
                           "op %s" % oid)
        parsed.append({"id": oid, "actor": actor,
                       "seq": seq, "lamport": lamport,
                       "op": kind, "element": element,
                       "base_version": base,
                       "arrival": pos})
    parsed.sort(key=lambda o: (o["lamport"], o["actor"],
                               o["seq"], o["id"]))
    elements, versions, tombstones = {}, {}, set()
    applied, duplicates, conflicts = [], [], []
    resurrect = []
    counts = {op: 0 for op in LIVEBOARD_OPS}
    seen_ops = set()
    for op in parsed:
        if op["id"] in seen_ops:
            duplicates.append(op["id"])
            continue
        seen_ops.add(op["id"])
        el = op["element"]
        eid = el["id"]
        current = versions.get(eid, 0)
        if op["base_version"] is not None \
                and op["base_version"] < current:
            conflicts.append(op["id"])
        if op["op"] == "add":
            if eid in elements:
                conflicts.append(op["id"])
                continue
            elements[eid] = dict(el)
            tombstones.discard(eid)
        elif op["op"] in ("update", "move"):
            if eid not in elements:
                resurrect.append(op["id"])
                continue
            merged = dict(elements[eid])
            if op["op"] == "move":
                merged["x"], merged["y"] = \
                    el["x"], el["y"]
            else:
                merged.update(el)
            elements[eid] = merged
        else:
            if eid not in elements:
                resurrect.append(op["id"])
                continue
            del elements[eid]
            tombstones.add(eid)
        versions[eid] = current + 1
        counts[op["op"]] += 1
        people[op["actor"]]["ops"] += 1
        applied.append({
            "id": op["id"], "actor": op["actor"],
            "op": op["op"], "element": eid,
            "lamport": op["lamport"], "seq": op["seq"],
            "version": versions[eid]})
    final = [dict(elements[eid], version=versions[eid])
             for eid in sorted(elements)]
    out_of_bounds = [
        el["id"] for el in final
        if el["x"] < 0 or el["y"] < 0
        or el["x"] + el["w"] > width
        or el["y"] + el["h"] > height]
    unlabelled = [el["id"] for el in final
                  if el["kind"] in ("text", "note")
                  and not el["text"]]
    roster = [people[pid] for pid in order]
    out = {
        "title": title, "width": width,
        "height": height,
        "participants": roster, "applied": applied,
        "elements": final,
        "tombstones": sorted(tombstones),
        "stats": {
            "participants": len(roster),
            "ops_declared": len(ops),
            "ops_applied": len(applied),
            "counts": counts,
            "elements": len(final),
            "duplicate_ops": duplicates,
            "conflicts": sorted(set(conflicts)),
            "post_delete_writes": resurrect,
            "out_of_bounds": out_of_bounds,
            "unlabelled": unlabelled,
            "idle_participants": [
                p["id"] for p in roster
                if p["ops"] == 0],
            "cursorless": [
                p["id"] for p in roster
                if p["cursor"] is None],
            "max_lamport": max(o["lamport"]
                               for o in parsed)}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def liveboard_svg_text(title, participants, ops,
                       width=1280, height=720):
    """Final converged board as SVG, from the replay."""
    req = liveboard_compile(title, participants, ops,
                            width, height)
    scale = 900.0 / max(req["width"], 1.0)
    board_h = req["height"] * scale
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="900" height="%d">'
             % (board_h + 44),
             '<rect width="100%%" height="100%%" '
             'fill="#181820"/>']
    fills = {"rect": "#5f8fd1", "text": "#e8b34b",
             "note": "#7fc97f", "stroke": "#d17fbf",
             "image": "#8f7fd1"}
    for el in req["elements"]:
        parts.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" '
            'height="%.1f" fill="%s" '
            'fill-opacity="0.75"/>'
            % (el["x"] * scale, el["y"] * scale,
               max(4.0, el["w"] * scale),
               max(4.0, el["h"] * scale),
               fills.get(el["kind"], "#5f8fd1")))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="#f0f0f5" '
            'font-size="13">%s</text>'
            % (el["x"] * scale + 6,
               el["y"] * scale + 18,
               (el["text"] or el["id"])[:28]))
    for person in req["participants"]:
        if person["cursor"]:
            cx = person["cursor"]["x"] * scale
            cy = person["cursor"]["y"] * scale
            parts.append(
                '<circle cx="%.1f" cy="%.1f" r="6" '
                'fill="#e85f5f"/>' % (cx, cy))
            parts.append(
                '<text x="%.1f" y="%.1f" '
                'fill="#f0f0f5" font-size="12">'
                '%s</text>'
                % (cx + 9, cy + 4, person["name"][:16]))
    st = req["stats"]
    parts.append(
        '<text x="10" y="%d" fill="#b4b4c3" '
        'font-size="13">liveboard %s: %d elements, '
        '%d ops applied, conflicts %d</text>'
        % (board_h + 30, req["title"], st["elements"],
           st["ops_applied"], len(st["conflicts"])))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def liveboard_png_bytes(title, participants, ops,
                        width=1280, height=720):
    """Final converged board sheet as PNG bytes."""
    from PIL import Image, ImageDraw
    req = liveboard_compile(title, participants, ops,
                            width, height)
    scale = 880.0 / max(req["width"], 1.0)
    board_h = int(req["height"] * scale)
    img = Image.new("RGB", (900, board_h + 120),
                    (24, 24, 32))
    draw = ImageDraw.Draw(img)
    fills = {"rect": (95, 143, 209),
             "text": (232, 179, 75),
             "note": (127, 201, 127),
             "stroke": (209, 127, 191),
             "image": (143, 127, 209)}
    for el in req["elements"]:
        x0, y0 = 10 + el["x"] * scale, \
            10 + el["y"] * scale
        draw.rectangle(
            [x0, y0, x0 + max(6.0, el["w"] * scale),
             y0 + max(6.0, el["h"] * scale)],
            fill=fills.get(el["kind"], (95, 143, 209)))
        draw.text((x0 + 6, y0 + 6),
                  (el["text"] or el["id"])[:28],
                  fill=(240, 240, 245))
    for person in req["participants"]:
        if person["cursor"]:
            cx = 10 + person["cursor"]["x"] * scale
            cy = 10 + person["cursor"]["y"] * scale
            draw.ellipse([cx - 6, cy - 6,
                          cx + 6, cy + 6],
                         fill=(232, 95, 95))
            draw.text((cx + 9, cy - 4),
                      person["name"][:16],
                      fill=(240, 240, 245))
    st = req["stats"]
    lines = [
        "liveboard %s: %d elements, %d/%d ops applied"
        % (req["title"], st["elements"],
           st["ops_applied"], st["ops_declared"]),
        "conflicts %s  duplicates %s  post-delete %s"
        % (st["conflicts"], st["duplicate_ops"],
           st["post_delete_writes"]),
        "idle %s  cursorless %s  out-of-bounds %s"
        % (st["idle_participants"], st["cursorless"],
           st["out_of_bounds"]),
        "liveboard sha %s" % req["sha256"][:16]]
    y = board_h + 24
    for line in lines:
        draw.text((30, y), line[:110],
                  fill=(180, 180, 195))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _compile_kwargs(d):
    return {"width": d.get("width", 1280),
            "height": d.get("height", 720)}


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
        add("liveboard-film-undeclared", "error",
            "film name not declared",
            "declare film {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "mit":
        add("liveboard-licence", "error",
            "licence %r is not MIT"
            % (d.get("licence"),),
            "declare MIT; the board host stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = liveboard_compile(
            d.get("title"), d.get("participants"),
            d.get("ops"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("liveboard-invalid-input", "error", str(exc),
            "declare ops the board can actually take",
            "converged")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"elements": st["elements"],
                 "ops_applied": st["ops_applied"],
                 "sha256": proof["sha256"]}
        if st["elements"] == 0:
            add("liveboard-empty-board", "error",
                "board converges to no elements",
                "keep at least one element on the board",
                "converged")
        if st["post_delete_writes"]:
            add("liveboard-post-delete", "error",
                "write(s) to deleted/missing elements: %s"
                % (st["post_delete_writes"],),
                "re-add the element before writing it",
                "conflicts")
        if st["out_of_bounds"]:
            add("liveboard-out-of-bounds", "error",
                "element(s) outside the board: %s"
                % (st["out_of_bounds"],),
                "keep every element inside the board",
                "converged")
        if st["conflicts"]:
            add("liveboard-conflict", "warning",
                "stale-base or duplicate-add op(s): %s"
                % (st["conflicts"],),
                "rebase writes on the current version",
                "conflicts")
        if st["duplicate_ops"]:
            add("liveboard-duplicate-op", "warning",
                "op id(s) delivered twice: %s"
                % (st["duplicate_ops"],),
                "dedupe at the sender; applied once here",
                "idempotent")
        if st["idle_participants"]:
            add("liveboard-idle", "warning",
                "participant(s) made no ops: %s"
                % (st["idle_participants"],),
                "drop idle seats or give them a task",
                "presence")
        if st["cursorless"]:
            add("liveboard-no-cursor", "warning",
                "participant(s) without a cursor: %s"
                % (st["cursorless"],),
                "publish a cursor so others can follow",
                "presence")
        if st["unlabelled"]:
            add("liveboard-unlabelled", "warning",
                "text/note element(s) with no text: %s"
                % (st["unlabelled"],),
                "label every text and note", "rendered")
        if complete:
            if rendered != proof:
                add("liveboard-rendered-mismatch",
                    "error",
                    "rendered liveboard differs from "
                    "liveboard_compile output",
                    "ship liveboard_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in LIVEBOARD_STATUSES:
        add("liveboard-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("liveboard-output-failed", "error",
            "liveboard marked failed",
            "replay the ops; do not ship", "declared")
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
                "code": "liveboard-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without "
                           "a reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "liveboard-accept-unknown-code",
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


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted")
    accepted = accepted if isinstance(accepted, list) \
        else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError(
            "liveboard bundle must be a dict")
    out = {"film": d.get("film"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "participants": d.get("participants"),
           "ops": d.get("ops")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def liveboard_plan(d):
    """Plan the live shared-board gate. ``d`` is
    {"film": {"name"}, "licence": "MIT", "title",
    "participants", "ops", "width", "height",
    "rendered": <liveboard_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "liveboard", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "liveboard_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "liveboard_verified": verified,
        "facts": facts})
    return normalised


def liveboard_check(plan):
    """Validate a :func:`liveboard_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "liveboard":
        raise ValueError("not a liveboard_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "liveboard_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "liveboard_verified": verified,
            "facts": facts,
            "coverage": liveboard_coverage()}


def liveboard_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(liveboard_check,
                        liveboard_text, plan)


def liveboard_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("liveboard", liveboard_check, plan)


def liveboard_coverage():
    """The six live-board guarantees, all enforced,
    plus honest pipeline coverage: the op log is
    replayed and the converged board rendered here;
    the board host that inspired the shape stays
    outside."""
    return {"total": len(LIVEBOARD_GUARANTEES),
            "enforced": len(LIVEBOARD_GUARANTEES),
            "guarantees": [g[0]
                           for g in LIVEBOARD_GUARANTEES],
            "pipeline": [
                {"stage": "declared",
                 "status": "covered",
                 "note": "film, MIT licence"},
                {"stage": "converged",
                 "status": "covered",
                 "note": "lamport-ordered replay"},
                {"stage": "idempotent",
                 "status": "covered",
                 "note": "duplicate op ids applied once"},
                {"stage": "conflicts",
                 "status": "covered",
                 "note": "stale/post-delete measured"},
                {"stage": "presence",
                 "status": "covered",
                 "note": "activity + cursors measured"},
                {"stage": "rendered",
                 "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, title,
    participants, ops} فيُعاد تشغيلها هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "liveboard needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or not bundle.get("participants") \
                or not bundle.get("ops"):
            raise ValueError(
                "liveboard needs rendered, or "
                "title+participants+ops")
        bundle["rendered"] = liveboard_compile(
            bundle["title"], bundle["participants"],
            bundle["ops"], **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = liveboard_report(liveboard_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة اللوحة المشتركة الحية: سجل عمليات "
        "(إضافة/تحديث/نقل/حذف) يُعاد بترتيب "
        "لامبورت/فاعل/تسلسل فيتقارب الجميع إلى "
        "اللوحة نفسها مهما اختلف ترتيب الوصول، "
        "والمكرر يُطبق مرة ويُسمّى، والكتابة على "
        "أساس قديم أو عنصر محذوف تُقاس تعارضًا، "
        "ونشاط المشاركين ومؤشراتهم تُقاس، ورسم SVG "
        "وPNG للوحة المتقاربة قبل الشحن",
        "film{name}, licence, title, participants, "
        "ops, width?, height?, rendered? | "
        "title+participants+ops, accepted?"),
}
