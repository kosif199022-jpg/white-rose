"""بوابة فحص اللوحة بشبكة مغطاة (film.gridinspect).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``gridinspect`` في القلم الحي: لوحة متجهية
محلية يرقّعها الوكيل بـ #id ويفحصها عبر PNG بشبكة
مغطاة، فتُقرأ المواضع من خلايا مسمّاة بدل التخمين.
فكرة مضيف لوحة مدروسة منها (رخصة المصدر غير متحقق
منها كما دوّنها القلم؛ المضيف نفسه غير مضمّن) —
عقد فقط، لا مضيف ولا كود منسوخ أو مطلوب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.pgrid`` تدقق شبكة بكسل نصية، و``film.snaplook``
تقصّ صورة نقطية، و``film.poseguide`` تراكب دليل
وضعية؛ لا شيء قبلها قاس قائمة عناصر متجهية مقابل
شبكة فحص مسمّاة أو طبّق رقع #id أو رسم التراكب
الذي يقرأه الوكيل.

- :func:`gridinspect_compile` قياس العناصر على الشبكة.
- :func:`gridinspect_svg_text` اللوحة وتراكب الشبكة.
- :func:`gridinspect_png_bytes` ورقة فحص الشبكة.
- البوابة ``gridinspect_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, canvas, elements,
  cell, major_every, patches, rendered, status,
  accepted} بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف اللوحة يبقى خارجًا؛ البوابة تحكم على
قائمة العناصر المعلنة هنا، لا تفتح محررًا حيًا.
"""

import hashlib
import html
import io
import json
import math

from .gate_report import gate_report as _gate_report

CAPABILITY = "film.gridinspect"

GRIDINSPECT_GUARANTEES = (
    ("declared", "film declared; licence contract-only "
     "(source licence unverified, host stays outside)"),
    ("gridded", "canvas divided into labelled cells "
     "(column letters, row numbers) with major lines"),
    ("measured", "every element measured: cells spanned, "
     "grid deviation + snap target, overlaps, margins, "
     "out-of-canvas, crowded/empty cells"),
    ("patched", "#id patches applied to named elements "
     "only; unknown ids and fields refused"),
    ("inspected", "grid-overlay PNG + SVG rendered with "
     "cell labels and element ids for the agent to read"),
    ("rendered", "inspection compiled deterministically "
     "and hashed; tampered output blocks"),
)
GRIDINSPECT_STATUSES = ("completed", "failed")
GRIDINSPECT_MAX_ELEMENTS = 512
GRIDINSPECT_MAX_PATCHES = 256
GRIDINSPECT_KINDS = ("rect", "circle", "ellipse", "line",
                     "text", "image")
GRIDINSPECT_PATCH_FIELDS = ("x", "y", "w", "h", "label",
                            "fill", "kind")


