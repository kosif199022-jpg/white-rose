"""بوابة عقد الحركة القابلة للتحرير (film.motionpack).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``motionpack`` في القلم الحي: تركيبة باسم
وبصمة ومقاس وحتمية معلنة، وطبقات قابلة للتحرير
دائمًا (لا طبقة مقفلة) بنوع ومدى داخل القطعة
وعمق z بلا تصادم بين المتداخلة، وإطارات مفتاحية
مرتبطة بطبقات معروفة بخاصية وتخفيف معروفين داخل
مدى طبقتها وبلا تكرار طبقة/خاصية/زمن، وقيم
بين المفاتيح تُستكمَل بالتخفيف المعلن، ونقاط
حفظ بسلسلة تراجع (تسلسل متزايد، أب أسبق، بصمات
فريدة، واحدة قابلة للاستعادة على الأقل وهدف
تراجع معلن قابل للاستعادة)، ومصفوفة تسليم تغطي
الويب (html/css/react/framer) وبيانات الحركة
(lottie/json) والفيديو (mp4/webm/gif) ببصمة لكل
تصدير ومطابقة mp4/webm لمعدل القطعة ومقاسها
وgif عند 30 إطارًا أو أقل وإعلان طبقات shader
وparticles غير القابلة للحمل في تصديرات البيانات
بدل إسقاطها صامتًا، وحزمة مهارة قابلة لإعادة
الاستخدام (اسم وإصدار وبصمة ومداخل ومخارج
مُصدَّرة فعلًا) وأدوات MCP فريدة بنطاق قراءة/
كتابة وتأكيد لكل أداة مدمّرة، وتعليقات تغطي
القطعة بقطع محدودة، ومجسّات {t_s, expect_layer,
expect_property, expect_value} تُتحقق ضد القيم
المُستكمَلة، وحالة أي زمن حتمية ومُجزّأة.
نموذج Yuan-ManX/open-motion مدروس منها (MIT؛
عقد فقط، المضيف خارجًا) — لا مضيف ولا كود ولا
نص مضمّن، ولا يُدّعى أن الاستوديو أو المتصفح
أو المصيّر أو مضيف MCP شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث motionpack وopen-motion في
white_rose لم يجد شيئًا): ``film.htmltl`` خط
زمني HTML، و``film.stagetime`` رسوم مسرح،
و``film.frameeval`` مفاتيح طبقات؛ لا شيء قبلها
جمّع الطبقات القابلة للتحرير والمفاتيح
المُستكمَلة وسلسلة التراجع ومصفوفة التسليم
بإعلان غير المدعوم وحزمة المهارة وسلامة أدوات
MCP في بوابة واحدة.

- :func:`motionpack_compile` تجميع العقد.
- :func:`motionpack_at` حالة القطعة عند زمن.
- :func:`motionpack_export_json_text` تصدير JSON.
- :func:`motionpack_export_csv_text` تصدير CSV.
- :func:`motionpack_png_bytes` ورقة طبقات PNG.
- :func:`motionpack_svg_text` أشرطة طبقات SVG.
- :func:`motionpack_chapters_text` فصول الطبقات.
- :func:`motionpack_manifest_text` بيان التركيبة.
- البوابة ``motionpack_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, composition, layers, duration_s, fps,
  keyframes, checkpoints, rollback_to, exports,
  skill_package, mcp_tools, captions, probes,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف Yuan-ManX/open-motion (MIT، عقد
فقط) واستوديوه ومتصفحه ومصيّره ومضيف MCP يبقون
خارجًا؛ البوابة تجمّع وتقيّم وتحكم هنا محليًا.
"""

import hashlib
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text_fn as _gate_text_fn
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

CAPABILITY = "film.motionpack"

MOTIONPACK_GUARANTEES = (
    ("declared", "composition named and licence "
     "contract-only (Yuan-ManX/open-motion, MIT; "
     "editable motion contract -- house pattern "
     "contract-only, host outside, no code or "
     "text copied, and a claimed non-contract "
     "licence blocks); the composition declares "
     "hash, width and height and is deterministic"),
    ("layers", "layers stay editable: each "
     "declares kind, span inside the piece and z; "
     "a locked/non-editable layer, a bad kind, a "
     "duplicate layer or a z clash between "
     "overlapping layers blocks"),
    ("keyframes", "keyframes bind known layers, "
     "declare a known property and easing, stay "
     "inside their layer span and never repeat a "
     "layer/property/time; values between keys "
     "are interpolated with the declared easing"),
    ("checkpoints", "checkpoints form a rollback "
     "chain: sequence strictly increases, a "
     "parent is an earlier checkpoint, hashes are "
     "unique and non-empty, at least one "
     "checkpoint is restorable and a declared "
     "rollback target exists and is restorable"),
    ("delivery", "the delivery matrix covers web "
     "(html/css/react/framer), animation data "
     "(lottie/json) and video (mp4/webm/gif), "
     "every export is hashed, mp4/webm match the "
     "piece fps and size, gif stays at or under "
     "30 fps, and data exports declare shader / "
     "particle layers they cannot carry as "
     "unsupported instead of dropping them "
     "silently"),
    ("package", "the motion treatment is packaged "
     "as a reusable skill (name, version, hash, "
     "declared inputs, outputs that are actually "
     "exported) and MCP tools are unique with a "
     "read/write scope; a destructive tool "
     "without confirmation blocks"),
    ("totals", "totals are measured: layers, "
     "keyframes, checkpoints, exports by delivery "
     "class, caption coverage with bounded "
     "chunks; probes {t_s, expect_layer, "
     "expect_property, expect_value} verify the "
     "interpolated state, motionpack_at is "
     "deterministic and hashed, out-of-range "
     "refused, and report, sheet, SVG, manifest "
     "and export JSON/CSV are compiled "
     "deterministically and hashed"),
)
MOTIONPACK_STATUSES = ("completed", "failed")
MOTIONPACK_MAX_ITEMS = 65536
MOTIONPACK_LAYER_KINDS = ("text", "path", "shape",
                          "image", "particles",
                          "shader", "other")
