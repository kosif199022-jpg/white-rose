"""بوابة التثبيت على شبكة الإحداثيات (film.coordgrid).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``coordgrid`` في القلم الحي: لقطة شاشة مغطاة
بشبكة إحداثيات مسمّاة، والوكيل يدّعي نقطة لكل هدف
رآه فيها؛ هنا تُقاس كل نقطة مدّعاة — داخل صندوق
هدفها أم خارجه، وهامشها عن أقرب حافة، وبعدها عن
المركز، وغموضها بين أهداف متراكبة، وصدق خليتها
المدّعاة — فلا تُقبل نقطة بالتخمين.
فكرة مضيف متصفح مدروسة منها (رخصة المصدر غير متحقق
منها كما دوّنها القلم؛ المضيف نفسه غير مضمّن) —
عقد فقط، لا مضيف ولا كود منسوخ أو مطلوب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.gridinspect`` تقيس عناصر متجهية على شبكة
فحص، و``film.pgrid`` تدقق شبكة نصية، و
``film.snaplook`` تقصّ صورة نقطية؛ لا شيء قبلها حكم
على نقطة تثبيت مدّعاة لهدف في لقطة شبكة إحداثيات.

- :func:`coordgrid_compile` قياس النقاط على الشبكة.
- :func:`coordgrid_svg_text` تراكب الشبكة والأهداف.
- :func:`coordgrid_png_bytes` ورقة التراكب PNG.
- البوابة ``coordgrid_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, viewport, targets,
  picks, cols, rows, rendered, status, accepted}
  بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف المتصفح الذي يلتقط الشاشة يبقى
خارجًا؛ البوابة تحكم على الأهداف والنقاط المعلنة.
"""

import hashlib
import html
import io
import json
import math

from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text

CAPABILITY = "film.coordgrid"

COORDGRID_GUARANTEES = (
    ("declared", "film declared; licence contract-only "
     "(source licence unverified, host stays outside)"),
    ("gridded", "viewport divided into a labelled "
     "coordinate grid (A..Z columns, numbered rows)"),
    ("grounded", "every pick measured inside its target "
     "bbox, with margin and centre distance"),
    ("unambiguous", "picks inside overlapping targets, "
     "claimed-cell mismatches and duplicate picks named"),
    ("covered", "every target picked exactly once; "
     "tiny targets and low-confidence picks warned"),
    ("rendered", "overlay compiled deterministically "
     "and hashed; tampered output blocks"),
)
COORDGRID_STATUSES = ("completed", "failed")
COORDGRID_MAX_TARGETS = 512
COORDGRID_MAX_PICKS = 1024
COORDGRID_MAX_COLS = 26
COORDGRID_MAX_ROWS = 99
COORDGRID_LOW_CONFIDENCE = 0.6
COORDGRID_NEAR_EDGE_PX = 8.0
COORDGRID_OFF_CENTRE = 0.35


