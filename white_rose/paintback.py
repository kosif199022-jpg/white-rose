"""بوابة لوحة رسم تُعيد الصورة (film.paintback).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``paintback`` في القلم الحي: كل استدعاء أداة
رسم يُعيد الصورة نفسها للوكيل، والاستدعاء التالي
يجب أن يؤكّد هاش الصورة المُعادة (``seen_sha``)
وإلا فهو خطوة عمياء، وهاش قديم يُرفض. ضربات فرشاة
بضغط لكل نقطة وملء ومرشحات وطبقات وتراجع تُرسم
فعليًا هنا؛ العرض الحي على localhost ومضيف MCP
يبقيان خارج الوردة. فكرة نموذج رسم مدروسة منها
(MIT حسب الإدراج كما دوّنها القلم؛ المضيف نفسه
غير مضمّن) — عقد فقط، لا مضيف ولا كود منسوخ أو
مطلوب، ولا يُدّعى أن شيئًا يُقدَّم (served).

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.cosprite`` يسجّل عمليات مشروع
سبرايت بمعكوسات، و``film.inklayer`` يدمج ضربات
متجهة إضافة-فقط؛ هذه وحدها ترسم لوحة طبقات
بأدوات فرشاة/ملء/مرشح وتعيد الصورة المركّبة
بعد كل استدعاء بسلسلة تأكيد seen_sha وعدّ خطوات
عمياء وتراجع يستعيد مكدّس الطبقات بالضبط.

- :func:`paintback_compile` تشغيل الأدوات وسجلها.
- :func:`paintback_png_bytes` ورقة اتصال بالصور
  المُعادة بعد كل استدعاء.
- البوابة ``paintback_plan/check/report/text/coverage``
  تحكم على الحزمة {film, licence, canvas, steps,
  live_view, rendered, status, accepted} بست
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف الرسم والعرض الحي يبقيان خارجًا؛
البوابة تحكم على اللوحة المرسومة وسجلها، لا
تُقدّم عرضًا حيًا بنفسها.
"""

import copy
import hashlib
import io
import json
import re

CAPABILITY = "film.paintback"

PAINTBACK_GUARANTEES = (
    ("declared", "film and licence declared; paint host "
     "and live view stay outside the Pen"),
    ("picture-back", "every tool call returns the "
     "composited picture: PNG sha, changed pixels, ink "
     "coverage and change bbox"),
    ("seen-before-next", "each step after the first "
     "acknowledges the previous returned picture sha; "
     "a stale sha refuses, a missing one is a blind step"),
    ("human-locked", "brush/fill/filter never write a "
     "human or locked layer"),
    ("undoable", "undo restores the exact previous layer "
     "stack; undo on an empty stack refuses"),
    ("live-local", "live view, when declared, is "
     "localhost only; nothing is claimed served"),
)
PAINTBACK_STATUSES = ("completed", "failed")
PAINTBACK_MAX_STEPS = 256
PAINTBACK_MAX_LAYERS = 16
PAINTBACK_MAX_POINTS = 4096
PAINTBACK_MAX_PIXELS = 65536
PAINTBACK_BLIND_WARN = 0.0
PAINTBACK_BLIND_MAX = 0.25
_TOOLS = ("brush", "fill", "filter", "add_layer", "undo")
_FILTERS = ("invert", "grayscale", "blur")