def _num(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("%s must be finite" % what)
    return number


def _col_label(col):
    label = ""
    col += 1
    while col:
        col, rem = divmod(col - 1, 26)
        label = chr(65 + rem) + label
    return label


def _element(raw):
    if not isinstance(raw, dict):
        raise ValueError("element must be a dict")
    eid = str(raw.get("id") or "").strip().lstrip("#")
    if not eid:
        raise ValueError("element id required")
    kind = str(raw.get("kind") or "rect").strip().lower()
    if kind not in GRIDINSPECT_KINDS:
        raise ValueError("element %s kind %r" % (eid, kind))
    width = _num(raw.get("w"), "element w")
    height = _num(raw.get("h"), "element h")
    if width <= 0 or height <= 0:
        raise ValueError("element %s w/h > 0" % eid)
    fill = str(raw.get("fill") or "#F2C14E").strip()
    if len(fill) != 7 or not fill.startswith("#"):
        raise ValueError("element %s fill #RRGGBB" % eid)
    try:
        int(fill[1:], 16)
    except ValueError:
        raise ValueError("element %s fill #RRGGBB" % eid)
    return {"id": eid, "kind": kind,
            "x": _num(raw.get("x"), "element x"),
            "y": _num(raw.get("y"), "element y"),
            "w": width, "h": height,
            "label": str(raw.get("label") or "").strip(),
            "fill": fill.upper()}


def _apply_patches(by_id, patches):
    applied = []
    for patch in patches:
        if not isinstance(patch, dict):
            raise ValueError("patch must be a dict")
        pid = str(patch.get("id") or "").strip().lstrip("#")
        if pid not in by_id:
            raise ValueError("patch #%s: no such element"
                             % pid)
        changes = patch.get("set")
        if not isinstance(changes, dict) or not changes:
            raise ValueError("patch #%s set required" % pid)
        unknown = sorted(set(changes)
                         - set(GRIDINSPECT_PATCH_FIELDS))
        if unknown:
            raise ValueError("patch #%s unknown field(s) %s"
                             % (pid, unknown))
        merged = dict(by_id[pid])
        merged.update(changes)
        by_id[pid] = _element(merged)
        applied.append({"id": pid,
                        "fields": sorted(changes)})
    return applied


def gridinspect_compile(canvas, elements, cell=40.0,
                        major_every=4, patches=None):
    """Inspect a vector canvas through a labelled grid.

    ``canvas`` is {w, h}; ``elements`` is [{id, kind, x,
    y, w, h, label, fill}]; ``cell`` is the grid pitch
    in canvas units and ``major_every`` marks major
    lines. ``patches`` is [{id, set: {x/y/w/h/label/
    fill/kind}}] applied by #id before measuring.
    Returns cells spanned, grid deviation with snap
    targets, overlaps, occupancy and margins, hashed.
    Structural problems raise ValueError."""
    if not isinstance(canvas, dict):
        raise ValueError("canvas must be a dict {w, h}")
    cw = _num(canvas.get("w"), "canvas w")
    ch = _num(canvas.get("h"), "canvas h")
    if not (40 <= cw <= 8192 and 40 <= ch <= 8192):
        raise ValueError("canvas w/h 40..8192")
    cell = _num(cell, "cell")
    if not 4 <= cell <= min(cw, ch):
        raise ValueError("cell 4..min(canvas w, h)")
    if isinstance(major_every, bool) \
            or not isinstance(major_every, int) \
            or not 1 <= major_every <= 16:
        raise ValueError("major_every 1..16")
    if not isinstance(elements, list) or not elements \
            or len(elements) > GRIDINSPECT_MAX_ELEMENTS:
        raise ValueError("elements 1..%d"
                         % GRIDINSPECT_MAX_ELEMENTS)
    by_id, order = {}, []
    for raw in elements:
        element = _element(raw)
        if element["id"] in by_id:
            raise ValueError("element ids unique: %s"
                             % element["id"])
        by_id[element["id"]] = element
        order.append(element["id"])
    patches = patches or []
    if not isinstance(patches, list) \
            or len(patches) > GRIDINSPECT_MAX_PATCHES:
        raise ValueError("patches 0..%d"
                         % GRIDINSPECT_MAX_PATCHES)
    applied = _apply_patches(by_id, patches)
    cols = int(math.ceil(cw / cell))
    rows = int(math.ceil(ch / cell))
    measured, occupancy = [], {}
    off_grid, out_of_canvas, unlabelled = [], [], []
    for eid in order:
        el = by_id[eid]
        c0 = int(math.floor(el["x"] / cell))
        c1 = int(math.floor(
            max(el["x"], el["x"] + el["w"] - 1e-9) / cell))
        r0 = int(math.floor(el["y"] / cell))
        r1 = int(math.floor(
            max(el["y"], el["y"] + el["h"] - 1e-9) / cell))
        for c in range(max(0, c0), min(cols - 1, c1) + 1):
            for r in range(max(0, r0),
                           min(rows - 1, r1) + 1):
                key = "%s%d" % (_col_label(c), r + 1)
                occupancy.setdefault(key, []).append(eid)

        def deviation(value):
            return abs(value - round(value / cell) * cell)

        dev = max(deviation(el["x"]), deviation(el["y"]),
                  deviation(el["x"] + el["w"]),
                  deviation(el["y"] + el["h"]))
        inside = el["x"] >= 0 and el["y"] >= 0 \
            and el["x"] + el["w"] <= cw \
            and el["y"] + el["h"] <= ch
        if dev > 0.5:
            off_grid.append(eid)
        if not inside:
            out_of_canvas.append(eid)
        if not el["label"]:
            unlabelled.append(eid)
        measured.append(dict(
            el,
            cell_from="%s%d" % (_col_label(max(0, c0)),
                                max(0, r0) + 1),
            cell_to="%s%d" % (
                _col_label(min(cols - 1, c1)),
                min(rows - 1, r1) + 1),
            cells_spanned=max(0, min(cols - 1, c1)
                              - max(0, c0) + 1)
            * max(0, min(rows - 1, r1) - max(0, r0) + 1),
            grid_deviation=round(dev, 2),
            snap_to=[round(round(el["x"] / cell) * cell, 2),
                     round(round(el["y"] / cell) * cell, 2)],
            inside=inside))
    overlaps = []
    for i, a in enumerate(measured):
        for b in measured[i + 1:]:
            ox = min(a["x"] + a["w"], b["x"] + b["w"]) \
                - max(a["x"], b["x"])
            oy = min(a["y"] + a["h"], b["y"] + b["h"]) \
                - max(a["y"], b["y"])
            if ox > 0 and oy > 0:
                area = ox * oy
                overlaps.append({
                    "a": a["id"], "b": b["id"],
                    "area": round(area, 2),
                    "share_of_smaller": round(
                        area / min(a["w"] * a["h"],
                                   b["w"] * b["h"]), 4)})
    x_edges, y_edges = {}, {}
    for el in measured:
        x_edges.setdefault(el["x"], []).append(el["id"])
        y_edges.setdefault(el["y"], []).append(el["id"])
    stats = {
        "canvas": [cw, ch], "cell": cell,
        "major_every": major_every,
        "cols": cols, "rows": rows,
        "col_labels": [_col_label(c) for c in range(cols)],
        "elements": len(measured),
        "patches_applied": len(applied),
        "off_grid": off_grid,
        "out_of_canvas": out_of_canvas,
        "unlabelled": unlabelled,
        "overlaps": overlaps,
        "max_overlap_share": max(
            [o["share_of_smaller"] for o in overlaps],
            default=0.0),
        "occupied_cells": len(occupancy),
        "empty_share": round(
            1 - len(occupancy) / (cols * rows), 4),
        "crowded_cells": sorted(
            k for k, v in occupancy.items() if len(v) >= 3),
        "coverage_share": round(
            sum(e["w"] * e["h"] for e in measured)
            / (cw * ch), 4),
        "margins": {
            "left": min(e["x"] for e in measured),
            "top": min(e["y"] for e in measured),
            "right": round(cw - max(
                e["x"] + e["w"] for e in measured), 2),
            "bottom": round(ch - max(
                e["y"] + e["h"] for e in measured), 2)},
        "aligned_x": {str(k): v for k, v in
                      sorted(x_edges.items())
                      if len(v) > 1},
        "aligned_y": {str(k): v for k, v in
                      sorted(y_edges.items())
                      if len(v) > 1},
        "reading_order": [e["id"] for e in sorted(
            measured, key=lambda e: (e["y"], e["x"]))]}
    out = {"canvas": {"w": cw, "h": ch}, "cell": cell,
           "major_every": major_every,
           "elements": measured, "patches": applied,
           "occupancy": {k: occupancy[k]
                         for k in sorted(occupancy)},
           "stats": stats}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode("utf-8")).hexdigest()
    return out


