"""بوابة عقد تقسيم رسمة واحدة إلى طبقات
(film.layerforge).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``layerforge`` في القلم الحي (run 128،
189c754..0dfb88f): رسمة واحدة مقسّمة سلفًا إلى
طبقات معلنة (دور، ترتيب z، صندوق محيط، محور
دوران، أب، ثقة تقسيم، حجب وترميم، وروابط
معاملات) مع معاملات تجهيز ووضعيات معلنة تُجمَّع
هنا محليًا إلى مكدّس الطبقات الذي يجب أن يلتزمه
مضيف تحويل الرسمة إلى Live2D: الأدوار المطلوبة،
سلامة سلسلة الآباء، تغطية اللوحة باتحاد
المستطيلات الدقيق، تناظر العينين وتوسيط الفم،
وكل وضعية مقيّمة إلى تحويلات لكل طبقة عبر سلسلة
الأب مع قصّ القيم خارج المدى وتسميتها. نموذج
pengx17/live2d-forge مدروس منها (MIT حسب القائمة
فقط، غير موثقة كما دوّن القلم؛ المضيف نفسه غير
مضمّن) — عقد فقط، لا مضيف ولا كود منسوخ، ولا
يُدّعى أن تقسيم طبقات أو ترميمًا أو تشويه شبكة
حقيقيًا نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـlayerforge في الوردة):
``film.vecavatar`` تجهيز معلن وخط كلام/إيماء
يُجمَّع إلى حالة أفاتار لكل إطار؛ لا شيء قبلها
جمّع تقسيم رسمة واحدة إلى طبقات بأدوار وروابط
ووضعيات وتغطية دقيقة وتناظر مقاس.

- :func:`layerforge_compile` تجميع المكدّس
  والوضعيات وقياسه.
- :func:`layerforge_at` تحويلات وضعية مستوفاة
  عند زمن.
- :func:`layerforge_png_bytes` ورقة اتصال PNG.
- :func:`layerforge_svg_text` مكدّس الطبقات SVG.
- :func:`layerforge_chapters_text` فصول الطبقات.
- :func:`layerforge_manifest_text` بيان التجميع.
- البوابة ``layerforge_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, layers, canvas, duration_s, captions,
  parameters, poses, min_confidence,
  max_binding_px, rendered, status, accepted}
  بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف pengx17/live2d-forge (رخصة غير
موثقة، عقد فقط) ونماذج تقسيم الطبقات والترميم
وتشويه الشبكة وتركيب الكلام وكتابة ملفات المضيف
يبقون خارجًا؛ البوابة تجمّع وتقيس وتحكم هنا
محليًا.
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

CAPABILITY = "film.layerforge"

LAYERFORGE_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(pengx17/live2d-forge MIT per listing only, "
     "unverified; host stays outside, no code copied)"),
    ("layered", "one drawing split into declared layers "
     "with role, z-order, bbox, pivot and parent; "
     "required roles present, stack ordered"),
    ("bound", "rig parameters declared with range and "
     "default; every layer binding names a declared "
     "parameter and stays within sane magnitude"),
    ("posed", "declared poses evaluated through the "
     "parent chain into per-layer transforms; "
     "out-of-range pose values clamped and named"),
    ("covered", "canvas coverage by exact rectangle "
     "union, eye symmetry and mouth centring "
     "measured; occluded layers need inpaint"),
    ("captioned", "caption coverage of the timeline "
     "and reading speed measured; captions under "
     "half the timeline block"),
    ("rendered", "contact sheet, SVG layer stack, "
     "chapters and manifest compiled deterministically "
     "and hashed; tampered blocks"),
)
LAYERFORGE_STATUSES = ("completed", "failed")
LAYERFORGE_MAX_ITEMS = 65536
LAYERFORGE_ROLES = (
    "hair_back", "body", "neck", "face", "ear_left",
    "ear_right", "eye_left", "eye_right", "brow_left",
    "brow_right", "nose", "mouth", "hair_front",
    "accessory", "clothing", "arm_left", "arm_right")
LAYERFORGE_REQUIRED = ("body", "face", "eye_left",
                       "eye_right", "mouth", "hair_front")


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


def _item_id(item, kind):
    if not isinstance(item, dict):
        raise ValueError("%s must be a dict" % kind)
    wid = str(item.get("id") or "").strip()
    if not wid:
        raise ValueError("%s needs id" % kind)
    return wid


def _dup_ids(rows):
    counts = {}
    for row in rows:
        counts[row["id"]] = counts.get(row["id"], 0) + 1
    return sorted(k for k, v in counts.items() if v > 1)


def _caption_rows(captions, duration):
    rows, spans, fast = [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"), "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start or start < 0:
            raise ValueError(
                "caption needs 0 <= start < end")
        text = str(item.get("text") or "").strip()
        wps = len(text.split()) / (end - start)
        rows.append({"start_s": round(start, 6),
                     "end_s": round(end, 6), "text": text,
                     "words_per_s": round(wps, 6)})
        spans.append((max(0.0, start), min(duration, end)))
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


def _parameter_rows(parameters):
    rows, by_id = [], {}
    for item in parameters or []:
        pid = _item_id(item, "parameter")
        lo = _num(item.get("min"), "parameter min")
        hi = _num(item.get("max"), "parameter max")
        default = _num(item.get("default", lo),
                       "parameter default")
        if hi <= lo or not lo <= default <= hi:
            raise ValueError(
                "parameter needs min < max, default inside")
        row = {"id": pid,
               "label": str(item.get("label") or "").strip(),
               "min": round(lo, 6), "max": round(hi, 6),
               "default": round(default, 6)}
        rows.append(row)
        by_id.setdefault(pid, row)
    return rows, by_id


def _layer_rows(layers, canvas_w, canvas_h,
                param_by_id, max_bind):
    rows = []
    unknown_roles, unknown_params = set(), set()
    large_bindings = []
    for item in layers or []:
        lid = _item_id(item, "layer")
        role = str(item.get("role") or "").strip().lower()
        if role not in LAYERFORGE_ROLES:
            unknown_roles.add(role or "(empty)")
        z = item.get("z")
        if not isinstance(z, int) or isinstance(z, bool):
            raise ValueError("layer z must be an int")
        bbox = item.get("bbox")
        if not isinstance(bbox, (list, tuple)) \
                or len(bbox) != 4:
            raise ValueError("layer bbox [x, y, w, h]")
        bx, by, bw, bh = (_num(v, "bbox") for v in bbox)
        if bw <= 0 or bh <= 0:
            raise ValueError("layer bbox w/h > 0")
        pivot = item.get("pivot")
        if pivot is None:
            px, py = bx + bw / 2.0, by + bh / 2.0
        elif isinstance(pivot, (list, tuple)) \
                and len(pivot) == 2:
            px = _num(pivot[0], "pivot x")
            py = _num(pivot[1], "pivot y")
        else:
            raise ValueError("layer pivot [x, y]")
        conf = _num(item.get("confidence", 1.0),
                    "confidence")
        if not 0 <= conf <= 1:
            raise ValueError("confidence 0..1")
        bindings_in = item.get("bindings") or {}
        if not isinstance(bindings_in, dict):
            raise ValueError("bindings must be a dict")
        bindings = {}
        for pid, vec in sorted(bindings_in.items()):
            if pid not in param_by_id:
                unknown_params.add(str(pid))
            if not isinstance(vec, (list, tuple)) \
                    or len(vec) != 3:
                raise ValueError(
                    "binding [dx, dy, rot_deg] per parameter")
            dx, dy, rot = (_num(v, "binding") for v in vec)
            bindings[str(pid)] = [round(dx, 6),
                                  round(dy, 6),
                                  round(rot, 6)]
            if abs(dx) > max_bind or abs(dy) > max_bind \
                    or abs(rot) > 30.0:
                large_bindings.append("%s:%s" % (lid, pid))
        parent = item.get("parent")
        parent = str(parent).strip() if parent else None
        rows.append({
            "id": lid,
            "label": str(item.get("label") or "").strip(),
            "role": role, "z": z,
            "bbox": [round(bx, 6), round(by, 6),
                     round(bw, 6), round(bh, 6)],
            "pivot": [round(px, 6), round(py, 6)],
            "parent": parent,
            "confidence": round(conf, 6),
            "occluded": bool(item.get("occluded")),
            "inpaint": bool(item.get("inpaint")),
            "bindings": bindings,
            "area": round(bw * bh, 6),
            "centre": [round(bx + bw / 2.0, 6),
                       round(by + bh / 2.0, 6)],
            "outside": bool(bx < 0 or by < 0
                            or bx + bw > canvas_w
                            or by + bh > canvas_h),
            "pivot_outside": bool(
                not bx <= px <= bx + bw
                or not by <= py <= by + bh)})
    return rows, unknown_roles, unknown_params, \
        large_bindings


def _union_area(rows, canvas_w, canvas_h):
    """Exact rectangle-union area, coordinate-compressed."""
    xs = sorted({0.0, float(canvas_w)} | {
        max(0.0, min(float(canvas_w), v))
        for r in rows
        for v in (r["bbox"][0], r["bbox"][0] + r["bbox"][2])})
    ys = sorted({0.0, float(canvas_h)} | {
        max(0.0, min(float(canvas_h), v))
        for r in rows
        for v in (r["bbox"][1], r["bbox"][1] + r["bbox"][3])})
    area = 0.0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx = (xs[i] + xs[i + 1]) / 2.0
            cy = (ys[j] + ys[j + 1]) / 2.0
            if any(r["bbox"][0] <= cx
                   <= r["bbox"][0] + r["bbox"][2]
                   and r["bbox"][1] <= cy
                   <= r["bbox"][1] + r["bbox"][3]
                   for r in rows):
                area += (xs[i + 1] - xs[i]) \
                    * (ys[j + 1] - ys[j])
    return area


def _pose_transforms(rows, by_id, param_by_id, values):
    """Per-layer transforms for one parameter pose,
    resolved down the parent chain."""
    local = {}
    for row in rows:
        dx = dy = rot = 0.0
        for pid, vec in row["bindings"].items():
            param = param_by_id.get(pid)
            if param is None:
                continue
            frac = (values.get(pid, param["default"])
                    - param["default"]) \
                / (param["max"] - param["min"])
            dx += vec[0] * frac
            dy += vec[1] * frac
            rot += vec[2] * frac
        local[row["id"]] = (dx, dy, rot)
    out = []
    for row in sorted(rows, key=lambda r: (r["z"], r["id"])):
        dx, dy, rot = local[row["id"]]
        seen, cur = {row["id"]}, row["parent"]
        while cur and cur in local and cur not in seen:
            seen.add(cur)
            pdx, pdy, prot = local[cur]
            dx, dy, rot = dx + pdx, dy + pdy, rot + prot
            cur = by_id[cur]["parent"]
        out.append({
            "id": row["id"], "role": row["role"],
            "z": row["z"],
            "dx": round(dx, 6), "dy": round(dy, 6),
            "rot_deg": round(rot, 6),
            "pivot_moved": [
                round(row["pivot"][0] + dx, 6),
                round(row["pivot"][1] + dy, 6)]})
    return out


def _pose_rows(poses, rows, by_id, param_by_id,
               duration, unknown_params):
    pose_rows, clamped = [], []
    for item in poses or []:
        pid = _item_id(item, "pose")
        at_s = _num(item.get("at_s", 0.0), "pose at_s")
        values_in = item.get("values") or {}
        if not isinstance(values_in, dict):
            raise ValueError("pose values must be a dict")
        values = {}
        for name, raw in sorted(values_in.items()):
            value = _num(raw, "pose value")
            param = param_by_id.get(str(name))
            if param is None:
                unknown_params.add(str(name))
                values[str(name)] = round(value, 6)
                continue
            held = max(param["min"],
                       min(param["max"], value))
            if held != value:
                clamped.append("%s:%s" % (pid, name))
            values[str(name)] = round(held, 6)
        pose_rows.append({
            "id": pid,
            "label": str(item.get("label") or "").strip(),
            "at_s": round(at_s, 6), "values": values,
            "outside": bool(at_s < 0 or at_s > duration),
            "transforms": _pose_transforms(
                rows, by_id, param_by_id, values)})
    return pose_rows, clamped


def layerforge_compile(title, layers, canvas, duration_s,
                       captions=None, parameters=None,
                       poses=None, min_confidence=0.7,
                       max_binding_px=120.0):
    """Compile a one-drawing layered-rig contract:
    declared layers, rig parameters and poses into
    the stack a drawing-to-live2d host must honour.
    Structural problems raise."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("layerforge title required")
    duration = _num(duration_s, "duration_s")
    min_conf = _num(min_confidence, "min_confidence")
    max_bind = _num(max_binding_px, "max_binding_px")
    if duration <= 0 or not 0 <= min_conf <= 1 \
            or max_bind <= 0:
        raise ValueError("duration/caps out of range")
    if not isinstance(canvas, dict):
        raise ValueError("canvas must be a dict")
    canvas_w = canvas.get("width")
    canvas_h = canvas.get("height")
    for name, value in (("width", canvas_w),
                        ("height", canvas_h)):
        if not isinstance(value, int) \
                or isinstance(value, bool) \
                or not 16 <= value <= 16384:
            raise ValueError("canvas %s 16..16384 int" % name)
    for name, value in (("layers", layers),
                        ("captions", captions),
                        ("parameters", parameters),
                        ("poses", poses)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > LAYERFORGE_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)

    param_rows, param_by_id = _parameter_rows(parameters)
    layer_rows, unknown_roles, unknown_params, \
        large_bindings = _layer_rows(
            layers, canvas_w, canvas_h, param_by_id,
            max_bind)
    layer_by_id = {}
    for row in layer_rows:
        layer_by_id.setdefault(row["id"], row)
    unknown_parents = sorted({
        r["parent"] for r in layer_rows
        if r["parent"] and r["parent"] not in layer_by_id})
    cycles = []
    for row in layer_rows:
        seen, cur = [], row["id"]
        while cur and cur in layer_by_id:
            if cur in seen:
                cycles.append(row["id"])
                break
            seen.append(cur)
            cur = layer_by_id[cur]["parent"]
    z_counts = {}
    for row in layer_rows:
        z_counts[row["z"]] = z_counts.get(row["z"], 0) + 1
    duplicate_z = sorted(z for z, c in z_counts.items()
                         if c > 1)
    roles_present = sorted({r["role"] for r in layer_rows})
    missing_roles = [r for r in LAYERFORGE_REQUIRED
                     if r not in roles_present]
    union_area = _union_area(layer_rows, canvas_w, canvas_h)

    def _first(role):
        return next((r for r in layer_rows
                     if r["role"] == role), None)

    face, eye_l = _first("face"), _first("eye_left")
    eye_r, mouth = _first("eye_right"), _first("mouth")
    symmetry_error = eye_area_ratio = None
    if face and eye_l and eye_r:
        symmetry_error = round(abs(
            (eye_l["centre"][0] + eye_r["centre"][0]) / 2.0
            - face["centre"][0]), 6)
        eye_area_ratio = round(
            min(eye_l["area"], eye_r["area"])
            / max(eye_l["area"], eye_r["area"]), 6)
    mouth_offset = None
    if face and mouth:
        mouth_offset = round(abs(
            mouth["centre"][0] - face["centre"][0]), 6)

    pose_rows, clamped = _pose_rows(
        poses, layer_rows, layer_by_id, param_by_id,
        duration, unknown_params)
    caption_rows, covered, fast = _caption_rows(
        captions, duration)
    used_params = {pid for r in layer_rows
                   for pid in r["bindings"]}
    out = {
        "title": title,
        "canvas": {"width": canvas_w, "height": canvas_h},
        "duration_s": round(duration, 6),
        "min_confidence": round(min_conf, 6),
        "max_binding_px": round(max_bind, 6),
        "layers": sorted(layer_rows,
                         key=lambda r: (r["z"], r["id"])),
        "parameters": param_rows, "poses": pose_rows,
        "captions": caption_rows,
        "stats": {
            "layers": len(layer_rows),
            "parameters": len(param_rows),
            "poses": len(pose_rows),
            "roles": roles_present,
            "missing_roles": missing_roles,
            "unknown_roles": sorted(unknown_roles),
            "duplicate_layers": _dup_ids(layer_rows),
            "duplicate_parameters": _dup_ids(param_rows),
            "duplicate_poses": _dup_ids(pose_rows),
            "duplicate_z": duplicate_z,
            "outside": [r["id"] for r in layer_rows
                        if r["outside"]],
            "pivot_outside": [r["id"] for r in layer_rows
                              if r["pivot_outside"]],
            "unknown_parents": unknown_parents,
            "parent_cycles": sorted(set(cycles)),
            "unknown_parameters": sorted(unknown_params),
            "unused_parameters": sorted(
                set(param_by_id) - used_params),
            "unbound": [r["id"] for r in layer_rows
                        if not r["bindings"]
                        and not r["parent"]],
            "low_confidence": [
                r["id"] for r in layer_rows
                if r["confidence"] < min_conf],
            "min_confidence_seen": min(
                (r["confidence"] for r in layer_rows),
                default=0.0),
            "occluded_no_inpaint": [
                r["id"] for r in layer_rows
                if r["occluded"] and not r["inpaint"]],
            "inpaint_layers": [r["id"] for r in layer_rows
                               if r["inpaint"]],
            "large_bindings": large_bindings,
            "clamped": clamped,
            "pose_outside": [r["id"] for r in pose_rows
                             if r["outside"]],
            "canvas_coverage": round(
                union_area / (canvas_w * canvas_h), 6),
            "union_area": round(union_area, 6),
            "symmetry_error_px": symmetry_error,
            "eye_area_ratio": eye_area_ratio,
            "mouth_offset_px": mouth_offset,
            "unlabelled": [r["id"] for r in layer_rows
                           if not r["label"]],
            "caption_coverage": round(covered / duration, 6),
            "fast_captions": fast,
            "poses_out_of_order": sum(
                1 for a, b in zip(pose_rows, pose_rows[1:])
                if b["at_s"] < a["at_s"]),
            "duplicate_pose_times": (
                len(pose_rows)
                - len({r["at_s"] for r in pose_rows})),
            "no_layers": not layer_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def layerforge_at(title, layers, canvas, duration_s,
                  time_s, **kwargs):
    """Interpolated pose transforms at one time;
    out-of-range refused. Pose values lerp between
    the bracketing declared poses (defaults outside
    the pose span), then the parent chain resolves."""
    req = layerforge_compile(title, layers, canvas,
                             duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    poses = sorted(req["poses"], key=lambda r: r["at_s"])
    defaults = {p["id"]: p["default"]
                for p in req["parameters"]}
    if not poses:
        values, blend = dict(defaults), "default"
    elif t <= poses[0]["at_s"]:
        values = dict(defaults, **poses[0]["values"])
        blend = poses[0]["id"]
    elif t >= poses[-1]["at_s"]:
        values = dict(defaults, **poses[-1]["values"])
        blend = poses[-1]["id"]
    else:
        values, blend = dict(defaults), ""
        for a, b in zip(poses, poses[1:]):
            if a["at_s"] <= t <= b["at_s"]:
                span = b["at_s"] - a["at_s"]
                frac = 0.0 if span <= 0 \
                    else (t - a["at_s"]) / span
                for pid in defaults:
                    va = a["values"].get(pid, defaults[pid])
                    vb = b["values"].get(pid, defaults[pid])
                    values[pid] = round(
                        va + (vb - va) * frac, 6)
                blend = "%s->%s" % (a["id"], b["id"])
                break
    # Re-evaluate through the compiler's own pose path
    # so at() can never drift from compile().
    probe = layerforge_compile(
        title, layers, canvas, duration_s,
        captions=kwargs.get("captions"),
        parameters=kwargs.get("parameters"),
        poses=[{"id": "probe", "label": "probe",
                "at_s": t, "values": values}],
        min_confidence=kwargs.get("min_confidence", 0.7),
        max_binding_px=kwargs.get("max_binding_px", 120.0))
    return {"t": round(t, 6), "blend": blend,
            "values": values,
            "transforms": probe["poses"][0]["transforms"]}


def layerforge_chapters_text(title, layers, canvas,
                             duration_s, **kwargs):
    """One chapter line per layer, back to front."""
    req = layerforge_compile(title, layers, canvas,
                             duration_s, **kwargs)
    rows = []
    for layer in req["layers"]:
        rows.append(
            "layer z%d %s %s bbox %s pivot %s parent %s "
            "conf %.2f bindings %s"
            % (layer["z"], layer["id"], layer["role"],
               layer["bbox"], layer["pivot"],
               layer["parent"] or "-",
               layer["confidence"],
               ",".join(sorted(layer["bindings"])) or "-"))
    return "\n".join(rows) + ("\n" if rows else "")


def layerforge_manifest_text(title, layers, canvas,
                             duration_s, **kwargs):
    """Layer/parameter/pose manifest."""
    req = layerforge_compile(title, layers, canvas,
                             duration_s, **kwargs)
    st = req["stats"]
    rows = ["# layerforge %s canvas %dx%d %.3fs %d layers "
            "%d parameters %d poses coverage %.0f%% "
            "captions %.0f%% sha %s"
            % (req["title"], req["canvas"]["width"],
               req["canvas"]["height"], req["duration_s"],
               st["layers"], st["parameters"], st["poses"],
               100 * st["canvas_coverage"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for layer in req["layers"]:
        rows.append(
            "layer %s z%d %s bbox %s parent %s conf %.2f%s"
            % (layer["id"], layer["z"], layer["role"],
               layer["bbox"], layer["parent"] or "-",
               layer["confidence"],
               " inpaint" if layer["inpaint"] else ""))
    for param in req["parameters"]:
        rows.append("parameter %s %.3g..%.3g default %.3g"
                    % (param["id"], param["min"],
                       param["max"], param["default"]))
    for pose in req["poses"]:
        rows.append("pose %s at %.3fs values %s"
                    % (pose["id"], pose["at_s"],
                       pose["values"]))
    rows.append("missing %s symmetry %spx mouth %spx "
                "clamped %s"
                % (st["missing_roles"] or "none",
                   st["symmetry_error_px"],
                   st["mouth_offset_px"],
                   st["clamped"] or "none"))
    return "\n".join(rows) + "\n"


def layerforge_png_bytes(title, layers, canvas,
                         duration_s, **kwargs):
    """Contact sheet: layer bboxes, pivots, stack."""
    from PIL import Image, ImageDraw
    req = layerforge_compile(title, layers, canvas,
                             duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "layerforge %s: %d layers %d parameters "
              "%d poses coverage %.0f%%"
              % (req["title"], st["layers"],
                 st["parameters"], st["poses"],
                 100 * st["canvas_coverage"]),
              fill=(240, 240, 245))
    cw = max(req["canvas"]["width"], 1)
    ch = max(req["canvas"]["height"], 1)
    scale = min(520.0 / cw, 520.0 / ch)
    ox, oy = 40, 60
    draw.rectangle([ox, oy, ox + cw * scale,
                    oy + ch * scale],
                   outline=(120, 120, 140), width=2)
    colours = [(95, 209, 201), (150, 190, 255),
               (240, 200, 120), (200, 120, 220),
               (120, 220, 140), (240, 140, 140),
               (240, 240, 160), (160, 220, 240)]
    for idx, layer in enumerate(req["layers"]):
        colour = colours[idx % len(colours)]
        bx, by, bw, bh = layer["bbox"]
        draw.rectangle(
            [ox + bx * scale, oy + by * scale,
             ox + (bx + bw) * scale,
             oy + (by + bh) * scale],
            outline=colour, width=2)
        px, py = layer["pivot"]
        cx, cy = ox + px * scale, oy + py * scale
        draw.line([cx - 6, cy, cx + 6, cy], fill=colour)
        draw.line([cx, cy - 6, cx, cy + 6], fill=colour)
        draw.text((600, 60 + idx * 26),
                  "z%d %s %s conf %.2f"
                  % (layer["z"], layer["id"], layer["role"],
                     layer["confidence"]),
                  fill=colour)
    notes = [
        "roles %s" % ",".join(st["roles"]),
        "missing %s symmetry %spx eye ratio %s "
        "mouth offset %spx"
        % (st["missing_roles"] or "none",
           st["symmetry_error_px"], st["eye_area_ratio"],
           st["mouth_offset_px"]),
        "inpaint %s clamped %s captions %.0f%%"
        % (st["inpaint_layers"] or "none",
           st["clamped"] or "none",
           100 * st["caption_coverage"]),
        "boxes = layer bboxes back-to-front, "
        "cross = pivot",
        "layerforge sha %s" % req["sha256"][:16]]
    y = 60 + max(len(req["layers"]), 1) * 26 + 18
    for note in notes:
        draw.text((600, y), note[:62],
                  fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def layerforge_svg_text(title, layers, canvas,
                        duration_s, **kwargs):
    """Layer stack as SVG rects with pivots."""
    req = layerforge_compile(title, layers, canvas,
                             duration_s, **kwargs)
    st = req["stats"]
    cw, ch = req["canvas"]["width"], req["canvas"]["height"]
    scale = min(1020.0 / max(cw, 1), 320.0 / max(ch, 1))
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="1100" height="420">',
             '<rect width="1100" height="420" '
             'fill="#181820"/>',
             '<text x="40" y="30" fill="#f0f0f5" '
             'font-size="16">layerforge %s: %d layers, '
             'coverage %.0f%%</text>'
             % (req["title"], st["layers"],
                100 * st["canvas_coverage"])]
    for layer in req["layers"]:
        bx, by, bw, bh = layer["bbox"]
        px, py = layer["pivot"]
        parts.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" '
            'height="%.1f" fill="none" stroke="#5fd1c9"/>'
            '<circle cx="%.1f" cy="%.1f" r="3" '
            'fill="#f0c878"/>'
            '<text x="%.1f" y="%.1f" fill="#b4f0e6" '
            'font-size="11">z%d %s</text>'
            % (40 + bx * scale, 50 + by * scale,
               bw * scale, bh * scale,
               40 + px * scale, 50 + py * scale,
               44 + bx * scale, 64 + by * scale,
               layer["z"], layer["id"]))
    parts.append(
        '<text x="40" y="395" fill="#b4b4c3" '
        'font-size="13">layerforge %s: missing %s, '
        'symmetry %spx, captions %.0f%%</text>'
        % (req["title"], st["missing_roles"] or "none",
           st["symmetry_error_px"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "parameters": d.get("parameters"),
            "poses": d.get("poses"),
            "min_confidence": d.get("min_confidence", 0.7),
            "max_binding_px": d.get("max_binding_px", 120.0)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("layerforge-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("layerforge-licence", "error",
            "licence %r is not contract-only "
            "(pengx17/live2d-forge MIT per listing "
            "only, unverified; host outside, "
            "no code copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = layerforge_compile(
            d.get("title"), d.get("layers"),
            d.get("canvas"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("layerforge-invalid-input", "error", str(exc),
            "declare layers the compiler can hold",
            "layered")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"layers": st["layers"],
                 "parameters": st["parameters"],
                 "poses": st["poses"],
                 "canvas_coverage": st["canvas_coverage"],
                 "sha256": proof["sha256"]}
        if st["no_layers"]:
            add("layerforge-no-layers", "error",
                "no layers declared",
                "split the drawing into layers", "layered")
        if st["duplicate_layers"] \
                or st["duplicate_parameters"] \
                or st["duplicate_poses"]:
            add("layerforge-duplicate-id", "error",
                "duplicate id(s) layers %s parameters %s "
                "poses %s" % (st["duplicate_layers"],
                              st["duplicate_parameters"],
                              st["duplicate_poses"]),
                "one id per layer/parameter/pose",
                "layered")
        if st["missing_roles"]:
            add("layerforge-missing-role", "error",
                "required role(s) missing %s"
                % (st["missing_roles"],),
                "declare body/face/eyes/mouth/hair_front",
                "layered")
        if st["unknown_roles"]:
            add("layerforge-unknown-role", "error",
                "unknown role(s) %s" % (st["unknown_roles"],),
                "use a declared layer role", "layered")
        if st["outside"] or st["pose_outside"]:
            add("layerforge-outside", "error",
                "layer(s) %s outside the canvas, pose(s) "
                "%s outside the timeline"
                % (st["outside"], st["pose_outside"]),
                "keep layers/poses inside", "layered")
        if st["unknown_parents"]:
            add("layerforge-unknown-parent", "error",
                "unknown parent layer(s) %s"
                % (st["unknown_parents"],),
                "parent must name a declared layer",
                "layered")
        if st["parent_cycles"]:
            add("layerforge-parent-cycle", "error",
                "parent cycle through layer(s) %s"
                % (st["parent_cycles"],),
                "break the parent cycle", "layered")
        if st["unknown_parameters"]:
            add("layerforge-unknown-parameter", "error",
                "unknown parameter(s) %s"
                % (st["unknown_parameters"],),
                "declare every bound/posed parameter",
                "bound")
        if st["occluded_no_inpaint"]:
            add("layerforge-occluded-no-inpaint", "error",
                "occluded layer(s) %s without inpaint"
                % (st["occluded_no_inpaint"],),
                "inpaint what the split hid", "covered")
        if st["caption_coverage"] < 0.5:
            add("layerforge-caption-coverage", "error",
                "captions cover only %.0f%% of the timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("layerforge-unlabelled", "warning",
                "unlabelled layer(s) %s"
                % (st["unlabelled"],),
                "label every layer", "layered")
        if st["duplicate_z"]:
            add("layerforge-duplicate-z", "warning",
                "duplicate z-order value(s) %s"
                % (st["duplicate_z"],),
                "one z per layer", "layered")
        if st["pivot_outside"]:
            add("layerforge-pivot-outside", "warning",
                "pivot outside bbox for layer(s) %s"
                % (st["pivot_outside"],),
                "pivot inside the layer it rotates",
                "layered")
        if st["low_confidence"]:
            add("layerforge-low-confidence", "warning",
                "split confidence under %.2f for %s"
                % (proof["min_confidence"],
                   st["low_confidence"]),
                "re-split or hand-check weak layers",
                "layered")
        if st["symmetry_error_px"] is not None and (
                st["symmetry_error_px"] > 12.0
                or (st["eye_area_ratio"] or 1.0) < 0.7):
            add("layerforge-asymmetry", "warning",
                "eyes off symmetry by %spx, area ratio %s"
                % (st["symmetry_error_px"],
                   st["eye_area_ratio"]),
                "mirror the eye layers", "covered")
        if st["mouth_offset_px"] is not None \
                and st["mouth_offset_px"] > 16.0:
            add("layerforge-mouth-offcentre", "warning",
                "mouth centre %spx off the face centre"
                % st["mouth_offset_px"],
                "centre the mouth on the face", "covered")
        if st["canvas_coverage"] < 0.15:
            add("layerforge-low-coverage", "warning",
                "layers cover only %.0f%% of the canvas"
                % (100 * st["canvas_coverage"]),
                "the split lost most of the drawing",
                "covered")
        if st["unbound"]:
            add("layerforge-unbound", "warning",
                "layer(s) %s bound to nothing and "
                "parentless" % (st["unbound"],),
                "bind or parent every layer", "bound")
        if st["unused_parameters"]:
            add("layerforge-unused-parameter", "warning",
                "parameter(s) %s drive no layer"
                % (st["unused_parameters"],),
                "bind or drop unused parameters", "bound")
        if st["large_bindings"]:
            add("layerforge-large-binding", "warning",
                "oversized binding(s) %s"
                % (st["large_bindings"][:8],),
                "full-range travel should stay sane",
                "bound")
        if st["clamped"]:
            add("layerforge-pose-clamped", "warning",
                "pose value(s) clamped to range %s"
                % (st["clamped"],),
                "pose inside the declared range", "posed")
        if st["fast_captions"]:
            add("layerforge-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["poses_out_of_order"]:
            add("layerforge-out-of-order", "warning",
                "%d pose(s) out of time order"
                % st["poses_out_of_order"],
                "sort the pose list", "posed")
        if st["duplicate_pose_times"]:
            add("layerforge-duplicate-pose-time", "warning",
                "%d duplicate pose time(s)"
                % st["duplicate_pose_times"],
                "one pose per time", "posed")
        if complete:
            if rendered != proof:
                add("layerforge-rendered-mismatch", "error",
                    "rendered layerforge compile differs "
                    "from layerforge_compile output",
                    "ship layerforge_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in LAYERFORGE_STATUSES:
        add("layerforge-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("layerforge-output-failed", "error",
            "layerforge marked failed",
            "recompile the stack; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "layerforge", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "layerforge",
        ("board", "licence", "title", "layers",
         "canvas", "duration_s"),
        _compile_kwargs)


def layerforge_plan(d):
    """Plan the layerforge gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "layers", "canvas", "duration_s", "captions",
    "parameters", "poses", "min_confidence",
    "max_binding_px",
    "rendered": <layerforge_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("layerforge", _normalise,
                      _evaluate, d)


def layerforge_check(plan):
    """Validate a :func:`layerforge_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("layerforge", "a",
                       _evaluate,
                       layerforge_coverage, plan)


def layerforge_report(plan):
    """Gate result + per-code counts for one stack."""
    return _gate_report(layerforge_check, layerforge_text,
                        plan)


def layerforge_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("layerforge", layerforge_check, plan)


def layerforge_coverage():
    """The seven layerforge guarantees, all enforced,
    plus honest pipeline coverage: this module compiles
    the declared one-drawing layer split (roles,
    z-order, pivots, parents, bindings, poses,
    exact canvas coverage, symmetry) itself; the
    drawing-to-live2d host (pengx17/live2d-forge
    MIT per listing only, unverified, contract
    only), layer-splitting/inpaint models, mesh
    deformation, speech synthesis and host file
    write stay outside."""
    return _gate_coverage(LAYERFORGE_GUARANTEES, [
        ("declared", "covered",
         "board, contract-only licence"),
        ("layered", "covered",
         "roles, z-order, pivot, parent chain"),
        ("bound", "covered",
         "parameters, bindings, magnitude"),
        ("posed", "covered",
         "pose transforms, clamping named"),
        ("covered", "covered",
         "union coverage, symmetry, inpaint"),
        ("captioned", "covered",
         "coverage, reading speed"),
        ("rendered", "covered",
         "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, layers,
    canvas, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "layerforge needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("layers") is None \
                or bundle.get("canvas") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "layerforge needs rendered, or title+"
                "layers+canvas+duration_s")
        bundle["rendered"] = layerforge_compile(
            bundle["title"], bundle["layers"],
            bundle["canvas"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = layerforge_report(layerforge_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد تقسيم رسمة واحدة إلى طبقات: "
        "طبقات معلنة بأدوار وترتيب z وصناديق "
        "ومحاور وآباء وثقة وحجب وترميم وروابط "
        "معاملات تُجمَّع مع معاملات ووضعيات إلى "
        "مكدّس تجهيز Live2D بتغطية لوحة دقيقة "
        "وتناظر عينين وتوسيط فم وتحويلات وضعيات "
        "عبر سلسلة الأب، والمفقود والمجهول "
        "والدورات والمحجوب بلا ترميم يحظرون، "
        "وتغطية التعليقات تُقاس، وورقة PNG "
        "ومكدّس SVG وفصول وبيان قبل الشحن "
        "(layerforge live2d one drawing layers "
        "rig pose bindings symmetry inpaint)",
        "board{name}, licence, title, layers, "
        "canvas, duration_s, captions?, "
        "parameters?, poses?, min_confidence?, "
        "max_binding_px?, "
        "rendered? | title+layers+canvas+duration_s, "
        "accepted?"),
}
