"""بوابة عقد زمن المسرح للرسوم ثنائية الأبعاد (film.stagetime).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``stagetime`` في القلم الحي: مسرح محلي أولًا
بأبعاد ونسبة محسوبة وسطح MCP بأدوات فريدة،
والمدمّرة منها تحتاج تأكيدًا، والسحابة أو الرفع
يحظران؛ طبقات رسم إطارًا بإطار برسومات وحجز
يغطي القطعة بلا تداخل وتغطية مقاسة، وطبقات
مفاتيح حركة بمفاتيح مرتبة وتخفيف معروف واستيفاء
حتمي للموضع والدوران والحجم، وأداء إيمائي محلي
بموافقة ومعدل عينات يغطي مداه، وتصديرات معلنة
بمعدل المسرح نفسه وتسلسل صور كامل الإطارات،
ومجسّات {layer_id, t_s, expect_drawing} تُتحقق
ضد الرسم على المسرح، وحالة أي زمن حتمية ومُجزّأة،
وتغطية التعليقات وسرعتها تُقاسان. نموذج
nodemode-dev/formmorpheus مدروس منها (Apache-2.0
حسب الإدراج، 11 نجمة كما دوّن القلم؛ عقد فقط،
المضيف خارجًا) — لا مضيف ولا كود ولا نص مضمّن،
ولا يُدّعى أن محرر المضيف أو سطح MCP أو كتابة
ملفاته شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث stagetime وformmorpheus في white_rose لم يجد
شيئًا): ``film.frameeval`` تقييم مفاتيح طبقة،
و``film.toontime`` توقيت أفعال كرتونية،
و``film.xsheet`` ورقة تعريض، و``film.keeplist``
قائمة احتفاظ سبرايت؛ لا شيء قبلها جمّع عقد
المسرح-أولًا كاملًا: مسرح محلي وسطح MCP ورسم
إطارًا بإطار واستيفاء مفاتيح وربط أداء إيمائي
في عقد واحد.

- :func:`stagetime_compile` تجميع العقد.
- :func:`stagetime_at` حالة المسرح عند زمن.
- :func:`stagetime_export_json_text` تصدير JSON.
- :func:`stagetime_export_csv_text` تصدير CSV.
- :func:`stagetime_png_bytes` ورقة زمن مسرح PNG.
- :func:`stagetime_svg_text` أشرطة طبقات SVG.
- :func:`stagetime_chapters_text` فصول الرسومات.
- :func:`stagetime_manifest_text` بيان المسرح.
- البوابة ``stagetime_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, stage, layers, duration_s, fps,
  performances, exports, probes, captions,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف nodemode-dev/formmorpheus
(Apache-2.0 حسب الإدراج، عقد فقط) ومحرره وسطح
MCP وكتابة ملفات المضيف يبقون خارجًا؛ البوابة
تجمّع وتقيّم وتحكم هنا محليًا.
"""

import hashlib
import json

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

CAPABILITY = "film.stagetime"

STAGETIME_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(nodemode-dev/formmorpheus, Apache-2.0 per "
     "listing, 11 stars; local-first stage-first 2D "
     "animation studio -- house pattern contract-only, "
     "host outside, no code or text copied, and a "
     "claimed non-contract licence blocks)"),
    ("stage", "the stage declares id, label and "
     "positive width/height with computed aspect; "
     "local-first is required (a cloud-required or "
     "uploading stage blocks), and the MCP surface "
     "declares unique tool names with destructive "
     "tools requiring confirmation"),
    ("drawings", "frame-by-frame layers declare "
     "drawings at integer frames inside the piece "
     "with positive holds: overlapping holds block, "
     "uncovered frames are measured per layer, a "
     "frame-by-frame layer with no drawings blocks "
     "and thin coverage warns; probes "
     "{layer_id, t_s, expect_drawing} verify the "
     "drawing on stage, stagetime_at is "
     "deterministic and hashed, out-of-range "
     "refused"),
    ("keys", "keyframe layers declare sorted keys "
     "inside the piece with finite x/y/rotation, "
     "positive scale and a known easing; duplicate "
     "key frames block, a single key warns (static), "
     "and position/rotation/scale at any time are "
     "interpolated deterministically (hold, linear "
     "or smoothstep)"),
    ("gesture", "gesture performance binds a "
     "declared layer to a local capture with sample "
     "rate and sample count covering its span and "
     "declared consent: cloud capture or missing "
     "consent blocks, thin sampling warns"),
    ("exports", "exports declare known kinds; an "
     "export fps differing from the stage fps "
     "blocks, a png_sequence must declare every "
     "frame, and a missing mp4/gif export warns"),
    ("totals", "totals are measured: layers, "
     "drawings, keys, drawing coverage, caption "
     "coverage under half blocks and over 4 words/s "
     "warns; report, sheet, SVG, manifest and "
     "export JSON/CSV are compiled deterministically "
     "and hashed"),
)
STAGETIME_STATUSES = ("completed", "failed")
STAGETIME_MAX_ITEMS = 65536
STAGETIME_LAYER_KINDS = ("character", "prop",
                         "background", "effect",
                         "text", "other")
STAGETIME_LAYER_MODES = ("frame_by_frame", "keyframe",
                         "gesture", "mixed")
STAGETIME_EASINGS = ("hold", "linear", "smoothstep")
STAGETIME_EXPORT_KINDS = ("mp4", "gif", "png_sequence",
                          "svg", "other")