def gridinspect_svg_text(canvas, elements, cell=40.0,
                         major_every=4, patches=None):
    """SVG of the canvas with labelled grid overlay."""
    req = gridinspect_compile(canvas, elements, cell,
                              major_every, patches)
    cw, ch = req["canvas"]["w"], req["canvas"]["h"]
    pad = 28
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="%d" height="%d" viewBox="-%d -%d %d %d">'
             % (cw + pad, ch + pad + 20, pad, pad,
                cw + pad, ch + pad + 20),
             '<rect x="-%d" y="-%d" width="100%%" '
             'height="100%%" fill="#181824"/>' % (pad, pad)]
    for el in req["elements"]:
        if el["kind"] in ("circle", "ellipse"):
            parts.append(
                '<ellipse id="%s" cx="%.1f" cy="%.1f" '
                'rx="%.1f" ry="%.1f" fill="%s" '
                'fill-opacity="0.85"/>'
                % (html.escape(el["id"]),
                   el["x"] + el["w"] / 2,
                   el["y"] + el["h"] / 2,
                   el["w"] / 2, el["h"] / 2, el["fill"]))
        elif el["kind"] == "line":
            parts.append(
                '<line id="%s" x1="%.1f" y1="%.1f" '
                'x2="%.1f" y2="%.1f" stroke="%s" '
                'stroke-width="3"/>'
                % (html.escape(el["id"]), el["x"], el["y"],
                   el["x"] + el["w"], el["y"] + el["h"],
                   el["fill"]))
        else:
            parts.append(
                '<rect id="%s" x="%.1f" y="%.1f" '
                'width="%.1f" height="%.1f" fill="%s" '
                'fill-opacity="0.85"/>'
                % (html.escape(el["id"]), el["x"], el["y"],
                   el["w"], el["h"], el["fill"]))
    st = req["stats"]
    for c in range(st["cols"] + 1):
        x = min(c * cell, cw)
        major = c % major_every == 0
        parts.append(
            '<line x1="%.1f" y1="0" x2="%.1f" y2="%.1f" '
            'stroke="%s" stroke-width="%d"/>'
            % (x, x, ch, "#E4572E" if major else "#3A3A52",
               2 if major else 1))
        if c < st["cols"]:
            parts.append(
                '<text x="%.1f" y="-8" fill="#B4B4C3" '
                'font-size="11" text-anchor="middle">%s'
                '</text>' % (x + cell / 2,
                             st["col_labels"][c]))
    for r in range(st["rows"] + 1):
        y = min(r * cell, ch)
        major = r % major_every == 0
        parts.append(
            '<line x1="0" y1="%.1f" x2="%.1f" y2="%.1f" '
            'stroke="%s" stroke-width="%d"/>'
            % (y, cw, y, "#E4572E" if major else "#3A3A52",
               2 if major else 1))
        if r < st["rows"]:
            parts.append(
                '<text x="-8" y="%.1f" fill="#B4B4C3" '
                'font-size="11" text-anchor="end">%d</text>'
                % (y + cell / 2 + 4, r + 1))
    for el in req["elements"]:
        parts.append(
            '<text x="%.1f" y="%.1f" fill="#FFFFFF" '
            'font-size="12">#%s %s</text>'
            % (el["x"] + 4, el["y"] + 16,
               html.escape(el["id"]), el["cell_from"]))
    parts.append(
        '<text x="0" y="%.1f" fill="#B4B4C3" '
        'font-size="12">gridinspect %dx%d cell %.0f: '
        '%d element(s), %d patch(es), off-grid %s</text>'
        % (ch + 18, cw, ch, cell, st["elements"],
           st["patches_applied"], st["off_grid"]))
    parts.append("</svg>")
    return "\n".join(parts)