MOTIONPACK_PROPERTIES = ("x", "y", "scale",
                         "opacity", "rotation",
                         "trim", "other")
MOTIONPACK_EASINGS = ("linear", "ease_in",
                      "ease_out", "ease_in_out",
                      "step", "other")
MOTIONPACK_EXPORT_KINDS = ("html", "css", "react",
                           "framer", "lottie",
                           "json", "mp4", "webm",
                           "gif", "other")
MOTIONPACK_WEB_KINDS = ("html", "css", "react",
                        "framer")
MOTIONPACK_DATA_KINDS = ("lottie", "json")
MOTIONPACK_VIDEO_KINDS = ("mp4", "webm", "gif")
MOTIONPACK_DATA_UNSUPPORTED = ("shader",
                               "particles")


def _motionpack_num(value, what):
    what = "motionpack " + what
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("%s must be finite" % what)
    return out


_EASE_CURVES = {
    "ease_in": lambda p: p * p,
    "ease_out": lambda p: 1.0 - (1.0 - p) ** 2,
    "ease_in_out": lambda p: p * p * (3.0 - 2.0 * p),
    "step": lambda p: 0.0 if p < 1.0 else 1.0,
}


def _motionpack_ease(easing, progress):
    """تقدّم مُخفَّف في [0, 1] لمقطع واحد."""
    p = min(1.0, max(0.0, progress))
    curve = _EASE_CURVES.get(easing)
    return curve(p) if curve else p


def _motionpack_track_value(keys, t_s):
    """قيمة مسار خاصية عند زمن: تثبيت عند الطرفين
    واستكمال مُخفَّف بين مفتاحين."""
    if t_s <= keys[0]["t_s"]:
        return keys[0]["value"]
    if t_s >= keys[-1]["t_s"]:
        return keys[-1]["value"]
    for a, b in zip(keys, keys[1:]):
        if a["t_s"] <= t_s < b["t_s"]:
            span = b["t_s"] - a["t_s"]
            progress = (t_s - a["t_s"]) / span \
                if span > 0 else 0.0
            return round(
                a["value"] + (b["value"] - a["value"])
                * _motionpack_ease(a["easing"],
                                   progress), 6)
    return keys[-1]["value"]