def _stagetime_num(value, what):
    what = "stagetime " + what
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % what)
    out = float(value)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("%s must be finite" % what)
    return out


def _union(spans):
    total, cur = 0.0, None
    for start, end in sorted(spans):
        if end <= start:
            continue
        if cur is None or start > cur[1]:
            if cur is not None:
                total += cur[1] - cur[0]
            cur = [start, end]
        else:
            cur[1] = max(cur[1], end)
    if cur is not None:
        total += cur[1] - cur[0]
    return total


def _dups(values):
    seen = {}
    for value in values:
        if value:
            seen[value] = seen.get(value, 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _stagetime_key_at(keys, frame):
    """Interpolated transform at ``frame`` from sorted
    keys (hold/linear/smoothstep by the earlier
    key's easing); deterministic."""
    if not keys:
        return None
    if frame <= keys[0]["frame"]:
        row = keys[0]
        return {"x": row["x"], "y": row["y"],
                "rotation": row["rotation"],
                "scale": row["scale"],
                "from_key": row["frame"],
                "to_key": row["frame"], "mix": 0.0}
    if frame >= keys[-1]["frame"]:
        row = keys[-1]
        return {"x": row["x"], "y": row["y"],
                "rotation": row["rotation"],
                "scale": row["scale"],
                "from_key": row["frame"],
                "to_key": row["frame"], "mix": 1.0}
    for a, b in zip(keys, keys[1:]):
        if a["frame"] <= frame < b["frame"]:
            span = b["frame"] - a["frame"]
            raw = (frame - a["frame"]) / span
            if a["easing"] == "hold":
                mix = 0.0
            elif a["easing"] == "smoothstep":
                mix = raw * raw * (3 - 2 * raw)
            else:
                mix = raw
            return {
                "x": round(a["x"] + (b["x"] - a["x"])
                           * mix, 6),
                "y": round(a["y"] + (b["y"] - a["y"])
                           * mix, 6),
                "rotation": round(
                    a["rotation"]
                    + (b["rotation"] - a["rotation"])
                    * mix, 6),
                "scale": round(
                    a["scale"]
                    + (b["scale"] - a["scale"]) * mix, 6),
                "from_key": a["frame"],
                "to_key": b["frame"],
                "mix": round(mix, 6)}
    return None


def _stagetime_state(req, t_s):
    """Computed stage state at ``t_s``: frame, per
    layer the drawing on stage and interpolated
    transform, gesture sample index, caption word;
    hashed, deterministic."""
    import hashlib as _hashlib
    import json as _json
    frame = int(t_s * req["fps"])
    layer_states = {}
    for row in req["layers"]:
        drawing = None
        for d in row["drawings"]:
            if d["frame"] <= frame < d["frame"] \
                    + d["hold"]:
                drawing = d["id"]
                break
        layer_states[row["id"]] = {
            "mode": row["mode"], "drawing": drawing,
            "transform": _stagetime_key_at(
                row["keys"], frame)}
    gestures = {}
    for perf in req["performances"]:
        if perf["start_s"] <= t_s < perf["end_s"]:
            gestures[perf["layer_id"]] = int(
                (t_s - perf["start_s"])
                * perf["sample_rate"])
    caption = None
    for cap in req["captions"]:
        if cap["start_s"] <= t_s < cap["end_s"]:
            words = cap["words"]
            span = max(cap["end_s"] - cap["start_s"],
                       1e-9)
            idx = min(int((t_s - cap["start_s"]) / span
                          * len(words)),
                      len(words) - 1) if words else -1
            caption = {"word_index": idx,
                       "word": words[idx]
                       if idx >= 0 else ""}
    state = {"t_s": round(t_s, 6), "frame": frame,
             "layers": layer_states,
             "gesture_samples": gestures,
             "caption": caption}
    state["sha256"] = _hashlib.sha256(_json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def stagetime_compile(title, stage, layers,
                      duration_s=None, fps=24,
                      performances=None, exports=None,
                      probes=None, captions=None):
    """Compile a stage-first 2D animation contract:
    a local-first stage with an MCP surface, layers
    animated frame-by-frame (drawings with holds),
    by keyframes (interpolated transforms) or by
    gesture performance, plus declared exports.
    Distinct from frameeval, toontime, xsheet and
    keeplist (see the gate header)."""
    import hashlib as _hashlib
    import json as _json
    if not str(title or "").strip():
        raise ValueError("stagetime title required")
    fps = _stagetime_num(fps, "fps")
    for name, value in (("layers", layers),
                        ("performances", performances),
                        ("exports", exports),
                        ("probes", probes),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > STAGETIME_MAX_ITEMS):
            raise ValueError("stagetime %s must be a list"
                             % name)
    if not isinstance(stage, dict):
        raise ValueError("stagetime stage must be a dict")
    duration = 0.0 if duration_s is None else round(
        _stagetime_num(duration_s, "duration_s"), 6)
    total_frames = int(round(duration * fps)) \
        if duration > 0 and fps > 0 else 0
    mcp = stage.get("mcp") or {}
    if not isinstance(mcp, dict):
        raise ValueError("stagetime mcp must be a dict")
    tools = mcp.get("tools") or []
    if not isinstance(tools, (list, tuple)) \
            or len(tools) > STAGETIME_MAX_ITEMS:
        raise ValueError(
            "stagetime mcp tools must be a list")
    tool_rows, bad_tools, unconfirmed = [], [], []
    for item in tools:
        if not isinstance(item, dict):
            raise ValueError(
                "stagetime mcp tool must be a dict")
        name = str(item.get("name") or "")
        destructive = bool(item.get("destructive"))
        confirm = bool(item.get("requires_confirm",
                                item.get("confirm")))
        if not name:
            bad_tools.append("?")
        if destructive and not confirm:
            unconfirmed.append(name or "?")
        tool_rows.append({"name": name,
                          "destructive": destructive,
                          "requires_confirm": confirm})
    width = _stagetime_num(stage.get("width", 0),
                           "stage width")
    height = _stagetime_num(stage.get("height", 0),
                            "stage height")
    stage_row = {
        "id": str(stage.get("id") or ""),
        "label": str(stage.get("label") or ""),
        "width": width, "height": height,
        "aspect": round(width / height, 6)
        if height > 0 else 0.0,
        "local_first": bool(stage.get("local_first")),
        "cloud_required": bool(
            stage.get("cloud_required")),
        "uploads": bool(stage.get("uploads")),
        "mcp": {"enabled": bool(mcp.get("enabled")),
                "tools": tool_rows}}
    bad_stage = []
    if not stage_row["id"] or width <= 0 or height <= 0:
        bad_stage.append(stage_row["id"] or "?")
    cloud_blocking = bool(
        not stage_row["local_first"]
        or stage_row["cloud_required"]
        or stage_row["uploads"])
    layer_rows, bad_layers, no_drawings = [], [], []
    overlap_holds, thin_coverage, bad_keys = [], [], []
    single_key, unsorted_keys = [], []
    total_drawings = 0
    total_keys = 0
    covered_cells = 0
    for item in layers or []:
        if not isinstance(item, dict):
            raise ValueError(
                "stagetime layer must be a dict")
        lid = str(item.get("id") or "")
        kind = str(item.get("kind") or "") \
            .strip().lower()
        mode = str(item.get("mode") or "") \
            .strip().lower()
        if not lid or kind not in STAGETIME_LAYER_KINDS \
                or mode not in STAGETIME_LAYER_MODES:
            bad_layers.append(lid or "?")
        drawings = item.get("drawings") or []
        keys = item.get("keys") or []
        for name, value in (("drawings", drawings),
                            ("keys", keys)):
            if not isinstance(value, (list, tuple)) \
                    or len(value) > STAGETIME_MAX_ITEMS:
                raise ValueError(
                    "stagetime layer %s must be a list"
                    % name)
        drawing_rows = []
        for d in drawings:
            if not isinstance(d, dict):
                raise ValueError(
                    "stagetime drawing must be a dict")
            frame = int(_stagetime_num(
                d.get("frame"), "drawing frame"))
            hold = int(_stagetime_num(
                d.get("hold", 1), "drawing hold"))
            did = str(d.get("id") or "")
            if not did or hold <= 0 or frame < 0 \
                    or (total_frames
                        and frame >= total_frames):
                bad_layers.append(lid or "?")
            drawing_rows.append({
                "id": did,
                "label": str(d.get("label") or ""),
                "frame": frame, "hold": hold,
                "hash": str(d.get("hash") or "")})
        drawing_rows.sort(key=lambda r: r["frame"])
        covered = 0
        prev_end = None
        for d in drawing_rows:
            if prev_end is not None \
                    and d["frame"] < prev_end:
                overlap_holds.append(
                    "%s:%s" % (lid or "?", d["id"] or "?"))
            end = d["frame"] + d["hold"]
            if total_frames:
                covered += max(
                    0, min(end, total_frames)
                    - max(d["frame"],
                          prev_end or d["frame"]))
            prev_end = max(prev_end or end, end)
        coverage = round(covered / total_frames, 6) \
            if total_frames else 0.0
        if mode in ("frame_by_frame", "mixed") \
                and not drawing_rows:
            no_drawings.append(lid or "?")
        elif mode == "frame_by_frame" \
                and coverage < 0.5:
            thin_coverage.append(lid or "?")
        key_rows = []
        declared_frames = []
        for k in keys:
            if not isinstance(k, dict):
                raise ValueError(
                    "stagetime key must be a dict")
            frame = int(_stagetime_num(
                k.get("frame"), "key frame"))
            easing = str(k.get("easing") or "linear") \
                .strip().lower()
            scale = _stagetime_num(
                k.get("scale", 1.0), "key scale")
            declared_frames.append(frame)
            if easing not in STAGETIME_EASINGS \
                    or scale <= 0 or frame < 0 \
                    or (total_frames
                        and frame >= total_frames):
                bad_keys.append(lid or "?")
            key_rows.append({
                "frame": frame,
                "x": round(_stagetime_num(
                    k.get("x", 0.0), "key x"), 6),
                "y": round(_stagetime_num(
                    k.get("y", 0.0), "key y"), 6),
                "rotation": round(_stagetime_num(
                    k.get("rotation", 0.0),
                    "key rotation"), 6),
                "scale": round(scale, 6),
                "easing": easing})
        if declared_frames != sorted(declared_frames):
            unsorted_keys.append(lid or "?")
        if len(set(declared_frames)) \
                != len(declared_frames):
            bad_keys.append(lid or "?")
        key_rows.sort(key=lambda r: r["frame"])
        if mode in ("keyframe", "mixed") \
                and not key_rows:
            bad_keys.append(lid or "?")
        elif mode == "keyframe" and len(key_rows) == 1:
            single_key.append(lid or "?")
        total_drawings += len(drawing_rows)
        total_keys += len(key_rows)
        covered_cells += covered
        layer_rows.append({
            "id": lid,
            "label": str(item.get("label") or ""),
            "kind": kind, "mode": mode,
            "drawings": drawing_rows,
            "keys": key_rows,
            "drawing_coverage": coverage,
            "covered_frames": covered})
    layer_ids = {r["id"] for r in layer_rows if r["id"]}
    perf_rows, bad_perfs, cloud_perfs = [], [], []
    no_consent, thin_sampling = [], []
    for item in performances or []:
        if not isinstance(item, dict):
            raise ValueError(
                "stagetime performance must be a dict")
        pid = str(item.get("id") or "")
        layer_id = str(item.get("layer_id") or "")
        start = round(_stagetime_num(
            item.get("start_s", 0.0),
            "performance start_s"), 6)
        end = round(_stagetime_num(
            item.get("end_s", 0.0),
            "performance end_s"), 6)
        rate = _stagetime_num(
            item.get("sample_rate", 0),
            "performance sample_rate")
        samples = int(_stagetime_num(
            item.get("samples", 0),
            "performance samples"))
        local = bool(item.get("local", True))
        consent = bool(item.get("consent"))
        if not pid or layer_id not in layer_ids \
                or end <= start or start < 0 \
                or (duration and end > duration) \
                or rate <= 0 or samples <= 0:
            bad_perfs.append(pid or "?")
        if not local or item.get("cloud"):
            cloud_perfs.append(pid or "?")
        if not consent:
            no_consent.append(pid or "?")
        expected = (end - start) * rate
        if expected > 0 and samples < 0.5 * expected:
            thin_sampling.append(pid or "?")
        perf_rows.append({
            "id": pid,
            "label": str(item.get("label") or ""),
            "layer_id": layer_id,
            "start_s": start, "end_s": end,
            "sample_rate": rate, "samples": samples,
            "expected_samples": round(expected, 6),
            "local": local, "consent": consent})
    export_rows, bad_exports, fps_mismatch = [], [], []
    short_sequence = []
    for item in exports or []:
        if not isinstance(item, dict):
            raise ValueError(
                "stagetime export must be a dict")
        eid = str(item.get("id") or "")
        kind = str(item.get("kind") or "") \
            .strip().lower()
        efps = _stagetime_num(
            item.get("fps", fps), "export fps")
        frames = int(_stagetime_num(
            item.get("frames", 0), "export frames"))
        if not eid or kind not in STAGETIME_EXPORT_KINDS:
            bad_exports.append(eid or "?")
        if efps != fps:
            fps_mismatch.append(eid or "?")
        if kind == "png_sequence" and total_frames \
                and frames != total_frames:
            short_sequence.append(eid or "?")
        export_rows.append({
            "id": eid,
            "label": str(item.get("label") or ""),
            "kind": kind, "fps": efps,
            "frames": frames})
    export_kinds = {r["kind"] for r in export_rows}
    missing_movie = not (export_kinds
                         & {"mp4", "gif"})
    bad_format = []
    if fps not in (12, 24, 25, 30, 60):
        bad_format.append("fps")
    if duration <= 0:
        bad_format.append("duration_s")
    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _stagetime_num(scene.get("start_s"),
                               "caption start_s")
        end = _stagetime_num(scene.get("end_s"),
                             "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(scene.get("text") or "")
        words = text.split()
        caption_rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words": words})
        cspans.append((max(start, 0.0),
                       min(end, duration)))
        if start < 0 or end > duration:
            timeline_outside.append(text[:24] or "?")
        if len(words) / (end - start) > 4:
            fast_captions.append(text[:24])

    def _union(spans):
        total, cur = 0.0, None
        for start, end in sorted(spans):
            if end <= start:
                continue
            if cur is None or start > cur[1]:
                if cur is not None:
                    total += cur[1] - cur[0]
                cur = [start, end]
            else:
                cur[1] = max(cur[1], end)
        if cur is not None:
            total += cur[1] - cur[0]
        return total

    def _dups(values):
        seen = {}
        for value in values:
            if value:
                seen[value] = seen.get(value, 0) + 1
        return sorted(k for k, v in seen.items() if v > 1)

    out = {"title": str(title), "stage": stage_row,
           "layers": layer_rows,
           "performances": perf_rows,
           "exports": export_rows,
           "duration_s": duration, "fps": fps,
           "frames": total_frames,
           "probes": [], "captions": caption_rows,
           "stats": {}}
    probe_rows, probe_mismatches = [], []
    probe_unknown = []
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError(
                "stagetime probe must be a dict")
        layer_id = str(probe.get("layer_id") or "")
        t_s = _stagetime_num(probe.get("t_s"),
                             "probe t_s")
        expect = str(probe.get("expect_drawing") or "")
        row = {"layer_id": layer_id,
               "t_s": round(t_s, 6),
               "expect_drawing": expect,
               "passed": False, "drawing": None}
        if layer_id not in layer_ids \
                or t_s < 0 or t_s >= duration:
            probe_unknown.append(layer_id or "?")
        else:
            state = _stagetime_state(out, t_s)
            row["drawing"] = state["layers"][
                layer_id]["drawing"]
            row["passed"] = expect == row["drawing"]
            if not row["passed"]:
                probe_mismatches.append(
                    "%s@%s:%s" % (layer_id, t_s, expect))
        probe_rows.append(row)
    out["probes"] = probe_rows
    drawing_layers = [r for r in layer_rows
                      if r["mode"] in ("frame_by_frame",
                                       "mixed")]
    out["stats"] = {
        "layers": len(layer_rows),
        "drawings": total_drawings,
        "keys": total_keys,
        "performances": len(perf_rows),
        "exports": len(export_rows),
        "mcp_tools": len(tool_rows),
        "duration_s": duration,
        "frames": total_frames,
        "aspect": stage_row["aspect"],
        "drawing_coverage": round(
            covered_cells
            / (len(drawing_layers) * total_frames), 6)
        if drawing_layers and total_frames else 0.0,
        "bad_format": bad_format,
        "bad_stage": sorted(set(bad_stage)),
        "stage_unlabelled": not stage_row["label"],
        "cloud_blocking": cloud_blocking,
        "bad_tools": sorted(set(bad_tools)),
        "duplicate_tools": _dups(
            [r["name"] for r in tool_rows]),
        "unconfirmed_tools": sorted(set(unconfirmed)),
        "mcp_disabled": not stage_row["mcp"]["enabled"],
        "bad_layers": sorted(set(bad_layers)),
        "no_drawings": sorted(set(no_drawings)),
        "overlap_holds": sorted(set(overlap_holds)),
        "thin_coverage": sorted(set(thin_coverage)),
        "bad_keys": sorted(set(bad_keys)),
        "single_key": sorted(set(single_key)),
        "unsorted_keys": sorted(set(unsorted_keys)),
        "bad_perfs": sorted(set(bad_perfs)),
        "cloud_perfs": sorted(set(cloud_perfs)),
        "no_consent": sorted(set(no_consent)),
        "thin_sampling": sorted(set(thin_sampling)),
        "bad_exports": sorted(set(bad_exports)),
        "fps_mismatch": sorted(set(fps_mismatch)),
        "short_sequence": sorted(set(short_sequence)),
        "missing_movie": missing_movie,
        "duplicate_layers": _dups(
            [r["id"] for r in layer_rows]),
        "unlabelled": [r["id"] for r in layer_rows
                       if not r["label"]]
        + [r["id"] for r in perf_rows if not r["label"]],
        "probe_mismatches": probe_mismatches,
        "probe_unknown": sorted(set(probe_unknown)),
        "timeline_outside": sorted(set(timeline_outside)),
        "caption_coverage": round(
            _union(cspans) / duration, 6)
        if duration > 0 else 0.0,
        "fast_captions": fast_captions,
        "no_layers": not layer_rows,
        "ship_ready": bool(
            layer_rows and not bad_format
            and not bad_stage and not cloud_blocking
            and not bad_tools
            and not _dups([r["name"] for r in tool_rows])
            and not unconfirmed
            and not bad_layers and not no_drawings
            and not overlap_holds and not bad_keys
            and not bad_perfs and not cloud_perfs
            and not no_consent
            and not bad_exports and not fps_mismatch
            and not short_sequence
            and not probe_mismatches
            and not probe_unknown
            and not timeline_outside)}
    out["sha256"] = _hashlib.sha256(_json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def stagetime_at(title, stage, layers, t_s, **kwargs):
    """Deterministic stage state at ``t_s``: frame,
    per-layer drawing on stage and interpolated
    transform, gesture sample index and caption
    word, hashed; out-of-range refused."""
    req = stagetime_compile(title, stage, layers,
                            **kwargs)
    t_s = _stagetime_num(t_s, "t_s")
    if t_s < 0 or t_s >= req["duration_s"]:
        raise ValueError(
            "stagetime t_s outside the piece")
    return _stagetime_state(req, t_s)


def stagetime_export_json_text(title, stage, layers,
                               **kwargs):
    """The compiled stage-time contract as
    deterministic JSON."""
    import json as _json
    req = stagetime_compile(title, stage, layers,
                            **kwargs)
    return _json.dumps(req, sort_keys=True, indent=2) + "\n"


def stagetime_export_csv_text(title, stage, layers,
                              **kwargs):
    """One CSV row per layer in stage order."""
    req = stagetime_compile(title, stage, layers,
                            **kwargs)
    lines = ["index,id,kind,mode,drawings,keys,"
             "drawing_coverage"]
    for i, r in enumerate(req["layers"]):
        lines.append("%d,%s,%s,%s,%d,%d,%.6f" % (
            i, r["id"], r["kind"], r["mode"],
            len(r["drawings"]), len(r["keys"]),
            r["drawing_coverage"]))
    return "\n".join(lines) + "\n"


def stagetime_chapters_text(title, stage, layers,
                            **kwargs):
    """Chapter lines at each drawing's frame time on
    the first frame-by-frame layer, else each
    layer's first key."""
    req = stagetime_compile(title, stage, layers,
                            **kwargs)
    lines = []
    for r in req["layers"]:
        marks = [(d["frame"], d["id"])
                 for d in r["drawings"]] or \
            [(k["frame"], "key") for k in r["keys"]]
        for frame, mark in marks[:8]:
            start = frame / req["fps"] if req["fps"] \
                else 0.0
            lines.append("%02d:%02d %s %s frame %d"
                         % (int(start) // 60,
                            int(start) % 60, r["id"],
                            mark, frame))
    return "\n".join(lines) + "\n"


def stagetime_manifest_text(title, stage, layers,
                            **kwargs):
    """Manifest: stage, layers, coverage, hash."""
    req = stagetime_compile(title, stage, layers,
                            **kwargs)
    st = req["stats"]
    return ("stagetime %s\n"
            "stage %s %gx%g aspect %.3f local-first %s "
            "mcp tools %d duration %.1fs frames %d\n"
            "layers %d drawings %d keys %d coverage "
            "%.0f%% performances %d exports %s "
            "captions %.0f%%\n"
            "ship_ready %s sha256 %s\n"
            % (req["title"], req["stage"]["id"],
               req["stage"]["width"],
               req["stage"]["height"], st["aspect"],
               req["stage"]["local_first"],
               st["mcp_tools"], req["duration_s"],
               req["frames"], st["layers"],
               st["drawings"], st["keys"],
               100 * st["drawing_coverage"],
               st["performances"],
               ",".join("%s:%s" % (r["id"], r["kind"])
                        for r in req["exports"]),
               100 * st["caption_coverage"],
               st["ship_ready"], req["sha256"]))


def stagetime_png_bytes(title, stage, layers, **kwargs):
    """Stage-time sheet: one row per layer, drawing
    holds as bars over the piece, key ticks, and the
    mid-piece stage state."""
    import io as _io
    from PIL import Image, ImageDraw
    req = stagetime_compile(title, stage, layers,
                            **kwargs)
    st = req["stats"]
    rows = max(len(req["layers"]), 1)
    img = Image.new("RGB", (1100, 250 + rows * 30),
                    (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "stagetime %s: stage %s %gx%g coverage "
              "%.0f%% ship %s"
              % (req["title"], req["stage"]["id"],
                 req["stage"]["width"],
                 req["stage"]["height"],
                 100 * st["drawing_coverage"],
                 st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "layers %d drawings %d keys %d frames %d "
              "captions %.0f%%"
              % (st["layers"], st["drawings"],
                 st["keys"], req["frames"],
                 100 * st["caption_coverage"]),
              fill=(200, 210, 230))
    colours = {"frame_by_frame": (53, 165, 140),
               "keyframe": (233, 196, 106),
               "gesture": (120, 170, 240),
               "mixed": (200, 130, 220)}
    total = max(req["frames"], 1)
    for i, r in enumerate(req["layers"]):
        y = 80 + i * 30
        draw.text((30, y + 5), "%s %s" % (
            r["id"][:10], r["mode"][:10]),
            fill=(200, 210, 230))
        draw.rectangle([230, y, 760, y + 24],
                       fill=(52, 56, 72))
        for d in r["drawings"]:
            x0 = 230 + 530 * d["frame"] / total
            x1 = 230 + 530 * min(
                d["frame"] + d["hold"], total) / total
            draw.rectangle([x0, y + 3, max(x1, x0 + 2),
                            y + 21],
                           fill=colours.get(
                               r["mode"], (90, 90, 105)))
        for k in r["keys"]:
            x = 230 + 530 * k["frame"] / total
            draw.line([x, y, x, y + 24],
                      fill=(240, 240, 245))
        draw.text((775, y + 5), "%s cov %.0f%%" % (
            (r["label"] or r["id"])[:16],
            100 * r["drawing_coverage"]),
            fill=(200, 210, 230))
    y = 96 + rows * 30
    state = _stagetime_state(
        req, req["duration_s"] / 2.0) \
        if req["duration_s"] > 0 else {
            "frame": None, "layers": {}}
    draw.text((30, y),
              "mid frame %s drawings %s"
              % (state["frame"],
                 ",".join(
                     "%s:%s" % (lid, s["drawing"])
                     for lid, s in
                     state["layers"].items())),
              fill=(180, 240, 200))
    draw.text((30, y + 24),
              "performances %s exports %s"
              % (",".join("%s->%s" % (r["id"],
                                      r["layer_id"])
                          for r in req["performances"]),
                 ",".join("%s:%s" % (r["id"], r["kind"])
                          for r in req["exports"])),
              fill=(180, 240, 200))
    draw.text((30, y + 66), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def stagetime_svg_text(title, stage, layers, **kwargs):
    """Layer drawing-hold bars and key ticks as SVG."""
    req = stagetime_compile(title, stage, layers,
                            **kwargs)
    colours = {"frame_by_frame": "#35a58c",
               "keyframe": "#e9c46a",
               "gesture": "#78aaf0",
               "mixed": "#c882dc"}
    rows = max(len(req["layers"]), 1)
    height = 120 + rows * 34
    total = max(req["frames"], 1)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="%d">' % height,
           '<rect width="1100" height="%d" '
           'fill="#181820"/>' % height]
    for i, r in enumerate(req["layers"]):
        y = 30 + i * 34
        out.append(
            '<rect id="layer-%s" x="230" y="%d" '
            'width="530" height="26" fill="#343848"/>'
            % (r["id"], y))
        for d in r["drawings"]:
            x = 230 + 530 * d["frame"] / total
            w = max(530 * d["hold"] / total, 2)
            out.append(
                '<rect x="%.1f" y="%d" width="%.1f" '
                'height="20" fill="%s"/>'
                % (x, y + 3, w,
                   colours.get(r["mode"], "#5a5a69")))
        for k in r["keys"]:
            x = 230 + 530 * k["frame"] / total
            out.append(
                '<line x1="%.1f" y1="%d" x2="%.1f" '
                'y2="%d" stroke="#f0f0f5"/>'
                % (x, y, x, y + 26))
        out.append('<text x="30" y="%d" fill="#c8d2e6" '
                   'font-size="12">%s %s</text>'
                   % (y + 17, r["id"], r["mode"]))
        out.append('<text x="775" y="%d" fill="#c8d2e6" '
                   'font-size="12">%s</text>'
                   % (y + 17, r["label"] or r["id"]))
    out.append(
        '<text x="30" y="%d" fill="#b4f0c8" '
        'font-size="13">stagetime %s: %d layers, %d '
        'drawings, %d keys, coverage %.0f%%</text>'
        % (height - 24, req["title"],
           req["stats"]["layers"],
           req["stats"]["drawings"],
           req["stats"]["keys"],
           100 * req["stats"]["drawing_coverage"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _stagetime_kwargs(d):
    return {"duration_s": d.get("duration_s"),
            "fps": d.get("fps", 24),
            "performances": d.get("performances"),
            "exports": d.get("exports"),
            "probes": d.get("probes"),
            "captions": d.get("captions")}


def _stagetime_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("stagetime-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("stagetime-licence", "error",
            "licence %r is not contract-only "
            "(nodemode-dev/formmorpheus, Apache-2.0 "
            "per listing, stage-first 2D animation "
            "contract; house pattern contract-only, "
            "host outside, no code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = stagetime_compile(
            d.get("title"), d.get("stage"),
            d.get("layers"), **_stagetime_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("stagetime-invalid-input", "error", str(exc),
            "declare a stage the compiler can hold",
            "storyboard")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"layers": st["layers"],
                 "drawings": st["drawings"],
                 "keys": st["keys"],
                 "drawing_coverage":
                     st["drawing_coverage"],
                 "frames": proof["frames"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_layers"]:
            add("stagetime-empty", "error",
                "stage layers must be declared",
                "declare the layers on stage",
                "storyboard")
        if st["bad_format"]:
            add("stagetime-format", "error",
                "declared format %s is not sane"
                % (st["bad_format"],),
                "fps 12|24|25|30|60, positive duration",
                "storyboard")
        if st["duplicate_layers"] \
                or st["duplicate_tools"]:
            add("stagetime-duplicate-id", "error",
                "duplicate layer/tool %s %s"
                % (st["duplicate_layers"],
                   st["duplicate_tools"]),
                "one id per row", "stage")
        if st["bad_stage"] or st["cloud_blocking"] \
                or st["bad_tools"] \
                or st["unconfirmed_tools"]:
            add("stagetime-stage", "error",
                "bad stage %s, stage not local-first "
                "or cloud-required/uploading, bad MCP "
                "tool %s, or destructive MCP tool "
                "without confirmation %s"
                % (st["bad_stage"], st["bad_tools"],
                   st["unconfirmed_tools"]),
                "local-first stage, confirmed "
                "destructive tools", "stage")
        if st["bad_layers"] or st["no_drawings"] \
                or st["overlap_holds"]:
            add("stagetime-drawings", "error",
                "bad layer/drawing %s, frame-by-frame "
                "layer without drawings %s, or "
                "overlapping holds %s"
                % (st["bad_layers"], st["no_drawings"],
                   st["overlap_holds"]),
                "drawings inside the piece, holds "
                "that tile", "drawings")
        if st["bad_keys"]:
            add("stagetime-keys", "error",
                "bad keyframe layer %s (duplicate or "
                "outside key frame, unknown easing, "
                "non-positive scale, or keyframe "
                "layer without keys)"
                % (st["bad_keys"],),
                "sorted keys inside the piece with "
                "known easing", "keys")
        if st["bad_perfs"] or st["cloud_perfs"] \
                or st["no_consent"]:
            add("stagetime-gesture", "error",
                "bad gesture performance %s, cloud "
                "capture %s, or missing consent %s"
                % (st["bad_perfs"], st["cloud_perfs"],
                   st["no_consent"]),
                "local consented capture bound to a "
                "declared layer", "gesture")
        if st["bad_exports"] or st["fps_mismatch"] \
                or st["short_sequence"]:
            add("stagetime-exports", "error",
                "bad export %s, export fps differs "
                "from stage fps %s, or png_sequence "
                "missing frames %s"
                % (st["bad_exports"],
                   st["fps_mismatch"],
                   st["short_sequence"]),
                "exports at stage fps, full sequence",
                "exports")
        if st["probe_unknown"]:
            add("stagetime-unknown-probe", "error",
                "unknown probe layer/time %s"
                % (st["probe_unknown"],),
                "probe declared layers inside the "
                "piece", "drawings")
        if st["probe_mismatches"]:
            add("stagetime-probe-mismatch", "error",
                "probe drawing on stage differs: %s"
                % (st["probe_mismatches"],),
                "fix drawings or the probe; "
                "evaluation is deterministic",
                "drawings")
        if st["timeline_outside"]:
            add("stagetime-timeline-outside", "error",
                "caption outside the %.3fs piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep captions inside the piece",
                "totals")
        if st["caption_coverage"] < 0.5:
            add("stagetime-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "piece" % (100 * st["caption_coverage"],),
                "caption at least half the piece",
                "totals")
        if st["thin_coverage"]:
            add("stagetime-thin-coverage", "warning",
                "frame-by-frame layer(s) cover under "
                "half the piece: %s"
                % (st["thin_coverage"],),
                "draw the layer through the piece",
                "drawings")
        if st["single_key"]:
            add("stagetime-single-key", "warning",
                "keyframe layer(s) with a single key "
                "(static): %s" % (st["single_key"],),
                "add a second key or declare it "
                "frame-by-frame", "keys")
        if st["unsorted_keys"]:
            add("stagetime-unsorted-keys", "warning",
                "keys declared out of frame order: %s"
                % (st["unsorted_keys"],),
                "declare keys in frame order", "keys")
        if st["thin_sampling"]:
            add("stagetime-thin-sampling", "warning",
                "gesture capture under half the "
                "expected samples: %s"
                % (st["thin_sampling"],),
                "capture at the declared rate",
                "gesture")
        if st["missing_movie"]:
            add("stagetime-missing-movie", "warning",
                "no mp4/gif export declared",
                "export a movie alongside sequences",
                "exports")
        if st["mcp_disabled"]:
            add("stagetime-mcp-disabled", "warning",
                "MCP surface disabled on the stage",
                "enable MCP or drop the tools",
                "stage")
        if st["stage_unlabelled"] or st["unlabelled"]:
            add("stagetime-unlabelled", "warning",
                "unlabelled stage/layer/performance "
                "%s" % (st["unlabelled"],),
                "label the stage and every layer",
                "stage")
        if st["fast_captions"]:
            add("stagetime-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "totals")
        if complete:
            if rendered != proof:
                add("stagetime-rendered-mismatch",
                    "error",
                    "rendered stagetime compile differs "
                    "from stagetime_compile output",
                    "ship stagetime_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in STAGETIME_STATUSES:
        add("stagetime-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("stagetime-output-failed", "error",
            "stagetime marked failed",
            "recompile the stage; do not ship",
            "declared")
    return findings, complete, verified, facts


def _stagetime_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'stagetime', raw, accepted, errors_first=True)


def _stagetime_evaluate(d):
    return _gate_evaluate(_stagetime_raw_findings,
                          _stagetime_apply_accepted, d)


def _stagetime_normalise(d):
    return _gate_normalise(
        d, 'stagetime',
        ('board', 'licence', 'title', 'stage',
         'layers'),
        _stagetime_kwargs)


def stagetime_plan(d):
    """Plan the stagetime gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "stage", "layers", "duration_s", "fps",
    "performances", "exports", "probes", "captions",
    "rendered": <stagetime_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("stagetime", _stagetime_normalise,
                      _stagetime_evaluate, d)


def stagetime_check(plan):
    """Validate a :func:`stagetime_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("stagetime", "a",
                       _stagetime_evaluate,
                       stagetime_coverage, plan)


def stagetime_report(plan):
    """Gate result + per-code counts for one film."""
    return _gate_report(stagetime_check, stagetime_text,
                        plan)


def stagetime_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("stagetime", stagetime_check, plan)


def stagetime_coverage():
    """The seven stagetime guarantees, all enforced,
    plus honest pipeline coverage: White Rose compiles
    and evaluates the declared stage-first contract
    itself (local-first stage and MCP surface,
    frame-by-frame drawing coverage, keyframe
    interpolation, gesture performance); the
    nodemode-dev/formmorpheus host editor/studio
    (Apache-2.0 per listing, contract only), its MCP
    surface operation and host file write stay
    outside."""
    return _gate_coverage(
        STAGETIME_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('stage', 'covered',
          'local-first stage, MCP tools'),
         ('drawings', 'covered',
          'frame-by-frame holds, coverage'),
         ('keys', 'covered',
          'keyframe interpolation, easing'),
         ('gesture', 'covered',
          'local consented performance'),
         ('exports', 'covered',
          'stage fps, full sequence'),
         ('totals', 'covered',
          'measured totals, captions')])


def _handler(payload):
    """حكم film.stagetime على حزمة معلنة.

    بحمولة فيها title وstage وlayers بلا rendered
    يُجمَّع العقد هنا أولًا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("stagetime needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("stage") is None \
                or bundle.get("layers") is None:
            raise ValueError(
                "stagetime needs rendered, or "
                "title+stage+layers")
        bundle["rendered"] = stagetime_compile(
            bundle["title"], bundle["stage"],
            bundle["layers"], **_stagetime_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = stagetime_report(stagetime_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد زمن المسرح للرسوم ثنائية "
        "الأبعاد: مسرح محلي أولا بأبعاد ونسبة "
        "محسوبة وسطح MCP بأدوات فريدة والمدمرة "
        "تحتاج تأكيدا والسحابة والرفع يحظران، "
        "وطبقات رسم إطارا بإطار بحجز يغطي القطعة "
        "بلا تداخل وتغطية مقاسة، ومفاتيح حركة "
        "مرتبة بتخفيف معروف واستيفاء حتمي للموضع "
        "والدوران والحجم، وأداء إيمائي محلي "
        "بموافقة وعينات تغطي مداه، وتصديرات بمعدل "
        "المسرح وتسلسل صور كامل، ومجسات رسم على "
        "المسرح تتحقق ضد المحسوب، وورقة PNG "
        "وأشرطة SVG وفصول وبيان وتصدير JSON وCSV "
        "قبل الشحن (stagetime stage-first local "
        "frame-by-frame drawings holds keyframe "
        "interpolation gesture performance MCP "
        "exports ship auditable)",
        "board{name}, licence, title, stage, "
        "layers, duration_s?, fps?, performances?, "
        "exports?, probes?, captions?, rendered? "
        "| title+stage+layers, accepted?"),
}