def gridinspect_png_bytes(canvas, elements, cell=40.0,
                          major_every=4, patches=None):
    """PNG grid-overlay inspection sheet + summary."""
    from PIL import Image, ImageDraw
    req = gridinspect_compile(canvas, elements, cell,
                              major_every, patches)
    cw, ch = req["canvas"]["w"], req["canvas"]["h"]
    img = Image.new("RGB", (960, 540), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    scale = min(860 / cw, 380 / ch)
    ox, oy = 60, 36

    def pt(x, y):
        return (ox + x * scale, oy + y * scale)

    def rgb(fill):
        return tuple(int(fill[i:i + 2], 16)
                     for i in (1, 3, 5))

    for el in req["elements"]:
        x0, y0 = pt(el["x"], el["y"])
        x1, y1 = pt(el["x"] + el["w"], el["y"] + el["h"])
        if el["kind"] in ("circle", "ellipse"):
            draw.ellipse([x0, y0, x1, y1],
                         fill=rgb(el["fill"]))
        elif el["kind"] == "line":
            draw.line([x0, y0, x1, y1],
                      fill=rgb(el["fill"]), width=3)
        else:
            draw.rectangle([x0, y0, x1, y1],
                           fill=rgb(el["fill"]))
    st = req["stats"]
    for c in range(st["cols"] + 1):
        x = ox + min(c * cell, cw) * scale
        major = c % major_every == 0
        draw.line([x, oy, x, oy + ch * scale],
                  fill=(228, 87, 46) if major
                  else (58, 58, 82),
                  width=2 if major else 1)
        if c < st["cols"]:
            draw.text((x + cell * scale / 2 - 4, oy - 18),
                      st["col_labels"][c],
                      fill=(180, 180, 195))
    for r in range(st["rows"] + 1):
        y = oy + min(r * cell, ch) * scale
        major = r % major_every == 0
        draw.line([ox, y, ox + cw * scale, y],
                  fill=(228, 87, 46) if major
                  else (58, 58, 82),
                  width=2 if major else 1)
        if r < st["rows"]:
            draw.text((ox - 24, y + cell * scale / 2 - 6),
                      str(r + 1), fill=(180, 180, 195))
    for el in req["elements"]:
        x0, y0 = pt(el["x"], el["y"])
        draw.text((x0 + 4, y0 + 4),
                  "#%s %s" % (el["id"], el["cell_from"]),
                  fill=(255, 255, 255))
    lines = [
        "gridinspect %dx%d cell %.0f major %d: %d "
        "element(s), %d patch(es) applied"
        % (cw, ch, cell, major_every, st["elements"],
           st["patches_applied"]),
        "occupied %d/%d cells, empty %.0f%%, coverage "
        "%.0f%%, overlaps %d"
        % (st["occupied_cells"], st["cols"] * st["rows"],
           100 * st["empty_share"],
           100 * st["coverage_share"], len(st["overlaps"])),
        "off-grid %s out-of-canvas %s crowded %s"
        % (st["off_grid"], st["out_of_canvas"],
           st["crowded_cells"]),
        "gridinspect sha %s" % req["sha256"][:16]]
    y = 450
    for line in lines:
        draw.text((30, y), line[:110],
                  fill=(180, 180, 195))
        y += 22
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def _compile_kwargs(bundle):
    return {"cell": bundle.get("cell", 40.0),
            "major_every": bundle.get("major_every", 4),
            "patches": bundle.get("patches")}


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
        add("gridinspect-film-undeclared", "error",
            "film name not declared", "declare film {name}")
    licence = str(bundle.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("gridinspect-licence", "error",
            "licence %r is not contract-only (source "
            "licence unverified)" % (bundle.get("licence"),),
            "declare contract-only; the canvas host "
            "stays outside")
    rendered = bundle.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = gridinspect_compile(
            bundle.get("canvas"), bundle.get("elements"),
            **_compile_kwargs(bundle))
    except (ValueError, TypeError) as exc:
        add("gridinspect-invalid-input", "error", str(exc),
            "declare canvas/elements/cell and #id "
            "patches that exist", "gridded")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"elements": st["elements"],
                 "cols": st["cols"], "rows": st["rows"],
                 "patches_applied": st["patches_applied"],
                 "off_grid": st["off_grid"],
                 "sha256": proof["sha256"]}
        if st["out_of_canvas"]:
            add("gridinspect-out-of-canvas", "error",
                "element(s) outside the canvas: %s"
                % (st["out_of_canvas"],),
                "patch them back inside by #id",
                "measured")
        if st["max_overlap_share"] > 0.5:
            add("gridinspect-overlap-heavy", "error",
                "an element is %.0f%% covered by another"
                % (100 * st["max_overlap_share"]),
                "separate the overlapping elements",
                "measured")
        elif st["overlaps"]:
            add("gridinspect-overlaps", "warning",
                "%d overlapping pair(s): %s"
                % (len(st["overlaps"]),
                   [(o["a"], o["b"])
                    for o in st["overlaps"]]),
                "confirm the overlap is intended",
                "measured")
        if st["off_grid"]:
            add("gridinspect-off-grid", "warning",
                "off-grid element(s): %s (snap targets "
                "in the compile output)" % (st["off_grid"],),
                "snap to the grid or accept the offset",
                "measured")
        if st["crowded_cells"]:
            add("gridinspect-crowded", "warning",
                "crowded cell(s) with 3+ elements: %s"
                % (st["crowded_cells"],),
                "spread elements across cells", "measured")
        if st["unlabelled"]:
            add("gridinspect-unlabelled", "warning",
                "unlabelled element(s): %s"
                % (st["unlabelled"],),
                "label every element", "inspected")
        if st["coverage_share"] < 0.02:
            add("gridinspect-nearly-blank", "warning",
                "elements cover %.1f%% of the canvas"
                % (100 * st["coverage_share"]),
                "check the canvas is not blank",
                "measured")
        if complete:
            if rendered != proof:
                add("gridinspect-rendered-mismatch",
                    "error",
                    "rendered gridinspect differs from "
                    "gridinspect_compile output",
                    "ship gridinspect_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = bundle.get("status", "completed")
    if status not in GRIDINSPECT_STATUSES:
        add("gridinspect-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("gridinspect-output-failed", "error",
            "gridinspect marked failed",
            "re-inspect the canvas; do not ship",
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
                "code": "gridinspect-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "gridinspect-accept-unknown-code",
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
        raise ValueError("gridinspect bundle must be a dict")
    out = {"film": bundle.get("film"),
           "licence": bundle.get("licence"),
           "canvas": bundle.get("canvas"),
           "elements": bundle.get("elements")}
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


def gridinspect_plan(bundle):
    """Plan the grid-overlay inspection gate. ``bundle``
    is {"film": {"name"}, "licence": "contract-only",
    "canvas", "elements", "cell", "major_every",
    "patches", "rendered": <gridinspect_compile
    output>, "status", "accepted": [...]}. Ready needs
    zero errors AND completeness AND verification."""
    normalised = _normalise(bundle)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors, warnings = _counts(findings)
    normalised.update({
        "kind": "gridinspect", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "gridinspect_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "gridinspect_verified": verified,
        "facts": facts})
    return normalised


def gridinspect_check(plan):
    """Validate a :func:`gridinspect_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "gridinspect":
        raise ValueError("not a gridinspect_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors, warnings = _counts(findings)
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "gridinspect_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "gridinspect_verified": verified,
            "facts": facts,
            "coverage": gridinspect_coverage()}


def gridinspect_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(gridinspect_check,
                        gridinspect_text, plan)


def gridinspect_text(plan):
    """One-line summary + one line per finding."""
    result = gridinspect_check(plan)
    lines = ["gridinspect: %d error(s), %d warning(s), "
             "gridinspect_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["gridinspect_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for finding in result["findings"]:
        lines.append("[%s] %s"
                     % (finding["code"],
                        finding["message"]))
    return "\n".join(lines)


def gridinspect_coverage():
    """The six grid-inspection guarantees, all enforced,
    plus honest pipeline coverage: the element list is
    measured and the labelled overlay rendered PNG+SVG
    here; the vector-canvas host stays outside."""
    return {"total": len(GRIDINSPECT_GUARANTEES),
            "enforced": len(GRIDINSPECT_GUARANTEES),
            "guarantees": [g[0] for g in
                           GRIDINSPECT_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, contract-only licence"},
                {"stage": "gridded", "status": "covered",
                 "note": "labelled cells, major lines"},
                {"stage": "measured", "status": "covered",
                 "note": "deviation/overlap/occupancy"},
                {"stage": "patched", "status": "covered",
                 "note": "#id patches, unknown refused"},
                {"stage": "inspected", "status": "covered",
                 "note": "overlay PNG + SVG with ids"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, canvas, elements}
    فيُقاس هنا (mode: "measure")؛ بلا مخرج تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "gridinspect needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("canvas") \
                or not bundle.get("elements"):
            raise ValueError(
                "gridinspect needs rendered, or "
                "canvas+elements")
        bundle["rendered"] = gridinspect_compile(
            bundle["canvas"], bundle["elements"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = gridinspect_report(gridinspect_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة فحص اللوحة بشبكة مغطاة: اللوحة تُقسم "
        "خلايا مسمّاة (حروف أعمدة وأرقام صفوف وخطوط "
        "رئيسة) وكل عنصر يُقاس — خلاياه الممتدة "
        "وانحرافه عن الشبكة وهدف التصاقه والتراكبات "
        "والهوامش وخارج اللوحة والخلايا المزدحمة "
        "والفارغة — ورقع #id تُطبق على عناصر مسمّاة "
        "فقط والمجهول يُرفض، ورسم PNG وSVG بتراكب "
        "الشبكة ومعرّفات العناصر ليقرأه الوكيل قبل "
        "الشحن",
        "film{name}, licence, canvas, elements, cell?, "
        "major_every?, patches?, rendered? | "
        "canvas+elements, accepted?"),
}