def _digest(obj):
    return hashlib.sha256(json.dumps(
        obj, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()


def _colour(value, where):
    if not isinstance(value, str) or not re.fullmatch(
            r"#[0-9A-Fa-f]{6}", value):
        raise ValueError(
            "%s colour must be #RRGGBB" % where)
    return tuple(int(value[i:i + 2], 16)
                 for i in (1, 3, 5))


def _is_num(value):
    return isinstance(value, (int, float)) \
        and not isinstance(value, bool)


def _normalise_canvas(raw):
    if not isinstance(raw, dict):
        raise ValueError("canvas must be a dict")
    width, height = raw.get("width"), raw.get("height")
    for value, label in ((width, "width"),
                         (height, "height")):
        if isinstance(value, bool) \
                or not isinstance(value, int) \
                or not 4 <= value <= 256:
            raise ValueError(
                "canvas %s must be int 4..256" % label)
    if width * height > PAINTBACK_MAX_PIXELS:
        raise ValueError("canvas over %d pixels"
                         % PAINTBACK_MAX_PIXELS)
    background = _colour(
        raw.get("background", "#FFFFFF"), "background")
    layers_raw = raw.get("layers")
    if not isinstance(layers_raw, list) \
            or not layers_raw \
            or len(layers_raw) > PAINTBACK_MAX_LAYERS:
        raise ValueError("layers must be 1..%d"
                         % PAINTBACK_MAX_LAYERS)
    layers, seen = [], set()
    for entry in layers_raw:
        if not isinstance(entry, dict):
            raise ValueError("layer must be a dict")
        name = str(entry.get("name") or "").strip()
        author = entry.get("author", "agent")
        opacity = entry.get("opacity", 1.0)
        if not name or name in seen:
            raise ValueError("layer names unique, non-empty")
        if author not in ("human", "agent"):
            raise ValueError("layer author human|agent")
        if not _is_num(opacity) \
                or not 0.0 < float(opacity) <= 1.0:
            raise ValueError("layer opacity 0..1")
        seen.add(name)
        layers.append({
            "name": name, "author": author,
            "locked": bool(entry.get("locked", False)),
            "opacity": float(opacity),
            "grid": [[None] * width
                     for _ in range(height)]})
    return {"width": width, "height": height,
            "background": background, "layers": layers}


def _composite(canvas):
    width, height = canvas["width"], canvas["height"]
    background = canvas["background"]
    out = [[background] * width for _ in range(height)]
    for layer in canvas["layers"]:
        opacity = layer["opacity"]
        for y in range(height):
            for x in range(width):
                cell = layer["grid"][y][x]
                if cell is None:
                    continue
                r, g, b, a = cell
                alpha = a * opacity
                base = out[y][x]
                out[y][x] = tuple(
                    round(c * alpha
                          + base[i] * (1 - alpha))
                    for i, c in enumerate((r, g, b)))
    return out


def _picture(canvas):
    comp = _composite(canvas)
    rows = [["#%02X%02X%02X" % px for px in row]
            for row in comp]
    return comp, _digest(rows)


def _writable_layer(canvas, name):
    for layer in canvas["layers"]:
        if layer["name"] == name:
            if layer["author"] == "human" \
                    or layer["locked"]:
                raise ValueError(
                    "layer %r is human/locked; the agent "
                    "never writes it" % name)
            return layer
    raise ValueError("unknown layer %r" % (name,))


def _stamp(layer, cx, cy, radius, colour, alpha,
           width, height):
    reach = int(radius)
    for y in range(max(0, cy - reach),
                   min(height, cy + reach + 1)):
        for x in range(max(0, cx - reach),
                       min(width, cx + reach + 1)):
            if (x - cx) ** 2 + (y - cy) ** 2 \
                    <= radius ** 2:
                old = layer["grid"][y][x]
                if old is None:
                    layer["grid"][y][x] = colour + (alpha,)
                else:
                    a = alpha + old[3] * (1 - alpha)
                    layer["grid"][y][x] = tuple(
                        round((colour[i] * alpha
                               + old[i] * old[3]
                               * (1 - alpha)) / a)
                        if a > 0 else old[i]
                        for i in range(3)) + (a,)


def _apply(canvas, step):
    tool = step.get("tool")
    width, height = canvas["width"], canvas["height"]
    if tool == "brush":
        layer = _writable_layer(canvas, step.get("layer"))
        colour = _colour(step.get("colour"), "brush")
        radius = step.get("radius", 1.0)
        if not _is_num(radius) \
                or not 0.0 <= float(radius) <= 8.0:
            raise ValueError("brush radius 0..8")
        points = step.get("points")
        if not isinstance(points, list) or not points \
                or len(points) > PAINTBACK_MAX_POINTS:
            raise ValueError("brush points 1..%d"
                             % PAINTBACK_MAX_POINTS)
        parsed = []
        for pt in points:
            if not isinstance(pt, (list, tuple)) \
                    or len(pt) not in (2, 3):
                raise ValueError(
                    "brush point [x, y, pressure?]")
            x, y = pt[0], pt[1]
            pressure = pt[2] if len(pt) == 3 else 1.0
            for value in (x, y):
                if not _is_num(value):
                    raise ValueError("brush point numeric")
            if not _is_num(pressure) \
                    or not 0.0 < float(pressure) <= 1.0:
                raise ValueError("pressure 0..1")
            parsed.append((float(x), float(y),
                           float(pressure)))
        for i in range(len(parsed)):
            x0, y0, p0 = parsed[i]
            x1, y1, p1 = parsed[min(i + 1,
                                    len(parsed) - 1)]
            steps = max(1, int(max(abs(x1 - x0),
                                   abs(y1 - y0)) * 2))
            for s in range(steps + 1):
                t = s / steps
                pressure = p0 + (p1 - p0) * t
                _stamp(layer,
                       round(x0 + (x1 - x0) * t),
                       round(y0 + (y1 - y0) * t),
                       float(radius)
                       * (0.4 + 0.6 * pressure),
                       colour, pressure, width, height)
    elif tool == "fill":
        layer = _writable_layer(canvas, step.get("layer"))
        colour = _colour(step.get("colour"), "fill")
        rect = step.get("rect")
        if not isinstance(rect, (list, tuple)) \
                or len(rect) != 4 or any(
                    isinstance(v, bool)
                    or not isinstance(v, int)
                    for v in rect):
            raise ValueError("fill rect [x, y, w, h] ints")
        x, y, rw, rh = rect
        if rw <= 0 or rh <= 0 or x < 0 or y < 0 \
                or x + rw > width or y + rh > height:
            raise ValueError("fill rect inside canvas")
        alpha = step.get("alpha", 1.0)
        if not _is_num(alpha) \
                or not 0.0 < float(alpha) <= 1.0:
            raise ValueError("fill alpha 0..1")
        for yy in range(y, y + rh):
            for xx in range(x, x + rw):
                layer["grid"][yy][xx] = \
                    colour + (float(alpha),)
    elif tool == "filter":
        layer = _writable_layer(canvas, step.get("layer"))
        kind = step.get("kind")
        if kind not in _FILTERS:
            raise ValueError("filter kind %s"
                             % "|".join(_FILTERS))
        grid = layer["grid"]
        if kind == "blur":
            src = copy.deepcopy(grid)
            for y in range(height):
                for x in range(width):
                    cells = [src[yy][xx]
                             for yy in range(
                                 max(0, y - 1),
                                 min(height, y + 2))
                             for xx in range(
                                 max(0, x - 1),
                                 min(width, x + 2))
                             if src[yy][xx] is not None]
                    if cells and grid[y][x] is not None:
                        grid[y][x] = tuple(
                            round(sum(c[i] for c in cells)
                                  / len(cells))
                            for i in range(3)) + (
                                grid[y][x][3],)
        else:
            for y in range(height):
                for x in range(width):
                    cell = grid[y][x]
                    if cell is None:
                        continue
                    if kind == "invert":
                        grid[y][x] = tuple(
                            255 - c for c in cell[:3]) \
                            + (cell[3],)
                    else:
                        grey = round(0.299 * cell[0]
                                     + 0.587 * cell[1]
                                     + 0.114 * cell[2])
                        grid[y][x] = (grey, grey, grey,
                                      cell[3])
    elif tool == "add_layer":
        name = str(step.get("name") or "").strip()
        if not name or any(l["name"] == name
                           for l in canvas["layers"]):
            raise ValueError("add_layer name unique")
        if len(canvas["layers"]) >= PAINTBACK_MAX_LAYERS:
            raise ValueError("layer budget %d"
                             % PAINTBACK_MAX_LAYERS)
        canvas["layers"].append({
            "name": name, "author": "agent",
            "locked": False, "opacity": 1.0,
            "grid": [[None] * width
                     for _ in range(height)]})
    else:
        raise ValueError("unknown tool %r" % (tool,))


def paintback_compile(canvas, steps, live_view=None):
    """Run paint tool calls; every call returns the
    picture. ``steps`` items carry tool/name plus
    ``seen_sha`` acknowledging the previous returned
    picture (missing = blind step, stale = refused).
    ``live_view`` is None or a localhost URL string."""
    if live_view is not None:
        host = str(live_view)
        if not (host.startswith("http://localhost")
                or host.startswith("http://127.0.0.1")):
            raise ValueError(
                "live view must be localhost only")
    if not isinstance(steps, list) or not steps \
            or len(steps) > PAINTBACK_MAX_STEPS:
        raise ValueError("steps 1..%d"
                         % PAINTBACK_MAX_STEPS)
    work = _normalise_canvas(canvas)
    comp, picture_sha = _picture(work)
    initial_sha = picture_sha
    journal, snapshots = [], []
    blind = seen = undo_count = noop = 0
    for index, step in enumerate(steps):
        if not isinstance(step, dict) \
                or step.get("tool") not in _TOOLS:
            raise ValueError("step %d tool must be %s"
                             % (index, "|".join(_TOOLS)))
        name = str(step.get("name") or "").strip()
        if not name:
            raise ValueError(
                "step %d needs a name" % index)
        seen_sha = step.get("seen_sha")
        if seen_sha is None:
            if index > 0:
                blind += 1
        elif seen_sha != picture_sha:
            raise ValueError(
                "step %d seen_sha is stale: the agent is "
                "painting from an old picture" % index)
        else:
            seen += 1
        before_comp = comp
        if step["tool"] == "undo":
            if not snapshots:
                raise ValueError(
                    "undo with an empty stack at step %d"
                    % index)
            work = snapshots.pop()
            undo_count += 1
        else:
            snapshots.append(copy.deepcopy(work))
            _apply(work, step)
        comp, picture_sha = _picture(work)
        changed = [(x, y)
                   for y in range(work["height"])
                   for x in range(work["width"])
                   if comp[y][x] != before_comp[y][x]]
        if not changed:
            noop += 1
        ink = sum(1 for row in comp for px in row
                  if px != work["background"])
        journal.append({
            "index": index, "tool": step["tool"],
            "name": name, "picture_sha256": picture_sha,
            "changed_pixels": len(changed),
            "change_bbox": (
                [min(c[0] for c in changed),
                 min(c[1] for c in changed),
                 max(c[0] for c in changed),
                 max(c[1] for c in changed)]
                if changed else None),
            "ink_coverage": round(
                ink / (work["width"] * work["height"]), 4),
            "seen_previous": seen_sha is not None})
    final_rows = [["#%02X%02X%02X" % px for px in row]
                  for row in comp]
    result = {
        "width": work["width"], "height": work["height"],
        "layer_names": [l["name"] for l in work["layers"]],
        "human_layer_count": sum(
            1 for l in work["layers"]
            if l["author"] == "human"),
        "step_count": len(steps), "journal": journal,
        "initial_picture_sha256": initial_sha,
        "final_picture_sha256": picture_sha,
        "final_pixels": final_rows,
        "blind_steps": blind, "seen_steps": seen,
        "blind_ratio": round(
            blind / max(1, len(steps) - 1), 4)
        if len(steps) > 1 else 0.0,
        "undo_count": undo_count, "noop_steps": noop,
        "live_view": live_view,
        "final_ink_coverage": journal[-1]["ink_coverage"],
    }
    result["sha256"] = _digest(
        {k: v for k, v in result.items()})
    return result


def paintback_png_bytes(canvas, steps, live_view=None):
    """Contact sheet: the returned picture after every
    tool call, left to right, with step captions."""
    from PIL import Image, ImageDraw

    req = paintback_compile(canvas, steps,
                            live_view=live_view)
    work = _normalise_canvas(canvas)
    frames = [_composite(work)]
    snapshots = []
    for step in steps:
        if step["tool"] == "undo":
            work = snapshots.pop()
        else:
            snapshots.append(copy.deepcopy(work))
            _apply(work, step)
        frames.append(_composite(work))
    width, height = req["width"], req["height"]
    scale = max(1, min(880 // max(1, width * len(frames)),
                       380 // max(1, height)))
    img = Image.new("RGB", (960, 540), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    for fi, frame in enumerate(frames):
        ox = 30 + fi * (width * scale + 10)
        for y in range(height):
            for x in range(width):
                draw.rectangle(
                    [ox + x * scale, 40 + y * scale,
                     ox + (x + 1) * scale - 1,
                     40 + (y + 1) * scale - 1],
                    fill=frame[y][x])
        label = "start" if fi == 0 else \
            "%d %s" % (fi, steps[fi - 1]["tool"])
        draw.text((ox, 48 + height * scale), label,
                  fill=(180, 180, 195))
    draw.text((30, 505),
              "paintback: %d steps, blind=%d, undo=%d, "
              "ink=%.2f sha %s"
              % (req["step_count"], req["blind_steps"],
                 req["undo_count"],
                 req["final_ink_coverage"],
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
        add("paintback-film-undeclared", "error",
            "film name not declared", "declare film {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("paintback-licence", "error",
            "licence %r is not the declared MIT"
            % (d.get("licence"),),
            "declare the model licence; the paint host "
            "stays outside")

    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = paintback_compile(
            d.get("canvas"), d.get("steps"),
            live_view=d.get("live_view"))
    except (ValueError, TypeError) as exc:
        add("paintback-invalid-input", "error", str(exc),
            "paint agent layers only, acknowledge each "
            "returned picture", "seen-before-next")
        proof = None

    if proof is not None:
        facts = {k: proof[k] for k in (
            "step_count", "blind_steps", "seen_steps",
            "blind_ratio", "undo_count", "noop_steps",
            "final_ink_coverage", "human_layer_count",
            "final_picture_sha256", "sha256")}
        if proof["blind_ratio"] > PAINTBACK_BLIND_MAX:
            add("paintback-blind-batch", "error",
                "%.0f%% of steps never saw the returned "
                "picture" % (proof["blind_ratio"] * 100),
                "look at each returned picture before the "
                "next tool call", "seen-before-next")
        elif proof["blind_steps"] > 0:
            add("paintback-blind-steps", "warning",
                "%d blind step(s) painted without seeing "
                "the previous picture"
                % proof["blind_steps"],
                "acknowledge seen_sha every step",
                "seen-before-next")
        if not proof["live_view"]:
            add("paintback-no-live-view", "warning",
                "no live localhost view; the human cannot "
                "watch the canvas",
                "declare the localhost live view or "
                "review the journal", "live-local")
        if proof["noop_steps"] > proof["step_count"] // 2:
            add("paintback-mostly-noop", "warning",
                "%d of %d steps changed nothing"
                % (proof["noop_steps"],
                   proof["step_count"]),
                "the returned pictures show no progress",
                "picture-back")
        if proof["final_ink_coverage"] < 0.01:
            add("paintback-blank-canvas", "warning",
                "final picture is %.1f%% ink"
                % (proof["final_ink_coverage"] * 100),
                "the returned picture is nearly blank",
                "picture-back")
        if complete:
            if rendered != proof:
                add("paintback-rendered-mismatch", "error",
                    "rendered journal differs from "
                    "paintback_compile output",
                    "ship paintback_compile(...) verbatim",
                    "picture-back")
            else:
                verified = True

    status = d.get("status", "completed")
    if status not in PAINTBACK_STATUSES:
        add("paintback-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "undoable")
    elif status == "failed":
        add("paintback-output-failed", "error",
            "paint session marked failed",
            "undo to a good picture; do not ship",
            "undoable")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    final = []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            final.append({
                "code": "paintback-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "paintback-accept-unknown-code",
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
        raise ValueError("paintback bundle must be a dict")
    return {"film": d.get("film"),
            "licence": d.get("licence"),
            "canvas": d.get("canvas"),
            "steps": d.get("steps"),
            "live_view": d.get("live_view"),
            "rendered": d.get("rendered"),
            "status": d.get("status", "completed"),
            "accepted": d.get("accepted") or []}


def paintback_plan(d):
    """Plan the picture-back paint gate. ``d`` is
    {"film": {"name"}, "licence", "canvas", "steps",
    "live_view", "rendered": <paintback_compile output>,
    "status", "accepted": [...]}. Ready needs zero errors
    AND completeness AND verification."""
    normalised = _normalise(d)
    findings, waived, complete, verified, facts = \
        _evaluate(normalised)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    normalised.update({
        "kind": "paintback", "findings": findings,
        "errors": errors, "warnings": warnings,
        "ok": errors == 0, "waived": waived,
        "paintback_ready": errors == 0 and complete
        and verified,
        "complete": complete,
        "paintback_verified": verified,
        "facts": facts})
    return normalised


def paintback_check(plan):
    """Validate a :func:`paintback_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "paintback":
        raise ValueError("not a paintback_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "paintback_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "paintback_verified": verified,
            "facts": facts,
            "coverage": paintback_coverage()}


def paintback_report(plan):
    """Gate result + per-code counts for one job."""
    result = paintback_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = paintback_text(plan)
    return result


def paintback_text(plan):
    """One-line summary + one line per finding."""
    result = paintback_check(plan)
    lines = ["paintback: %d error(s), %d warning(s), "
             "paintback_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["paintback_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


def paintback_coverage():
    """The six paintback guarantees, all enforced, plus
    honest pipeline coverage: the Pen rasterises brush/
    fill/filter/layer/undo itself and returns the picture
    after every call; the paint host and live view stay
    outside and nothing is claimed served."""
    return {"total": len(PAINTBACK_GUARANTEES),
            "enforced": len(PAINTBACK_GUARANTEES),
            "guarantees": [g[0] for g in PAINTBACK_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "film, licence"},
                {"stage": "picture-back",
                 "status": "covered",
                 "note": "PNG sha + changed + coverage"},
                {"stage": "seen-before-next",
                 "status": "covered",
                 "note": "seen_sha chain, blind counted"},
                {"stage": "human-locked",
                 "status": "covered",
                 "note": "human/locked refuse writes"},
                {"stage": "undoable", "status": "covered",
                 "note": "exact layer-stack restore"},
                {"stage": "live-local",
                 "status": "covered",
                 "note": "localhost only"}]}


def _handler(payload):
    """حزمة كاملة، أو {film, licence, canvas, steps,
    ...} فيُرسم هنا (mode: "measure")؛ بلا مخرج وبلا
    خطوات تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("paintback needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("canvas") \
                or not bundle.get("steps"):
            raise ValueError(
                "paintback needs rendered, or canvas + "
                "steps")
        bundle["rendered"] = paintback_compile(
            bundle["canvas"], bundle["steps"],
            live_view=bundle.get("live_view"))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = paintback_report(paintback_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة لوحة رسم تُعيد الصورة: كل استدعاء أداة "
        "فرشاة بضغط أو ملء أو مرشح أو طبقة أو تراجع "
        "يُعيد الصورة المركّبة بهاش وبكسلات متغيرة "
        "وتغطية حبر، والخطوة التالية تؤكّد seen_sha "
        "وإلا فهي عمياء وطبقات الإنسان والمقفلة لا "
        "تُكتب والعرض الحي localhost فقط — تحكم على "
        "جلسة الرسم قبل الشحن",
        "film{name}, licence, canvas{width,height,"
        "background,layers}, steps[], live_view?, "
        "rendered? | canvas + steps, accepted?"),
}