def _num(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("%s must be finite" % what)
    return number


def _label(col, row):
    return "%s%d" % (chr(ord("A") + col), row + 1)


def _target(raw, width, height):
    if not isinstance(raw, dict):
        raise ValueError("target must be a dict")
    tid = str(raw.get("id") or "").strip().lstrip("#")
    if not tid:
        raise ValueError("target id required")
    box = raw.get("bbox")
    if not isinstance(box, dict):
        box = raw
    x = _num(box.get("x"), "target x")
    y = _num(box.get("y"), "target y")
    w = _num(box.get("w"), "target w")
    h = _num(box.get("h"), "target h")
    if w <= 0 or h <= 0:
        raise ValueError("target %s size must be > 0" % tid)
    if x < 0 or y < 0 or x + w > width or y + h > height:
        raise ValueError(
            "target %s lies outside the viewport" % tid)
    return {"id": tid,
            "label": str(raw.get("label") or "").strip(),
            "x": x, "y": y, "w": w, "h": h}


def coordgrid_compile(viewport, targets, picks=None,
                      cols=10, rows=10):
    """Ground picks on a labelled coordinate grid.

    ``viewport`` is {width, height}; ``targets`` is
    [{id, label, x, y, w, h}] (or bbox dict); ``picks``
    is [{target, x, y, cell, confidence}] — the point
    an agent claims for each target after reading a
    grid overlay. Returns per-pick cell/hit/margin/
    centre-distance/ambiguity, unpicked and duplicate
    targets, accuracy, and a deterministic hash.
    Structural problems raise ValueError; a missed
    pick is measured, not raised."""
    if not isinstance(viewport, dict):
        raise ValueError("viewport must be a dict")
    width = _num(viewport.get("width"), "viewport width")
    height = _num(viewport.get("height"),
                  "viewport height")
    if width <= 0 or height <= 0:
        raise ValueError("viewport size must be > 0")
    for name, value, cap in (
            ("cols", cols, COORDGRID_MAX_COLS),
            ("rows", rows, COORDGRID_MAX_ROWS)):
        if isinstance(value, bool) \
                or not isinstance(value, int) \
                or not 1 <= value <= cap:
            raise ValueError("%s 1..%d" % (name, cap))
    if not isinstance(targets, list) or not targets \
            or len(targets) > COORDGRID_MAX_TARGETS:
        raise ValueError(
            "targets 1..%d" % COORDGRID_MAX_TARGETS)
    by_id, parsed_targets = {}, []
    for raw in targets:
        target = _target(raw, width, height)
        if target["id"] in by_id:
            raise ValueError(
                "target ids unique: %s" % target["id"])
        by_id[target["id"]] = target
        parsed_targets.append(target)
    picks = picks or []
    if not isinstance(picks, list) \
            or len(picks) > COORDGRID_MAX_PICKS:
        raise ValueError(
            "picks 0..%d" % COORDGRID_MAX_PICKS)
    cell_w, cell_h = width / cols, height / rows

    def cell_of(px, py):
        col = min(cols - 1, max(0, int(px // cell_w)))
        row = min(rows - 1, max(0, int(py // cell_h)))
        return col, row, _label(col, row)

    for target in parsed_targets:
        cx = target["x"] + target["w"] / 2.0
        cy = target["y"] + target["h"] / 2.0
        target["centre"] = [round(cx, 3), round(cy, 3)]
        target["centre_cell"] = cell_of(cx, cy)[2]
        col_lo = cell_of(target["x"], cy)[0]
        col_hi = cell_of(
            target["x"] + target["w"] - 1e-9, cy)[0]
        row_lo = cell_of(cx, target["y"])[1]
        row_hi = cell_of(
            cx, target["y"] + target["h"] - 1e-9)[1]
        target["cells_spanned"] = [
            _label(col, row)
            for row in range(row_lo, row_hi + 1)
            for col in range(col_lo, col_hi + 1)]
        target["tiny"] = bool(
            target["w"] < cell_w / 2.0
            or target["h"] < cell_h / 2.0)
    parsed_picks, pick_counts = [], {}
    for raw in picks:
        if not isinstance(raw, dict):
            raise ValueError("pick must be a dict")
        tid = str(raw.get("target") or "") \
            .strip().lstrip("#")
        if tid not in by_id:
            raise ValueError("pick for unknown target %r"
                             % (raw.get("target"),))
        px = _num(raw.get("x"), "pick x")
        py = _num(raw.get("y"), "pick y")
        confidence = raw.get("confidence")
        if confidence is not None:
            confidence = _num(confidence,
                              "pick confidence")
            if not 0.0 <= confidence <= 1.0:
                raise ValueError(
                    "pick confidence 0..1 for %s" % tid)
        target = by_id[tid]
        inside_viewport = 0 <= px <= width \
            and 0 <= py <= height
        hit = bool(target["x"] <= px
                   <= target["x"] + target["w"]
                   and target["y"] <= py
                   <= target["y"] + target["h"])
        margin = min(px - target["x"],
                     target["x"] + target["w"] - px,
                     py - target["y"],
                     target["y"] + target["h"] - py)
        cx, cy = target["centre"]
        diag = math.hypot(target["w"], target["h"]) or 1.0
        centre_dist = math.hypot(px - cx, py - cy)
        also_inside = sorted(
            other["id"] for other in parsed_targets
            if other["id"] != tid
            and other["x"] <= px
            <= other["x"] + other["w"]
            and other["y"] <= py
            <= other["y"] + other["h"])
        claimed = str(raw.get("cell") or "") \
            .strip().upper()
        actual_cell = cell_of(px, py)[2] \
            if inside_viewport else None
        pick_counts[tid] = pick_counts.get(tid, 0) + 1
        parsed_picks.append({
            "target": tid, "x": px, "y": py,
            "cell": actual_cell,
            "claimed_cell": claimed or None,
            "cell_mismatch": bool(
                claimed and actual_cell
                and claimed != actual_cell),
            "inside_viewport": inside_viewport,
            "hit": hit,
            "margin_px": round(margin, 3),
            "near_edge": bool(
                hit and margin < COORDGRID_NEAR_EDGE_PX),
            "centre_distance_px": round(centre_dist, 3),
            "centre_distance_ratio": round(
                centre_dist / diag, 6),
            "off_centre": bool(
                hit and centre_dist / diag
                > COORDGRID_OFF_CENTRE),
            "also_inside": also_inside,
            "ambiguous": bool(hit and also_inside),
            "confidence": confidence,
            "low_confidence": bool(
                confidence is not None
                and confidence
                < COORDGRID_LOW_CONFIDENCE)})
    hits = sum(1 for p in parsed_picks if p["hit"])
    stats = {
        "targets": len(parsed_targets),
        "picks": len(parsed_picks),
        "hits": hits,
        "misses": sorted(
            p["target"] for p in parsed_picks
            if not p["hit"] and p["inside_viewport"]),
        "out_of_viewport": sorted(
            p["target"] for p in parsed_picks
            if not p["inside_viewport"]),
        "ambiguous": sorted(
            p["target"] for p in parsed_picks
            if p["ambiguous"]),
        "cell_mismatches": sorted(
            p["target"] for p in parsed_picks
            if p["cell_mismatch"]),
        "unpicked": sorted(
            t["id"] for t in parsed_targets
            if pick_counts.get(t["id"], 0) == 0),
        "duplicate_picks": sorted(
            tid for tid, n in pick_counts.items()
            if n > 1),
        "tiny_targets": sorted(
            t["id"] for t in parsed_targets if t["tiny"]),
        "low_confidence": sorted(
            p["target"] for p in parsed_picks
            if p["low_confidence"]),
        "near_edge": sorted(
            p["target"] for p in parsed_picks
            if p["near_edge"]),
        "off_centre": sorted(
            p["target"] for p in parsed_picks
            if p["off_centre"]),
        "accuracy": round(hits / len(parsed_picks), 6)
        if parsed_picks else 0.0,
        "mean_centre_ratio": round(
            sum(p["centre_distance_ratio"]
                for p in parsed_picks)
            / len(parsed_picks), 6)
        if parsed_picks else 0.0,
        "min_margin_px": min(
            (p["margin_px"] for p in parsed_picks),
            default=None)}
    out = {"viewport": {"width": width,
                        "height": height},
           "cols": cols, "rows": rows,
           "cell": {"w": round(cell_w, 3),
                    "h": round(cell_h, 3)},
           "targets": parsed_targets,
           "picks": parsed_picks, "stats": stats}
    payload = json.dumps(out, sort_keys=True,
                         ensure_ascii=False)
    out["sha256"] = hashlib.sha256(
        payload.encode("utf-8")).hexdigest()
    return out


def coordgrid_svg_text(viewport, targets, picks=None,
                       cols=10, rows=10):
    """Labelled grid overlay as SVG: cells, targets,
    picks."""
    req = coordgrid_compile(viewport, targets, picks,
                            cols, rows)
    width = req["viewport"]["width"]
    height = req["viewport"]["height"]
    scale = 960.0 / width
    out_w, out_h = 960, int(round(height * scale)) + 30
    cell_w = req["cell"]["w"] * scale
    cell_h = req["cell"]["h"] * scale
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="%d" height="%d" '
             'viewBox="0 0 %d %d">'
             % (out_w, out_h, out_w, out_h),
             '<rect width="100%%" height="100%%" '
             'fill="#181820"/>']
    for col in range(cols + 1):
        parts.append(
            '<line x1="%.1f" y1="0" x2="%.1f" '
            'y2="%.1f" stroke="#3a3a4a"/>'
            % (col * cell_w, col * cell_w,
               height * scale))
    for row in range(rows + 1):
        parts.append(
            '<line x1="0" y1="%.1f" x2="960" '
            'y2="%.1f" stroke="#3a3a4a"/>'
            % (row * cell_h, row * cell_h))
    for col in range(cols):
        for row in range(rows):
            parts.append(
                '<text x="%.1f" y="%.1f" '
                'fill="#7a7a90" font-size="11">'
                '%s</text>'
                % (col * cell_w + 4, row * cell_h + 14,
                   _label(col, row)))
    for target in req["targets"]:
        parts.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" '
            'height="%.1f" fill="none" '
            'stroke="#e8b34b" stroke-width="2"/>'
            % (target["x"] * scale, target["y"] * scale,
               target["w"] * scale,
               target["h"] * scale))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="#e8b34b" '
            'font-size="12">%s %s</text>'
            % (target["x"] * scale + 4,
               target["y"] * scale + 15,
               html.escape(target["id"]),
               target["centre_cell"]))
    for pick in req["picks"]:
        colour = "#5fd35f" if pick["hit"] else "#e84b4b"
        parts.append(
            '<circle cx="%.1f" cy="%.1f" r="7" '
            'fill="none" stroke="%s" '
            'stroke-width="3"/>'
            % (pick["x"] * scale, pick["y"] * scale,
               colour))
        parts.append(
            '<line x1="%.1f" y1="%.1f" x2="%.1f" '
            'y2="%.1f" stroke="%s"/>'
            % (pick["x"] * scale - 10,
               pick["y"] * scale,
               pick["x"] * scale + 10,
               pick["y"] * scale, colour))
    st = req["stats"]
    parts.append(
        '<text x="10" y="%d" fill="#b4b4c3" '
        'font-size="13">coordgrid %d/%d hits, '
        'accuracy %.2f, misses %s</text>'
        % (out_h - 8, st["hits"], st["picks"],
           st["accuracy"], st["misses"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def coordgrid_png_bytes(viewport, targets, picks=None,
                        cols=10, rows=10):
    """Labelled grid overlay sheet as PNG bytes."""
    from PIL import Image, ImageDraw
    req = coordgrid_compile(viewport, targets, picks,
                            cols, rows)
    width = req["viewport"]["width"]
    height = req["viewport"]["height"]
    scale = 960.0 / width
    sheet_h = int(round(height * scale))
    img = Image.new("RGB", (960, sheet_h + 120),
                    (24, 24, 32))
    draw = ImageDraw.Draw(img)
    cell_w = req["cell"]["w"] * scale
    cell_h = req["cell"]["h"] * scale
    for col in range(cols + 1):
        draw.line([(col * cell_w, 0),
                   (col * cell_w, sheet_h)],
                  fill=(58, 58, 74))
    for row in range(rows + 1):
        draw.line([(0, row * cell_h),
                   (960, row * cell_h)],
                  fill=(58, 58, 74))
    for col in range(cols):
        for row in range(rows):
            draw.text((col * cell_w + 4,
                       row * cell_h + 4),
                      _label(col, row),
                      fill=(122, 122, 144))
    for target in req["targets"]:
        draw.rectangle(
            [target["x"] * scale, target["y"] * scale,
             (target["x"] + target["w"]) * scale,
             (target["y"] + target["h"]) * scale],
            outline=(232, 179, 75), width=2)
        draw.text((target["x"] * scale + 4,
                   target["y"] * scale + 16),
                  "%s %s" % (target["id"],
                             target["centre_cell"]),
                  fill=(232, 179, 75))
    for pick in req["picks"]:
        colour = (95, 211, 95) if pick["hit"] \
            else (232, 75, 75)
        px, py = pick["x"] * scale, pick["y"] * scale
        draw.ellipse([px - 8, py - 8, px + 8, py + 8],
                     outline=colour, width=3)
        draw.line([(px - 12, py), (px + 12, py)],
                  fill=colour, width=2)
        draw.line([(px, py - 12), (px, py + 12)],
                  fill=colour, width=2)
    st = req["stats"]
    lines = [
        "coordgrid %dx%d grid, %d targets, %d picks, "
        "%d hits" % (cols, rows, st["targets"],
                     st["picks"], st["hits"]),
        "accuracy %.2f  misses %s  ambiguous %s"
        % (st["accuracy"], st["misses"],
           st["ambiguous"]),
        "unpicked %s  cell mismatches %s"
        % (st["unpicked"], st["cell_mismatches"]),
        "coordgrid sha %s" % req["sha256"][:16]]
    y = sheet_h + 12
    for line in lines:
        draw.text((30, y), line[:110],
                  fill=(180, 180, 195))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _compile_kwargs(d):
    return {"picks": d.get("picks"),
            "cols": d.get("cols", 10),
            "rows": d.get("rows", 10)}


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
        add("coordgrid-film-undeclared", "error",
            "film name not declared",
            "declare film {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("coordgrid-licence", "error",
            "licence %r is not contract-only (source "
            "licence unverified)" % (d.get("licence"),),
            "declare contract-only; the browser host "
            "stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = coordgrid_compile(
            d.get("viewport"), d.get("targets"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("coordgrid-invalid-input", "error", str(exc),
            "declare viewport/targets/picks that exist",
            "gridded")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"targets": st["targets"],
                 "picks": st["picks"],
                 "hits": st["hits"],
                 "accuracy": st["accuracy"],
                 "sha256": proof["sha256"]}
        if st["misses"]:
            add("coordgrid-miss", "error",
                "pick(s) outside their target: %s"
                % (st["misses"],),
                "re-read the grid cell and pick inside "
                "the target bbox", "grounded")
        if st["out_of_viewport"]:
            add("coordgrid-out-of-viewport", "error",
                "pick(s) outside the viewport: %s"
                % (st["out_of_viewport"],),
                "pick a point the screenshot shows",
                "grounded")
        if st["ambiguous"]:
            add("coordgrid-ambiguous", "error",
                "pick(s) also inside another target: %s"
                % (st["ambiguous"],),
                "pick a point only the target covers",
                "unambiguous")
        if st["cell_mismatches"]:
            add("coordgrid-cell-mismatch", "error",
                "claimed cell differs from the pick's "
                "cell: %s" % (st["cell_mismatches"],),
                "claim the cell the point actually "
                "falls in", "unambiguous")
        if st["unpicked"]:
            add("coordgrid-unpicked", "error",
                "target(s) never picked: %s"
                % (st["unpicked"],),
                "pick every declared target", "covered")
        if st["duplicate_picks"]:
            add("coordgrid-duplicate-pick", "error",
                "target(s) picked more than once: %s"
                % (st["duplicate_picks"],),
                "keep one pick per target", "covered")
        if st["tiny_targets"]:
            add("coordgrid-tiny-target", "warning",
                "target(s) smaller than half a cell: %s"
                % (st["tiny_targets"],),
                "use a finer grid for small targets",
                "covered")
        if st["low_confidence"]:
            add("coordgrid-low-confidence", "warning",
                "pick(s) below %.1f confidence: %s"
                % (COORDGRID_LOW_CONFIDENCE,
                   st["low_confidence"]),
                "zoom the cell and re-pick", "covered")
        if st["near_edge"]:
            add("coordgrid-near-edge", "warning",
                "pick(s) within %gpx of the target "
                "edge: %s"
                % (COORDGRID_NEAR_EDGE_PX,
                   st["near_edge"]),
                "pick nearer the centre", "grounded")
        if st["off_centre"]:
            add("coordgrid-off-centre", "warning",
                "pick(s) far from the target centre: %s"
                % (st["off_centre"],),
                "pick nearer the centre", "grounded")
        if complete:
            if rendered != proof:
                add("coordgrid-rendered-mismatch",
                    "error",
                    "rendered coordgrid differs from "
                    "coordgrid_compile output",
                    "ship coordgrid_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in COORDGRID_STATUSES:
        add("coordgrid-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("coordgrid-output-failed", "error",
            "coordgrid marked failed",
            "re-ground the picks; do not ship",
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
                "code": "coordgrid-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without "
                           "a reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "coordgrid-accept-unknown-code",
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
        raise ValueError("coordgrid bundle must be a dict")
    out = {"film": d.get("film"),
           "licence": d.get("licence"),
           "viewport": d.get("viewport"),
           "targets": d.get("targets")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def coordgrid_plan(d):
    """Plan the coordinate-grid grounding gate. ``d``
    is {"film": {"name"}, "licence": "contract-only",
    "viewport", "targets", "picks", "cols", "rows",
    "rendered": <coordgrid_compile output>, "status",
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
        "kind": "coordgrid", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "coordgrid_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "coordgrid_verified": verified,
        "facts": facts})
    return normalised


def coordgrid_check(plan):
    """Validate a :func:`coordgrid_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "coordgrid":
        raise ValueError("not a coordgrid_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "coordgrid_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "coordgrid_verified": verified,
            "facts": facts,
            "coverage": coordgrid_coverage()}


def coordgrid_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(coordgrid_check,
                        coordgrid_text, plan)


def coordgrid_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("coordgrid", coordgrid_check, plan)


def coordgrid_coverage():
    """The six grounding guarantees, all enforced, plus
    honest pipeline coverage: the grid is labelled and
    every pick measured here; the browser host that
    takes the screenshot stays outside."""
    return {"total": len(COORDGRID_GUARANTEES),
            "enforced": len(COORDGRID_GUARANTEES),
            "guarantees": [g[0]
                           for g in COORDGRID_GUARANTEES],
            "pipeline": [
                {"stage": "declared",
                 "status": "covered",
                 "note": "film, contract-only licence"},
                {"stage": "gridded",
                 "status": "covered",
                 "note": "labelled coordinate grid"},
                {"stage": "grounded",
                 "status": "covered",
                 "note": "hit, margin, centre distance"},
                {"stage": "unambiguous",
                 "status": "covered",
                 "note": "overlap + claimed cell"},
                {"stage": "covered",
                 "status": "covered",
                 "note": "every target picked once"},
                {"stage": "rendered",
                 "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, viewport,
    targets, picks} فيُقاس هنا (mode: "measure")؛
    بلا مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "coordgrid needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("viewport") \
                or not bundle.get("targets"):
            raise ValueError(
                "coordgrid needs rendered, or "
                "viewport+targets")
        bundle["rendered"] = coordgrid_compile(
            bundle["viewport"], bundle["targets"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = coordgrid_report(coordgrid_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة التثبيت على شبكة الإحداثيات: لقطة مغطاة "
        "بشبكة مسمّاة (حروف أعمدة وأرقام صفوف) وكل "
        "نقطة يدّعيها الوكيل لهدف تُقاس — داخل صندوقه "
        "أم خارجه وهامشها عن الحافة وبعدها عن المركز "
        "وغموضها بين أهداف متراكبة وصدق خليتها "
        "المدّعاة وغير الملتقط والمكرر والصغير ومنخفض "
        "الثقة — ورسم SVG وPNG بتراكب الشبكة والأهداف "
        "والنقاط قبل الشحن",
        "film{name}, licence, viewport, targets, "
        "picks?, cols?, rows?, rendered? | "
        "viewport+targets+picks, accepted?"),
}