def _motionpack_state(req, t_s):
    """حالة محسوبة عند ``t_s``: إطار وطبقات نشطة
    مرتبة بـz مع قيم مفاتيحها المُستكمَلة وتعليق؛
    مُجزّأة وحتمية."""
    tracks = {}
    for key in req["keyframes"]:
        tracks.setdefault(
            (key["layer"], key["property"]),
            []).append(key)
    for keys in tracks.values():
        keys.sort(key=lambda r: r["t_s"])
    active = []
    for row in req["layers"]:
        if not row["start_s"] <= t_s < row["end_s"]:
            continue
        values = {
            prop: _motionpack_track_value(keys, t_s)
            for (layer, prop), keys
            in sorted(tracks.items())
            if layer == row["id"]}
        span = row["end_s"] - row["start_s"]
        active.append({
            "id": row["id"], "kind": row["kind"],
            "z": row["z"],
            "progress": round(
                (t_s - row["start_s"]) / span, 6)
            if span > 0 else 0.0,
            "values": values})
    active.sort(key=lambda r: (r["z"], r["id"]))
    caption = next(
        (r["text"] for r in req["captions"]
         if r["start_s"] <= t_s < r["end_s"]), None)
    state = {"t_s": round(t_s, 6),
             "frame": int(t_s * req["fps"]),
             "layers": active, "caption": caption}
    state["sha256"] = hashlib.sha256(json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def _rows(value, name):
    if value is not None and not isinstance(
            value, list):
        raise ValueError("motionpack %s must be a list"
                         % name)
    if isinstance(value, list) and len(
            value) > MOTIONPACK_MAX_ITEMS:
        raise ValueError("motionpack %s too many" % name)
    return value or []


def _dict_row(row, name):
    if not isinstance(row, dict):
        raise ValueError(
            "motionpack %s must be a dict" % name)
    return row


def motionpack_compile(title, composition, layers,
                       duration_s=None, fps=30,
                       keyframes=None,
                       checkpoints=None,
                       rollback_to=None,
                       exports=None,
                       skill_package=None,
                       mcp_tools=None,
                       captions=None, probes=None):
    """تجمّع عقد حركة قابلة للتحرير: تركيبة وطبقات
    قابلة للتحرير ومفاتيح مُستكمَلة وسلسلة نقاط
    حفظ ومصفوفة تسليم ويب/بيانات/فيديو وحزمة
    مهارة قابلة لإعادة الاستخدام وأدوات MCP
    وتعليقات ومجسّات. ترجع مجاميع مقاسة وقوائم
    صفوف سيئة وبصمة محتوى. ترفع ValueError على
    أشكال مشوّهة؛ الانتهاكات الدلالية تهبط في
    ``stats``."""
    if not str(title or "").strip():
        raise ValueError("motionpack title required")
    fps = _motionpack_num(fps, "fps")
    layers = _rows(layers, "layers")
    keyframes = _rows(keyframes, "keyframes")
    checkpoints = _rows(checkpoints, "checkpoints")
    exports = _rows(exports, "exports")
    mcp_tools = _rows(mcp_tools, "mcp_tools")
    captions = _rows(captions, "captions")
    probes = _rows(probes, "probes")
    if not isinstance(composition, dict):
        raise ValueError(
            "motionpack composition must be a dict")
    width = _motionpack_num(
        composition.get("width", 0),
        "composition width")
    height = _motionpack_num(
        composition.get("height", 0),
        "composition height")
    composition_out = {
        "name": str(composition.get("name") or ""),
        "hash": str(composition.get("hash") or ""),
        "width": width, "height": height,
        "deterministic": bool(
            composition.get("deterministic"))}
    bad_composition = []
    if not composition_out["name"] \
            or not composition_out["hash"]:
        bad_composition.append("name/hash")
    if width <= 0 or height <= 0:
        bad_composition.append("size")
    if not composition_out["deterministic"]:
        bad_composition.append("deterministic")

    layer_rows, bad_layers = [], []
    duplicate_layers, unlabelled = [], []
    seen = set()
    for raw in layers:
        row = _dict_row(raw, "layer")
        start = round(_motionpack_num(
            row.get("start_s"), "layer start_s"), 6)
        end = round(_motionpack_num(
            row.get("end_s"), "layer end_s"), 6)
        lid = str(row.get("id") or "")
        kind = str(row.get("kind") or "")
        label = str(row.get("label") or "")
        editable = bool(row.get("editable", True))
        if lid in seen:
            duplicate_layers.append(lid)
        seen.add(lid)
        if not lid or end <= start or start < 0 \
                or kind not in MOTIONPACK_LAYER_KINDS \
                or not editable:
            bad_layers.append(lid or "?")
        if not label:
            unlabelled.append(lid or "?")
        layer_rows.append({
            "id": lid, "label": label, "kind": kind,
            "start_s": start, "end_s": end,
            "z": _motionpack_num(row.get("z", 0),
                                 "layer z"),
            "editable": editable})
    duration = round(
        max((r["end_s"] for r in layer_rows),
            default=0.0) if duration_s is None
        else _motionpack_num(duration_s,
                             "duration_s"), 6)
    outside_layers = [r["id"] for r in layer_rows
                      if r["end_s"] > duration + 1e-6]
    bad_format = []
    if fps not in (24, 25, 30, 60):
        bad_format.append("fps")
    if duration <= 0:
        bad_format.append("duration")
    z_clashes = [
        [a["id"], b["id"]]
        for i, a in enumerate(layer_rows)
        for b in layer_rows[i + 1:]
        if a["z"] == b["z"]
        and a["start_s"] < b["end_s"]
        and b["start_s"] < a["end_s"]]
    layer_by_id = {r["id"]: r for r in layer_rows}

    key_rows, bad_keyframes = [], []
    duplicate_keyframes, seen_keys = [], set()
    for raw in keyframes:
        row = _dict_row(raw, "keyframe")
        t_s = round(_motionpack_num(
            row.get("t_s"), "keyframe t_s"), 6)
        layer = str(row.get("layer") or "")
        prop = str(row.get("property") or "")
        easing = str(row.get("easing") or "linear")
        if (layer, prop, t_s) in seen_keys:
            duplicate_keyframes.append(
                [layer, prop, t_s])
        seen_keys.add((layer, prop, t_s))
        host = layer_by_id.get(layer)
        if host is None \
                or prop not in MOTIONPACK_PROPERTIES \
                or easing not in MOTIONPACK_EASINGS \
                or t_s < host["start_s"] - 1e-6 \
                or t_s > host["end_s"] + 1e-6:
            bad_keyframes.append(
                [layer or "?", prop or "?", t_s])
        key_rows.append({
            "layer": layer, "property": prop,
            "t_s": t_s,
            "value": _motionpack_num(
                row.get("value"), "keyframe value"),
            "easing": easing})
    key_rows.sort(key=lambda r: (r["layer"],
                                 r["property"],
                                 r["t_s"]))
    animated_layers = sorted(
        {r["layer"] for r in key_rows})
    still_layers = [r["id"] for r in layer_rows
                    if r["id"] not in animated_layers]

    checkpoint_rows, bad_checkpoints = [], []
    duplicate_checkpoints, restorable = [], []
    seen_cp, seen_hashes, last_seq = set(), set(), None
    for raw in checkpoints:
        row = _dict_row(raw, "checkpoint")
        seq = _motionpack_num(row.get("seq"),
                              "checkpoint seq")
        cid = str(row.get("id") or "")
        label = str(row.get("label") or "")
        chash = str(row.get("hash") or "")
        parent = row.get("parent")
        parent = str(parent) \
            if parent is not None else None
        can_restore = bool(row.get("restorable"))
        if cid in seen_cp or chash in seen_hashes:
            duplicate_checkpoints.append(cid or "?")
        if last_seq is not None and seq <= last_seq:
            bad_checkpoints.append(cid or "?")
        if parent is not None \
                and parent not in seen_cp:
            bad_checkpoints.append(cid or "?")
        if not cid or not chash:
            bad_checkpoints.append(cid or "?")
        if not label:
            unlabelled.append(cid or "?")
        seen_cp.add(cid)
        if chash:
            seen_hashes.add(chash)
        last_seq = seq
        if can_restore:
            restorable.append(cid)
        checkpoint_rows.append({
            "id": cid, "label": label, "seq": seq,
            "hash": chash, "parent": parent,
            "restorable": can_restore})
    target = str(rollback_to) \
        if rollback_to is not None else None
    rollback_bad = [target] if target is not None \
        and target not in restorable else []

    export_rows, bad_exports = [], []
    fps_mismatch, size_mismatch = [], []
    silent_drops, present_kinds = [], set()
    delivery = {"web": 0, "data": 0, "video": 0}
    uncarryable = sorted(
        {r["kind"] for r in layer_rows}
        & set(MOTIONPACK_DATA_UNSUPPORTED))
    for raw in exports:
        row = _dict_row(raw, "export")
        e_fps = _motionpack_num(row.get("fps", fps),
                                "export fps")
        e_w = _motionpack_num(row.get("width", width),
                              "export width")
        e_h = _motionpack_num(
            row.get("height", height),
            "export height")
        eid = str(row.get("id") or "")
        kind = str(row.get("kind") or "")
        ehash = str(row.get("hash") or "")
        unsupported = row.get("unsupported") or []
        if not isinstance(unsupported, list):
            raise ValueError(
                "motionpack export unsupported "
                "must be a list")
        unsupported = sorted(str(u)
                             for u in unsupported)
        if not eid \
                or kind not in MOTIONPACK_EXPORT_KINDS \
                or not ehash:
            bad_exports.append(eid or "?")
        for name, kinds in (
                ("web", MOTIONPACK_WEB_KINDS),
                ("data", MOTIONPACK_DATA_KINDS),
                ("video", MOTIONPACK_VIDEO_KINDS)):
            if kind in kinds:
                delivery[name] += 1
        if kind in MOTIONPACK_DATA_KINDS:
            missing = [u for u in uncarryable
                       if u not in unsupported]
            if missing:
                silent_drops.append([eid, missing])
        if kind in ("mp4", "webm"):
            if e_fps != fps:
                fps_mismatch.append(eid)
            if e_w != width or e_h != height:
                size_mismatch.append(eid)
        if kind == "gif" and e_fps > 30:
            fps_mismatch.append(eid)
        present_kinds.add(kind)
        export_rows.append({
            "id": eid, "kind": kind, "hash": ehash,
            "fps": e_fps, "width": e_w,
            "height": e_h,
            "unsupported": unsupported})
    missing_delivery = [name for name, count
                        in sorted(delivery.items())
                        if count == 0]

    package_out, bad_package = None, []
    if skill_package is None:
        bad_package.append("missing")
    else:
        if not isinstance(skill_package, dict):
            raise ValueError(
                "motionpack skill_package must "
                "be a dict")
        inputs = skill_package.get("inputs") or []
        outputs = skill_package.get("outputs") or []
        if not isinstance(inputs, list) \
                or not isinstance(outputs, list):
            raise ValueError(
                "motionpack package inputs/outputs "
                "must be lists")
        package_out = {
            "name": str(skill_package.get("name")
                        or ""),
            "version": str(
                skill_package.get("version") or ""),
            "hash": str(skill_package.get("hash")
                        or ""),
            "inputs": [str(i) for i in inputs],
            "outputs": [str(o) for o in outputs],
            "reusable": bool(
                skill_package.get("reusable"))}
        if not package_out["name"] \
                or not package_out["version"] \
                or not package_out["hash"] \
                or not package_out["inputs"] \
                or not package_out["outputs"] \
                or not package_out["reusable"]:
            bad_package.append("package")
        unexported = [o for o in package_out["outputs"]
                      if o not in present_kinds]
        if unexported:
            bad_package.append(
                "unexported:%s" % ",".join(unexported))

    tool_rows, bad_tools = [], []
    duplicate_tools, seen_tools = [], set()
    for raw in mcp_tools:
        row = _dict_row(raw, "mcp tool")
        name = str(row.get("name") or "")
        scope = str(row.get("scope") or "")
        destructive = bool(row.get("destructive"))
        confirmation = bool(row.get("confirmation"))
        if name in seen_tools:
            duplicate_tools.append(name)
        seen_tools.add(name)
        if not name or scope not in ("read", "write") \
                or (destructive and not confirmation):
            bad_tools.append(name or "?")
        tool_rows.append({
            "name": name, "scope": scope,
            "destructive": destructive,
            "confirmation": confirmation})

    caption_rows, big_chunks = [], []
    fast_captions, timeline_outside = [], []
    covered = 0.0
    for raw in captions:
        row = _dict_row(raw, "caption")
        start = round(_motionpack_num(
            row.get("start_s"), "caption start_s"), 6)
        end = round(_motionpack_num(
            row.get("end_s"), "caption end_s"), 6)
        text = str(row.get("text") or "")
        words = len(text.split())
        if words > 6 or len(text) > 42:
            big_chunks.append(text[:24])
        if end > start and words / (end - start) > 4:
            fast_captions.append(text[:24])
        if start < 0 or end > duration or end <= start:
            timeline_outside.append(text[:24])
        covered += max(0.0, min(end, duration)
                       - max(start, 0.0))
        caption_rows.append({
            "start_s": start, "end_s": end,
            "text": text})
    coverage = round(covered / duration, 6) \
        if duration > 0 else 0.0

    probe_rows, probe_unknown = [], []
    probe_mismatches = []
    for raw in probes:
        row = _dict_row(raw, "probe")
        t_s = round(_motionpack_num(row.get("t_s"),
                                    "probe t_s"), 6)
        expect_layer = row.get("expect_layer")
        expect_property = row.get("expect_property")
        expect_value = row.get("expect_value")
        if expect_value is not None:
            expect_value = _motionpack_num(
                expect_value, "probe expect_value")
        if t_s < 0 or t_s >= duration:
            probe_unknown.append(t_s)
            probe_rows.append({
                "t_s": t_s,
                "expect_layer": expect_layer,
                "expect_property": expect_property,
                "expect_value": expect_value,
                "layers": [], "passed": False})
            continue
        state = _motionpack_state(
            {"layers": layer_rows,
             "keyframes": key_rows,
             "captions": caption_rows,
             "fps": fps}, t_s)
        active_ids = [r["id"]
                      for r in state["layers"]]
        passed = expect_layer is None \
            or expect_layer in active_ids
        actual_value = None
        if expect_property is not None:
            for r in state["layers"]:
                if r["id"] == expect_layer:
                    actual_value = r["values"].get(
                        expect_property)
            passed = passed and actual_value is not None \
                and expect_value is not None \
                and abs(actual_value
                        - expect_value) <= 1e-6
        if not passed:
            probe_mismatches.append(
                [t_s, expect_layer, active_ids,
                 expect_property, expect_value,
                 actual_value])
        probe_rows.append({
            "t_s": t_s,
            "expect_layer": expect_layer,
            "expect_property": expect_property,
            "expect_value": expect_value,
            "actual_value": actual_value,
            "layers": active_ids, "passed": passed})

    stats = {
        "layers": len(layer_rows),
        "keyframes": len(key_rows),
        "animated_layers": len(animated_layers),
        "still_layers": still_layers,
        "checkpoints": len(checkpoint_rows),
        "restorable_checkpoints": len(restorable),
        "exports": len(export_rows),
        "delivery": delivery,
        "mcp_tools": len(tool_rows),
        "caption_coverage": coverage,
        "caption_chunks": len(caption_rows),
        "duration_s": duration,
        "no_layers": not layer_rows,
        "no_keyframes": not key_rows,
        "no_checkpoints": not checkpoint_rows,
        "bad_composition": bad_composition,
        "bad_layers": bad_layers,
        "duplicate_layers": duplicate_layers,
        "outside_layers": outside_layers,
        "z_clashes": z_clashes,
        "bad_keyframes": bad_keyframes,
        "duplicate_keyframes": duplicate_keyframes,
        "bad_checkpoints": bad_checkpoints,
        "duplicate_checkpoints":
            duplicate_checkpoints,
        "no_restorable": not restorable,
        "rollback_bad": rollback_bad,
        "bad_exports": bad_exports,
        "fps_mismatch": fps_mismatch,
        "size_mismatch": size_mismatch,
        "silent_drops": silent_drops,
        "missing_delivery": missing_delivery,
        "bad_package": bad_package,
        "bad_tools": bad_tools,
        "duplicate_tools": duplicate_tools,
        "big_chunks": big_chunks,
        "fast_captions": fast_captions,
        "timeline_outside": timeline_outside,
        "bad_format": bad_format,
        "probe_unknown": probe_unknown,
        "probe_mismatches": probe_mismatches,
        "unlabelled": unlabelled,
    }
    stats["ship_ready"] = not any((
        stats["no_layers"], stats["no_keyframes"],
        stats["no_checkpoints"], bad_composition,
        bad_layers, duplicate_layers,
        outside_layers, z_clashes, bad_keyframes,
        duplicate_keyframes, bad_checkpoints,
        duplicate_checkpoints,
        stats["no_restorable"], rollback_bad,
        bad_exports, fps_mismatch, size_mismatch,
        silent_drops, missing_delivery, bad_package,
        bad_tools, duplicate_tools, big_chunks,
        timeline_outside, bad_format, probe_unknown,
        probe_mismatches, coverage < 0.5))
    req = {"title": str(title).strip(),
           "composition": composition_out,
           "layers": layer_rows,
           "keyframes": key_rows,
           "checkpoints": checkpoint_rows,
           "rollback_to": target,
           "exports": export_rows,
           "skill_package": package_out,
           "mcp_tools": tool_rows,
           "captions": caption_rows,
           "probes": probe_rows,
           "duration_s": duration, "fps": fps,
           "frames": int(round(duration * fps)),
           "stats": stats}
    req["sha256"] = hashlib.sha256(json.dumps(
        req, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return req


def motionpack_at(title, composition, layers, t_s,
                  **kwargs):
    """حالة عند ``t_s``؛ خارج المدى يُرفض."""
    req = motionpack_compile(title, composition,
                             layers, **kwargs)
    t_s = _motionpack_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["duration_s"]:
        raise ValueError(
            "motionpack t_s %r outside the piece"
            % (t_s,))
    return _motionpack_state(req, t_s)


def motionpack_png_bytes(title, composition, layers,
                         **kwargs):
    """ورقة طبقات/مفاتيح/نقاط حفظ بايتات PNG."""
    import io as _io
    from PIL import Image, ImageDraw
    req = motionpack_compile(title, composition,
                             layers, **kwargs)
    img = Image.new("RGB", (1100, 420), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 16),
              "motionpack %s: %s %dx%d"
              % (req["title"],
                 req["composition"]["name"],
                 req["composition"]["width"],
                 req["composition"]["height"]),
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)
    colours = [(53, 165, 140), (233, 196, 106),
               (120, 160, 230), (220, 120, 140),
               (160, 220, 160), (200, 170, 240)]
    draw.text((30, 55), "layers",
              fill=(200, 210, 230))
    draw.rectangle([150, 50, 760, 76],
                   fill=(52, 56, 72))
    for i, r in enumerate(req["layers"]):
        x0 = 150 + 610 * r["start_s"] / total
        x1 = 150 + 610 * r["end_s"] / total
        draw.rectangle(
            [x0, 53, max(x1, x0 + 2), 73],
            fill=colours[i % len(colours)])
        if x1 - x0 > 45:
            draw.text((x0 + 3, 56), r["id"][:10],
                      fill=(20, 20, 28))
    draw.text((30, 95), "keys",
              fill=(200, 210, 230))
    draw.rectangle([150, 90, 760, 116],
                   fill=(52, 56, 72))
    for i, r in enumerate(req["keyframes"]):
        x = 150 + 610 * r["t_s"] / total
        draw.rectangle(
            [x, 93, x + 3, 113],
            fill=colours[i % len(colours)])
    draw.text((30, 135), "captions",
              fill=(200, 210, 230))
    draw.rectangle([150, 130, 760, 156],
                   fill=(52, 56, 72))
    for r in req["captions"]:
        x0 = 150 + 610 * r["start_s"] / total
        x1 = 150 + 610 * r["end_s"] / total
        draw.rectangle([x0, 133, max(x1, x0 + 2), 153],
                       fill=(233, 196, 106))
    st = req["stats"]
    draw.text((30, 190),
              "layers %d keys %d checkpoints %d "
              "restorable %d"
              % (st["layers"], st["keyframes"],
                 st["checkpoints"],
                 st["restorable_checkpoints"]),
              fill=(180, 240, 200))
    draw.text((30, 220),
              "delivery web %d data %d video %d "
              "captions %.0f%% frames %d"
              % (st["delivery"]["web"],
                 st["delivery"]["data"],
                 st["delivery"]["video"],
                 100 * st["caption_coverage"],
                 req["frames"]),
              fill=(180, 240, 200))
    draw.text((30, 250),
              "exports %s"
              % ",".join("%s:%s" % (r["id"],
                                    r["kind"])
                         for r in req["exports"]),
              fill=(200, 210, 230))
    draw.text((30, 380), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def motionpack_svg_text(title, composition, layers,
                        **kwargs):
    """أشرطة طبقات/تعليقات وعلامات مفاتيح SVG."""
    req = motionpack_compile(title, composition,
                             layers, **kwargs)
    total = max(req["duration_s"], 1e-9)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="300">',
           '<rect width="1100" height="300" '
           'fill="#181820"/>']
    for i, (items, colour) in enumerate((
            (req["layers"], "#35a58c"),
            (req["captions"], "#e9c46a"))):
        y = 40 + i * 50
        out.append(
            '<rect x="150" y="%d" width="610" '
            'height="30" fill="#343848"/>' % y)
        for r in items:
            x = 150 + 610 * r["start_s"] / total
            w = max(610 * (r["end_s"] - r["start_s"])
                    / total, 2)
            label = r.get("id") or r["text"][:12]
            out.append(
                '<rect x="%.1f" y="%d" width="%.1f" '
                'height="24" fill="%s"/>'
                % (x, y + 3, w, colour))
            out.append(
                '<text x="%.1f" y="%d" fill="#f0f0f5" '
                'font-size="11">%s</text>'
                % (x + 3, y + 18, label))
    for r in req["keyframes"]:
        x = 150 + 610 * r["t_s"] / total
        out.append(
            '<rect x="%.1f" y="143" width="3" '
            'height="24" fill="#78a0e6"/>' % x)
    st = req["stats"]
    out.append(
        '<text x="30" y="220" fill="#b4f0c8" '
        'font-size="13">motionpack %s: %d layers, '
        '%d keyframes, %d checkpoints, captions '
        '%.0f%%</text>'
        % (req["title"], st["layers"],
           st["keyframes"], st["checkpoints"],
           100 * st["caption_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def motionpack_chapters_text(title, composition,
                             layers, **kwargs):
    req = motionpack_compile(title, composition,
                             layers, **kwargs)
    lines = ["# motionpack chapters: %s"
             % req["title"]]
    for r in req["layers"]:
        lines.append("%.3f %s %s"
                     % (r["start_s"], r["id"],
                        r["label"]))
    return "\n".join(lines) + "\n"


def motionpack_manifest_text(title, composition,
                             layers, **kwargs):
    req = motionpack_compile(title, composition,
                             layers, **kwargs)
    st = req["stats"]
    lines = ["motionpack manifest: %s" % req["title"],
             "composition: %s %dx%d deterministic %s"
             % (req["composition"]["name"],
                req["composition"]["width"],
                req["composition"]["height"],
                req["composition"]["deterministic"]),
             "layers: %d keyframes: %d "
             "checkpoints: %d"
             % (st["layers"], st["keyframes"],
                st["checkpoints"]),
             "sha256: %s" % req["sha256"]]
    for r in req["exports"]:
        lines.append("export %s %s %s"
                     % (r["id"], r["kind"],
                        r["hash"]))
    return "\n".join(lines) + "\n"


def motionpack_export_json_text(title, composition,
                                layers, **kwargs):
    req = motionpack_compile(title, composition,
                             layers, **kwargs)
    return json.dumps(req, indent=2,
                      sort_keys=True) + "\n"


def motionpack_export_csv_text(title, composition,
                               layers, **kwargs):
    req = motionpack_compile(title, composition,
                             layers, **kwargs)
    lines = ["id,kind,hash,unsupported"]
    for r in req["exports"]:
        lines.append("%s,%s,%s,%s"
                     % (r["id"], r["kind"],
                        r["hash"],
                        "|".join(r["unsupported"])))
    return "\n".join(lines) + "\n"


def _motionpack_kwargs(d):
    return {"duration_s": d.get("duration_s"),
            "fps": d.get("fps", 30),
            "keyframes": d.get("keyframes"),
            "checkpoints": d.get("checkpoints"),
            "rollback_to": d.get("rollback_to"),
            "exports": d.get("exports"),
            "skill_package": d.get("skill_package"),
            "mcp_tools": d.get("mcp_tools"),
            "captions": d.get("captions"),
            "probes": d.get("probes")}


def _motionpack_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("motionpack-board-undeclared", "error",
            "composition name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("motionpack-licence", "error",
            "licence %r is not contract-only "
            "(Yuan-ManX/open-motion, MIT; editable "
            "motion contract; house pattern "
            "contract-only, host outside, "
            "no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = motionpack_compile(
            d.get("title"), d.get("composition"),
            d.get("layers"), **_motionpack_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("motionpack-invalid-input", "error",
            str(exc),
            "declare a motion contract the "
            "compiler can hold", "declared")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"layers": st["layers"],
                 "keyframes": st["keyframes"],
                 "checkpoints": st["checkpoints"],
                 "exports": st["exports"],
                 "caption_coverage":
                     st["caption_coverage"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_layers"] or st["no_keyframes"]
             or st["no_checkpoints"],
             "motionpack-empty",
             "layers, keyframes and checkpoints "
             "must be declared",
             "declare layers, keyframes and "
             "checkpoints", "layers"),
            (st["bad_format"], "motionpack-format",
             "declared format %s is not sane"
             % (st["bad_format"],),
             "fps 24|25|30|60, positive duration",
             "declared"),
            (st["bad_composition"],
             "motionpack-composition",
             "composition problem %s (missing "
             "name/hash, bad size, or "
             "non-deterministic)"
             % (st["bad_composition"],),
             "hashed composition, positive size, "
             "deterministic", "declared"),
            (st["bad_layers"] or st["outside_layers"]
             or st["duplicate_layers"]
             or st["z_clashes"],
             "motionpack-layers",
             "bad layer %s (locked, bad kind or "
             "span), outside the piece %s, "
             "duplicate layer %s, or z clash %s"
             % (st["bad_layers"],
                st["outside_layers"],
                st["duplicate_layers"],
                st["z_clashes"]),
             "editable layers inside the piece, "
             "distinct z when overlapping",
             "layers"),
            (st["bad_keyframes"]
             or st["duplicate_keyframes"],
             "motionpack-keyframes",
             "bad keyframe %s (unknown layer, "
             "bad property/easing, outside its "
             "layer) or duplicate keyframe %s"
             % (st["bad_keyframes"],
                st["duplicate_keyframes"]),
             "keyframes bound to known layers, "
             "inside them, one per "
             "layer/property/time", "keyframes"),
            (st["bad_checkpoints"]
             or st["duplicate_checkpoints"]
             or st["no_restorable"]
             or st["rollback_bad"],
             "motionpack-checkpoints",
             "bad checkpoint %s (sequence, "
             "parent or hash), duplicate %s, "
             "no restorable checkpoint %s, or "
             "rollback target %s not restorable"
             % (st["bad_checkpoints"],
                st["duplicate_checkpoints"],
                st["no_restorable"],
                st["rollback_bad"]),
             "an increasing checkpoint chain "
             "with a restorable rollback target",
             "checkpoints"),
            (st["bad_exports"] or st["fps_mismatch"]
             or st["size_mismatch"]
             or st["silent_drops"]
             or st["missing_delivery"],
             "motionpack-delivery",
             "bad export %s, video fps differs "
             "%s, video size differs %s, data "
             "export silently drops %s, or "
             "delivery class missing %s"
             % (st["bad_exports"],
                st["fps_mismatch"],
                st["size_mismatch"],
                st["silent_drops"],
                st["missing_delivery"]),
             "cover web, data and video; hash "
             "every export; declare unsupported "
             "features", "delivery"),
            (st["bad_package"] or st["bad_tools"]
             or st["duplicate_tools"],
             "motionpack-package",
             "bad skill package %s, bad MCP "
             "tool %s (scope, or destructive "
             "without confirmation), or "
             "duplicate tool %s"
             % (st["bad_package"],
                st["bad_tools"],
                st["duplicate_tools"]),
             "a reusable hashed package whose "
             "outputs are exported; confirmed "
             "destructive tools", "package"),
            (st["big_chunks"],
             "motionpack-caption-chunk",
             "caption chunk over 6 words/42 "
             "chars: %s" % (st["big_chunks"],),
             "chunk captions for reading",
             "totals"),
            (st["probe_unknown"],
             "motionpack-unknown-probe",
             "probe time outside the piece: %s"
             % (st["probe_unknown"],),
             "probe inside the piece", "totals"),
            (st["probe_mismatches"],
             "motionpack-probe-mismatch",
             "probe layer/value differs: %s"
             % (st["probe_mismatches"],),
             "fix layers/keyframes or the "
             "probe; interpolation is "
             "deterministic", "totals"),
            (st["timeline_outside"],
             "motionpack-timeline-outside",
             "caption outside the %.3fs piece: %s"
             % (proof["duration_s"],
                st["timeline_outside"][:8]),
             "keep captions inside the piece",
             "totals"),
            (st["caption_coverage"] < 0.5,
             "motionpack-caption-coverage",
             "captions cover only %.0f%% of "
             "the piece"
             % (100 * st["caption_coverage"],),
             "caption at least half the piece",
             "totals"),
        ]
        for hit, code, message, fix, stage in checks:
            if hit:
                add(code, "error", message, fix, stage)
        warnings = [
            (st["still_layers"],
             "motionpack-still-layer",
             "layer(s) with no keyframes: %s"
             % (st["still_layers"],),
             "animate every layer or declare "
             "it a still", "keyframes"),
            (st["unlabelled"],
             "motionpack-unlabelled",
             "unlabelled layer/checkpoint %s"
             % (st["unlabelled"],),
             "label every layer and checkpoint",
             "layers"),
            (st["fast_captions"],
             "motionpack-fast-caption",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "totals"),
        ]
        for hit, code, message, fix, stage in warnings:
            if hit:
                add(code, "warning", message, fix, stage)
        if complete:
            if rendered != proof:
                add("motionpack-rendered-mismatch",
                    "error",
                    "rendered motionpack compile "
                    "differs from motionpack_compile "
                    "output",
                    "ship motionpack_compile(...) "
                    "verbatim", "totals")
            else:
                verified = True
    status = d.get("status", "completed") \
        if isinstance(d, dict) else "completed"
    if status not in MOTIONPACK_STATUSES:
        add("motionpack-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("motionpack-output-failed", "error",
            "motionpack marked failed",
            "recompile the motion; do not ship",
            "declared")
    return findings, complete, verified, facts


def _motionpack_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'motionpack', raw, accepted,
        errors_first=True)


def _motionpack_evaluate(d):
    return _gate_evaluate(
        _motionpack_raw_findings,
        _motionpack_apply_accepted, d)


def _motionpack_normalise(d):
    return _gate_normalise(
        d, 'motionpack',
        ('board', 'licence', 'title',
         'composition', 'layers'),
        _motionpack_kwargs)


def motionpack_plan(d):
    """تخطّط بوابة motionpack. ``d`` هي {"board":
    {"name"}, "licence": "contract-only", "title",
    "composition", "layers", "duration_s", "fps",
    "keyframes", "checkpoints", "rollback_to",
    "exports", "skill_package", "mcp_tools",
    "captions", "probes", "rendered":
    <motionpack_compile output>, "status",
    "accepted": [...]}. الجاهزية تحتاج صفر أخطاء
    واكتمالًا وتحققًا."""
    return _gate_plan("motionpack",
                      _motionpack_normalise,
                      _motionpack_evaluate, d)


def motionpack_check(plan):
    """تتحقق من قاموس :func:`motionpack_plan`؛
    النتائج تُشتق من جديد ولا تُوثق."""
    return _gate_check("motionpack", "a",
                       _motionpack_evaluate,
                       motionpack_coverage, plan)


def motionpack_report(plan):
    """نتيجة البوابة + عدّات لكل كود لفيلم واحد."""
    return _gate_report(motionpack_check,
                        motionpack_text, plan)


motionpack_text = _gate_text_fn(
    "motionpack", motionpack_check,
    doc='ملخص سطر واحد + سطر لكل نتيجة.')


def motionpack_coverage():
    """ضمانات motionpack السبع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تجمّع وتقيّم
    عقد الحركة القابلة للتحرير المعلن بنفسها
    (طبقات، مفاتيح مُستكمَلة، تراجع نقاط حفظ،
    مصفوفة تسليم، حزمة مهارة، سلامة MCP،
    تعليقات)؛ استوديو open-motion (MIT، عقد فقط)
    ومتصفحه ومصيّره ومضيف MCP يبقون خارجًا."""
    return _gate_coverage(
        MOTIONPACK_GUARANTEES,
        [('declared', 'covered',
          'composition, contract-only licence'),
         ('layers', 'covered',
          'editable layers, distinct z'),
         ('keyframes', 'covered',
          'interpolated keyframe values'),
         ('checkpoints', 'covered',
          'rollback chain, restorable target'),
         ('delivery', 'covered',
          'web/data/video, unsupported declared'),
         ('package', 'covered',
          'reusable skill, MCP tool safety'),
         ('totals', 'covered',
          'captions, probes, hashed state')])


def _handler(payload):
    """حكم film.motionpack على حزمة معلنة.

    بحمولة فيها title وcomposition وlayers بلا
    rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "motionpack needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("composition") is None \
                or bundle.get("layers") is None:
            raise ValueError(
                "motionpack needs rendered, or "
                "title+composition+layers")
        bundle["rendered"] = motionpack_compile(
            bundle["title"], bundle["composition"],
            bundle["layers"],
            **_motionpack_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = motionpack_report(
        motionpack_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد الحركة القابلة للتحرير: تركيبة "
        "باسم وبصمة ومقاس وحتمية معلنة، وطبقات "
        "قابلة للتحرير بنوع ومدى وعمق z بلا "
        "تصادم، وإطارات مفتاحية مُستكمَلة "
        "بالتخفيف داخل طبقتها، ونقاط حفظ بسلسلة "
        "تراجع وهدف قابل للاستعادة، ومصفوفة "
        "تسليم ويب وبيانات وفيديو بإعلان غير "
        "المدعوم بدل الإسقاط الصامت، وحزمة مهارة "
        "قابلة لإعادة الاستخدام وأدوات MCP "
        "بتأكيد للمدمّرة، وتعليقات ومجسات قيمة "
        "مُستكمَلة عند زمن، وورقة PNG وأشرطة SVG "
        "وفصول وبيان وتصدير JSON وCSV قبل الشحن "
        "(motionpack editable layers keyframes "
        "easing interpolation checkpoint rollback "
        "delivery web lottie mp4 skill package "
        "MCP tools unsupported ship auditable "
        "open-motion)",
        "board{name}, licence, title, composition, "
        "layers, duration_s?, fps?, keyframes?, "
        "checkpoints?, rollback_to?, exports?, "
        "skill_package?, mcp_tools?, captions?, "
        "probes?, rendered? | "
        "title+composition+layers, accepted?"),
}
