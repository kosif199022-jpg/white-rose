"""بوابة تقييم الإطار (film.frameeval).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``frameeval`` في القلم الحي (run163): عقد
تقييم إطار نقي لوثيقة طبقات معلنة — طبقات بمعرف
ووسم ونوع (normal/guide/mask/masked/folder/
motion_guide/audio/camera) وظهور وإطارات
مفتاحية (frame/x/y/scale/rotation/opacity/
easing) — حالة أي إطار دالة حتمية نقية من
الوثيقة: المرئي القابل للرسم (normal/masked)
يُستوفى بين إطاراته بتخفيف المقطع (hold خطوة،
ease_in/ease_out/ease_in_out منحنى، linear
دقيق) وترتيب إدخال الإطارات لا يهم، والدليل
وخط الحركة والمجلد والصوت والكاميرا خارج
مجموعة الرسم، والقناع يُدرج ولا يُرسم أبدًا،
والمقنّعة بلا قناع سابق تحظر، ومجسّات معلنة
(إطار + معرفات متوقعة مرئية) تُتحقق ضد
المجموعة المقيّمة فعليًا وأي اختلاف أو مرجع
مجهول أو إطار خارج القطعة يحظر، وتكرار
التقييم يعطي حالة مطابقة بالبايت والهاش،
وتغطية تعليقات مقاسة. نموذج storytold/anicraft
مدروس منها (MIT OR Apache-2.0، نموذج تقييم
إطار بدالة نقية والوقت دالة في الوثيقة
والإطار كما دوّن القلم؛ عقد فقط، المضيف
خارجًا) — لا مضيف ولا كود ولا نص مضمّن، ولا
يُدّعى أن مُصيِّر المضيف أو كتابة ملفاته شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث frameeval وanicraft في white_rose
لم يجد شيئًا): ``film.codeframe`` تقرير دعم
مشاهد كود أولًا وتكافؤ معاينة/تصدير، وطبقات
layerforge/inklayer أكوام طبقات، وxsheet
أوراق تعريض؛ لا شيء قبلها عقد تقييم إطار
نقي بوثيقة طبقات وإطارات مفتاحية وتخفيفات
ومجسّات مرئية متحققة.

- :func:`frameeval_compile` تجميع الوثيقة.
- :func:`frameeval_at` حالة إطار مقيّمة.
- :func:`frameeval_export_json_text` تصدير JSON.
- :func:`frameeval_export_csv_text` تصدير CSV.
- :func:`frameeval_png_bytes` ورقة طبقات PNG.
- :func:`frameeval_svg_text` كتل طبقات SVG.
- :func:`frameeval_chapters_text` تقرير طبقات
  markdown مجمع بالأنواع.
- :func:`frameeval_manifest_text` بيان الطبقات.
- البوابة ``frameeval_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, layers, duration_s, format,
  project_format, probes, captions, fps, width,
  height, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف anicraft (MIT OR Apache-2.0،
عقد فقط) ومُصيِّره وكتابة ملفات المضيف
يبقون خارجًا؛ البوابة تجمّع وتقيّم وتحكم هنا
محليًا.
"""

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

CAPABILITY = "film.frameeval"

FRAMEEVAL_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (storytold/anicraft, MIT OR "
     "Apache-2.0; pure-function frame evaluation "
     "model, time treated as a function of the "
     "document and frame; house pattern "
     "contract-only, host outside, no code or "
     "text copied, and a claimed non-contract "
     "licence blocks)"),
    ("layers", "every layer is declared with "
     "id, label, kind, visibility and keyframes "
     "carrying frame, x, y, scale, rotation, "
     "opacity and easing; duplicate layer ids, "
     "duplicate keyframe frames and malformed "
     "layers block, unlabelled layers, layers "
     "with no keyframes and invisible normal "
     "layers warn"),
    ("kinds", "layer kinds are normal, guide, "
     "mask, masked, folder, motion_guide, audio "
     "or camera, against a declared export "
     "format mp4/mov/webm/gif/png and the "
     "project format; unknown kinds, easings, "
     "formats and probe references block, guide, "
     "motion-guide, folder, audio and camera "
     "layers never enter the render set, mask "
     "layers are listed as masks and never "
     "drawn, and a masked layer with no "
     "preceding mask blocks"),
    ("evaluation", "evaluating a frame is a "
     "pure function of the declared document: "
     "each visible renderable layer's transform "
     "is interpolated deterministically between "
     "its keyframes with the segment easing "
     "applied (hold steps, ease_in, ease_out "
     "and ease_in_out curve, linear is exact), "
     "keyframe input order does not matter, and "
     "repeating an evaluation yields a "
     "byte-identical state with the same hash"),
    ("probes", "declared probes name a frame "
     "and the layer ids expected visible there; "
     "every probe is verified against the "
     "actually evaluated visible set and any "
     "mismatch, unknown probe reference or "
     "probe frame outside the piece blocks, so "
     "the declared picture cannot drift from "
     "the evaluated one unnoticed"),
    ("coverage", "totals are measured, not "
     "asserted: layers, keyframes, renderable, "
     "guide, mask, masked, folder, audio and "
     "camera counts, probes passed and failed, "
     "fps, width, height and the total frame "
     "count round(duration*fps), with kind and "
     "easing mixes and per-kind rollups"),
    ("exports", "timeline bounds and caption "
     "coverage and reading speed are measured, "
     "captions under half block; the layer "
     "report grouped by kind, sheet, SVG, "
     "manifest and export JSON/CSV are compiled "
     "deterministically and hashed"),
)
FRAMEEVAL_STATUSES = ("completed", "failed")
FRAMEEVAL_MAX_LAYERS = 65536
FRAMEEVAL_FORMATS = ("mp4", "mov",
                     "webm", "gif", "png")
FRAMEEVAL_KINDS = ("normal", "guide", "mask",
                   "masked", "folder",
                   "motion_guide", "audio",
                   "camera")
FRAMEEVAL_RENDERABLE = ("normal", "masked")
FRAMEEVAL_EXCLUDED = ("guide", "motion_guide",
                      "folder", "audio", "camera")
FRAMEEVAL_EASINGS = ("linear", "ease_in",
                     "ease_out", "ease_in_out",
                     "hold")


def _num(value, what):
    if isinstance(value, bool)             or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(
            "%s must be a finite number" % what)
    return number


def _state(rows, frame):
    """Pure evaluated state at one frame."""
    import hashlib as _hashlib
    import json as _json

    def _ease(easing, t):
        if easing == "hold":
            return 0.0
        if easing == "ease_in":
            return t * t
        if easing == "ease_out":
            return 1.0 - (1.0 - t) * (1.0 - t)
        if easing == "ease_in_out":
            if t < 0.5:
                return 2.0 * t * t
            return 1.0 - 2.0 * (1.0 - t) * (1.0 - t)
        return t

    drawn, masks, excluded = [], [], []
    for row in rows:
        kind = row["kind"]
        if kind in FRAMEEVAL_EXCLUDED:
            excluded.append(row["id"])
            continue
        if kind == "mask":
            if row["visible"]:
                masks.append(row["id"])
            continue
        if kind not in FRAMEEVAL_RENDERABLE \
                or not row["visible"] \
                or not row["keyframes"]:
            continue
        keys = row["keyframes"]
        if frame <= keys[0]["frame"]:
            cur = dict(keys[0])
        elif frame >= keys[-1]["frame"]:
            cur = dict(keys[-1])
        else:
            cur = dict(keys[-1])
            for first, second in zip(keys, keys[1:]):
                if first["frame"] <= frame \
                        < second["frame"]:
                    span = second["frame"] \
                        - first["frame"]
                    t = (frame - first["frame"]) / span
                    eased = _ease(
                        first["easing"], t)
                    cur = {"frame": frame}
                    for field in ("x", "y", "scale",
                                  "rotation",
                                  "opacity"):
                        cur[field] = round(
                            first[field]
                            + (second[field]
                               - first[field]) * eased,
                            6)
                    cur["easing"] = first["easing"]
                    break
        drawn.append({
            "id": row["id"], "label": row["label"],
            "kind": kind, "frame": frame,
            "x": round(cur["x"], 6),
            "y": round(cur["y"], 6),
            "scale": round(cur["scale"], 6),
            "rotation": round(cur["rotation"], 6),
            "opacity": round(cur["opacity"], 6)})
    state = {"frame": frame, "layers": drawn,
             "visible": [r["id"] for r in drawn],
             "masks": masks, "excluded": excluded}
    state["sha256"] = _hashlib.sha256(_json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def frameeval_compile(title, layers, duration_s,
                      format="mp4",
                      project_format="frame-doc",
                      probes=None,
                      captions=None, fps=30,
                      width=1080, height=1920):
    """Compile a declared frame-evaluation document.

    Searched first: codeframe holds code-first
    scene preview/export parity, layerforge and
    inklayer hold layer stacks, and xsheet holds
    exposure sheets, but nothing held a pure
    frame-evaluation contract: a declared layer
    document (normal, guide, mask, masked,
    folder, motion_guide, audio, camera) whose
    visible renderable transforms at any frame
    are a deterministic function of its
    keyframes and easings, with guide, motion-
    guide, folder, audio and camera layers kept
    out of the render set, masks listed but
    never drawn, masked layers requiring a
    preceding mask, and declared probes
    verified against the evaluated visible set.
    Structural problems raise; contract
    violations are measured. Duplicate ids,
    duplicate keyframe frames, keyframes or
    probes outside the piece, unknown kinds,
    easings or probe references, masked layers
    without a mask and probe mismatches block;
    unlabelled layers, layers with no
    keyframes and invisible normal layers
    warn."""
    import hashlib as _hashlib
    if not isinstance(title, str) or not title.strip():
        raise ValueError("frameeval title required")
    duration = _num(duration_s,
                              "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    for name, value in (("layers", layers),
                        ("probes", probes),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > FRAMEEVAL_MAX_LAYERS):
            raise ValueError("%s must be a list" % name)
    fmt = str(format or "").strip().lower()
    project = str(project_format or "").strip()
    bad_format = [] if fmt in FRAMEEVAL_FORMATS \
        else [fmt or "?"]
    if not project:
        bad_format.append("project:?")
    fps_n = _num(fps, "fps")
    width_n = _num(width, "width")
    height_n = _num(height, "height")
    if fps_n < 1 or fps_n > 240 \
            or fps_n != int(fps_n):
        bad_format.append("fps:%s" % (fps,))
    if width_n < 16 or width_n > 16384 \
            or width_n != int(width_n):
        bad_format.append("width:%s" % (width,))
    if height_n < 16 or height_n > 16384 \
            or height_n != int(height_n):
        bad_format.append("height:%s" % (height,))
    total_frames = int(round(duration * fps_n)) \
        if fps_n == int(fps_n) and fps_n >= 1 else 0

    rows, bad_layers = [], []
    duplicate_keyframes, keyframes_outside = [], []
    for layer in layers or []:
        if not isinstance(layer, dict):
            raise ValueError("layer must be a dict")
        iid = str(layer.get("id") or "").strip()
        label = str(layer.get("label")
                    or layer.get("title") or "").strip()
        kind = str(layer.get("kind") or "") \
            .strip().lower().replace("-", "_") \
            .replace(" ", "_")
        visible = layer.get("visible", True)
        raw_keys = layer.get("keyframes") or []
        if not isinstance(raw_keys, (list, tuple)):
            raise ValueError("keyframes must be a list")
        keys, bad = [], bool(
            not iid or kind not in FRAMEEVAL_KINDS
            or not isinstance(visible, bool))
        seen_frames = {}
        for key in raw_keys:
            if not isinstance(key, dict):
                raise ValueError(
                    "keyframe must be a dict")
            frame_n = _num(
                key.get("frame"), "keyframe frame")
            easing = str(key.get("easing")
                         or "linear").strip().lower() \
                .replace("-", "_").replace(" ", "_")
            entry = {
                "frame": int(frame_n)
                if frame_n == int(frame_n) else frame_n,
                "x": round(_num(
                    key.get("x", 0), "keyframe x"), 6),
                "y": round(_num(
                    key.get("y", 0), "keyframe y"), 6),
                "scale": round(_num(
                    key.get("scale", 1),
                    "keyframe scale"), 6),
                "rotation": round(_num(
                    key.get("rotation", 0),
                    "keyframe rotation"), 6),
                "opacity": round(_num(
                    key.get("opacity", 1),
                    "keyframe opacity"), 6),
                "easing": easing}
            if frame_n != int(frame_n) \
                    or easing not in FRAMEEVAL_EASINGS \
                    or entry["scale"] <= 0 \
                    or not 0.0 <= entry["opacity"] <= 1.0:
                bad = True
            if int(frame_n) == frame_n:
                seen_frames[int(frame_n)] = \
                    seen_frames.get(int(frame_n), 0) + 1
                if not 0 <= int(frame_n) < total_frames:
                    keyframes_outside.append(
                        "%s@%d" % (iid or "?",
                                   int(frame_n)))
            keys.append(entry)
        for frame_i, count in sorted(seen_frames.items()):
            if count > 1:
                duplicate_keyframes.append(
                    "%s@%d" % (iid or "?", frame_i))
        keys.sort(key=lambda k: k["frame"])
        if bad:
            bad_layers.append(iid or "?")
        rows.append({
            "id": iid, "label": label, "kind": kind,
            "visible": bool(visible),
            "keyframes": keys})
    ids = {r["id"] for r in rows if r["id"]}
    masked_without_mask, seen_mask = [], False
    for row in rows:
        if row["kind"] == "mask":
            seen_mask = True
        elif row["kind"] == "masked" and not seen_mask:
            masked_without_mask.append(row["id"])

    probe_rows, probe_unknown = [], []
    probe_mismatches, probe_outside = [], []
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError("probe must be a dict")
        frame_n = _num(
            probe.get("frame"), "probe frame")
        expect = probe.get("expect_visible") or []
        if not isinstance(expect, (list, tuple)):
            raise ValueError(
                "expect_visible must be a list")
        expect_ids = [str(v or "").strip()
                      for v in expect]
        for ref in expect_ids:
            if ref not in ids:
                probe_unknown.append(ref or "?")
        frame_i = int(frame_n) \
            if frame_n == int(frame_n) else -1
        inside = 0 <= frame_i < total_frames
        if not inside:
            probe_outside.append(str(probe.get("frame")))
        actual = _state(rows, frame_i)[
            "visible"] if inside else []
        passed = bool(inside
                      and sorted(expect_ids)
                      == sorted(actual))
        if inside and not passed:
            probe_mismatches.append(frame_i)
        probe_rows.append({
            "frame": frame_i,
            "expect_visible": sorted(expect_ids),
            "actual_visible": actual,
            "passed": passed})

    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _num(scene.get("start_s"),
                               "caption start_s")
        end = _num(scene.get("end_s"),
                             "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(scene.get("text") or "").strip()
        if start < 0 or end > duration + 1e-9:
            timeline_outside.append(text[:24] or "?")
        wps = len(text.split()) / (end - start)
        caption_rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words_per_s": round(wps, 6)})
        cspans.append((start, end))
        if wps > 4.0:
            fast_captions.append(text[:24])

    def _union(spans):
        covered, cur = 0.0, None
        for start, end in sorted(spans):
            start = max(0.0, start)
            end = min(duration, end)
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
        return covered

    def _dups(values):
        seen = {}
        for value in values:
            if value:
                seen[value] = seen.get(value, 0) + 1
        return sorted(k for k, v in seen.items()
                      if v > 1)

    def _mix(rows_, key):
        out = {}
        for row in rows_:
            if row[key]:
                out[row[key]] = out.get(row[key], 0) + 1
        return dict(sorted(out.items()))

    kind_rollup = {}
    for kind in FRAMEEVAL_KINDS:
        mine = [r for r in rows if r["kind"] == kind]
        if mine:
            kind_rollup[kind] = {
                "layers": len(mine),
                "keyframes": sum(
                    len(r["keyframes"]) for r in mine),
                "visible": sum(
                    1 for r in mine if r["visible"])}
    labels_by_text = {}
    for row in rows:
        if row["label"]:
            labels_by_text.setdefault(
                row["label"].lower(), []).append(
                    row["id"])
    easing_mix = {}
    for row in rows:
        for key in row["keyframes"]:
            easing_mix[key["easing"]] = \
                easing_mix.get(key["easing"], 0) + 1
    duplicate_layers = _dups([r["id"] for r in rows])
    probes_passed = sum(
        1 for r in probe_rows if r["passed"])
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "format": fmt,
        "project_format": project,
        "fps": int(fps_n),
        "width": int(width_n),
        "height": int(height_n),
        "total_frames": total_frames,
        "layers": rows,
        "probes": probe_rows,
        "captions": caption_rows,
        "stats": {
            "layers": len(rows),
            "keyframes": sum(
                len(r["keyframes"]) for r in rows),
            "renderable": sum(
                1 for r in rows
                if r["kind"] in FRAMEEVAL_RENDERABLE),
            "guides": sum(
                1 for r in rows
                if r["kind"] in ("guide",
                                 "motion_guide")),
            "masks": sum(
                1 for r in rows if r["kind"] == "mask"),
            "masked": sum(
                1 for r in rows
                if r["kind"] == "masked"),
            "folders": sum(
                1 for r in rows
                if r["kind"] == "folder"),
            "audio": sum(
                1 for r in rows if r["kind"] == "audio"),
            "cameras": sum(
                1 for r in rows
                if r["kind"] == "camera"),
            "probes": len(probe_rows),
            "probes_passed": probes_passed,
            "probes_failed": len(probe_rows)
                - probes_passed,
            "total_frames": total_frames,
            "expected_frames": total_frames,
            "kind_mix": _mix(rows, "kind"),
            "easing_mix": dict(sorted(
                easing_mix.items())),
            "kind_rollup": kind_rollup,
            "masked_without_mask":
                masked_without_mask,
            "probe_mismatches": probe_mismatches,
            "probe_unknown": sorted(set(probe_unknown)),
            "probe_outside": probe_outside,
            "bad_format": bad_format,
            "bad_layers": sorted(set(bad_layers)),
            "duplicate_layers": duplicate_layers,
            "duplicate_keyframes":
                duplicate_keyframes,
            "keyframes_outside": keyframes_outside,
            "timeline_outside": sorted(
                set(timeline_outside)),
            "unlabelled": [r["id"] for r in rows
                           if not r["label"]],
            "duplicate_label_text": {
                k: v for k, v in sorted(
                    labels_by_text.items())
                if len(v) > 1},
            "no_keyframes": [
                r["id"] for r in rows
                if not r["keyframes"]],
            "invisible_normal": [
                r["id"] for r in rows
                if r["kind"] == "normal"
                and not r["visible"]],
            "fps": int(fps_n),
            "width": int(width_n),
            "height": int(height_n),
            "caption_coverage": round(
                _union(cspans) / duration, 6),
            "fast_captions": fast_captions,
            "no_layers": not rows,
            "ship_ready": bool(
                rows and not bad_format
                and not bad_layers
                and not duplicate_layers
                and not duplicate_keyframes
                and not keyframes_outside
                and not masked_without_mask
                and not probe_mismatches
                and not probe_unknown
                and not probe_outside
                and not timeline_outside)}}
    import json as _json
    out["sha256"] = _hashlib.sha256(_json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def frameeval_at(title, layers, duration_s,
                 frame, **kwargs):
    """Evaluated state at one frame: the visible
    renderable layers with interpolated
    transforms, masks and excluded layers named,
    and the state hash; frames outside
    [0, total_frames) are refused. Evaluating
    the same frame twice, or after evaluating
    other frames, returns the identical state."""
    req = frameeval_compile(
        title, layers, duration_s, **kwargs)
    frame_n = _num(frame, "frame")
    if frame_n != int(frame_n) or not (
            0 <= int(frame_n) < req["total_frames"]):
        raise ValueError(
            "frame %r outside [0, %d)"
            % (frame, req["total_frames"]))
    state = _state(req["layers"],
                             int(frame_n))
    state["title"] = req["title"]
    state["total_frames"] = req["total_frames"]
    state["summary"] = {
        "layers": req["stats"]["layers"],
        "keyframes": req["stats"]["keyframes"],
        "renderable": req["stats"]["renderable"],
        "guides": req["stats"]["guides"],
        "masks": req["stats"]["masks"],
        "probes_passed":
            req["stats"]["probes_passed"],
        "total_frames": req["total_frames"],
        "ship_ready": req["stats"]["ship_ready"]}
    return state


def frameeval_export_json_text(
        title, layers, duration_s, **kwargs):
    """Frame-evaluation export as JSON text,
    layers grouped by kind plus every row and
    every probe row."""
    import json as _json
    req = frameeval_compile(
        title, layers, duration_s, **kwargs)
    st = req["stats"]
    grouped = {}
    for kind in st["kind_rollup"]:
        grouped[kind] = [
            dict(r) for r in req["layers"]
            if r["kind"] == kind]
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "format": req["format"],
               "project_format": req["project_format"],
               "layers": st["layers"],
               "keyframes": st["keyframes"],
               "renderable": st["renderable"],
               "guides": st["guides"],
               "masks": st["masks"],
               "probes": st["probes"],
               "probes_passed": st["probes_passed"],
               "total_frames": st["total_frames"],
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "by_kind": grouped,
               "layer_rows": req["layers"],
               "probe_rows": req["probes"]}
    return _json.dumps(payload, indent=2,
                       ensure_ascii=False) + "\n"


def frameeval_export_csv_text(
        title, layers, duration_s, **kwargs):
    """One row per layer as CSV, plus a totals
    row."""
    import csv as _csv
    import io as _io
    import json as _json
    payload = _json.loads(frameeval_export_json_text(
        title, layers, duration_s, **kwargs))
    buffer = _io.StringIO()
    writer = _csv.writer(buffer, lineterminator="\n")
    writer.writerow(["layer", "label", "kind",
                     "visible", "keyframes",
                     "first_frame", "last_frame",
                     "easings"])
    for row in payload["layer_rows"]:
        frames = [k["frame"] for k in row["keyframes"]]
        writer.writerow(
            [row["id"], row["label"], row["kind"],
             row["visible"], len(frames),
             min(frames) if frames else "",
             max(frames) if frames else "",
             "+".join(sorted(
                 {k["easing"]
                  for k in row["keyframes"]}))])
    writer.writerow(
        ["total", payload["format"],
         payload["project_format"], payload["layers"],
         payload["keyframes"], payload["renderable"],
         payload["probes_passed"],
         payload["total_frames"]])
    return buffer.getvalue()


def frameeval_chapters_text(
        title, layers, duration_s, **kwargs):
    """Layer report markdown grouped by kind:
    one heading per kind, one line per layer
    naming its visibility and keyframes, then
    every probe verdict."""
    req = frameeval_compile(
        title, layers, duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# frameeval layers %s %s"
                % (req["title"], req["format"])]
    for kind in FRAMEEVAL_KINDS:
        if kind not in st["kind_rollup"]:
            continue
        roll = st["kind_rollup"][kind]
        out_rows.append(
            "## %s (%d layers, %d keyframes, "
            "%d visible)"
            % (kind, roll["layers"],
               roll["keyframes"], roll["visible"]))
        mine = [r for r in req["layers"]
                if r["kind"] == kind]
        for row in mine:
            mark = "x" if row["visible"] else " "
            frames = ",".join(
                str(k["frame"])
                for k in row["keyframes"])
            out_rows.append(
                "- [%s] %s %s %s keyframes %d "
                "frames %s"
                % (mark, row["id"], row["label"],
                   row["kind"],
                   len(row["keyframes"]),
                   frames or "-"))
    for probe in req["probes"]:
        out_rows.append(
            "probe frame %d expect %s actual %s "
            "passed %s"
            % (probe["frame"],
               ",".join(probe["expect_visible"]),
               ",".join(probe["actual_visible"]),
               probe["passed"]))
    out_rows.append(
        "layers %d keyframes %d renderable %d "
        "guides %d masks %d probes %d/%d "
        "total_frames %d captions %.0f%%"
        % (st["layers"], st["keyframes"],
           st["renderable"], st["guides"],
           st["masks"], st["probes_passed"],
           st["probes"], st["total_frames"],
           100 * st["caption_coverage"]))
    return "\n".join(out_rows) + "\n"


def frameeval_manifest_text(
        title, layers, duration_s, **kwargs):
    """Layer manifest with every layer, its
    rollups, and every probe row."""
    req = frameeval_compile(
        title, layers, duration_s, **kwargs)
    st = req["stats"]
    out_rows = ["# frameeval %s %.3fs %s project %s "
                "%d layers keyframes %d renderable %d "
                "guides %d masks %d probes %d/%d "
                "total_frames %d ship %s "
                "captions %.0f%% sha %s"
                % (req["title"], req["duration_s"],
                   req["format"],
                   req["project_format"],
                   st["layers"], st["keyframes"],
                   st["renderable"], st["guides"],
                   st["masks"], st["probes_passed"],
                   st["probes"], st["total_frames"],
                   st["ship_ready"],
                   100 * st["caption_coverage"],
                   req["sha256"][:16])]
    for kind in sorted(st["kind_rollup"]):
        roll = st["kind_rollup"][kind]
        out_rows.append(
            "kind %s layers %d keyframes %d "
            "visible %d"
            % (kind, roll["layers"],
               roll["keyframes"], roll["visible"]))
    for row in req["layers"]:
        keys = " ".join(
            "%d:%s" % (k["frame"], k["easing"])
            for k in row["keyframes"])
        out_rows.append(
            "layer %s %s %s visible %s "
            "keyframes %s"
            % (row["id"], row["label"], row["kind"],
               row["visible"], keys or "-"))
    for probe in req["probes"]:
        out_rows.append(
            "probe frame %d expect %s actual %s "
            "passed %s"
            % (probe["frame"],
               ",".join(probe["expect_visible"]),
               ",".join(probe["actual_visible"]),
               probe["passed"]))
    out_rows.append(
        "masked-no-mask %s probe-mismatch %s "
        "duplicate %s %s outside %s"
        % (st["masked_without_mask"] or "none",
           st["probe_mismatches"] or "none",
           st["duplicate_layers"] or "none",
           st["duplicate_keyframes"] or "none",
           st["keyframes_outside"] or "none"))
    return "\n".join(out_rows) + "\n"


def frameeval_png_bytes(
        title, layers, duration_s, **kwargs):
    """Layer sheet: one block per kind coloured
    by whether it renders, keyframe ticks
    under it, and the evaluated visible set at
    the middle frame."""
    import io as _io
    from PIL import Image, ImageDraw
    req = frameeval_compile(
        title, layers, duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "frameeval %s: %s project %s %d layers "
              "keyframes %d ship %s"
              % (req["title"], req["format"],
                 req["project_format"], st["layers"],
                 st["keyframes"], st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "renderable %d guides %d masks %d "
              "probes %d/%d total_frames %d"
              % (st["renderable"], st["guides"],
                 st["masks"], st["probes_passed"],
                 st["probes"], st["total_frames"]),
              fill=(200, 210, 230))
    kinds = [k for k in FRAMEEVAL_KINDS
             if k in st["kind_rollup"]][:10]
    width = 104.0 if len(kinds) > 8 else 128.0
    x = 30.0
    for kind in kinds:
        roll = st["kind_rollup"][kind]
        if kind in FRAMEEVAL_RENDERABLE:
            fill = (53, 165, 140)
        elif kind == "mask":
            fill = (233, 196, 106)
        else:
            fill = (120, 130, 160)
        draw.rectangle([x, 90, x + width - 8, 250],
                       fill=fill)
        draw.text((x + 6, 104), kind[:15],
                  fill=(24, 24, 32))
        draw.text((x + 6, 128),
                  "layers %d" % roll["layers"],
                  fill=(24, 24, 32))
        draw.text((x + 6, 152),
                  "keys %d" % roll["keyframes"],
                  fill=(24, 24, 32))
        draw.text((x + 6, 176),
                  "visible %d" % roll["visible"],
                  fill=(24, 24, 32))
        ticks = [r for r in req["layers"]
                 if r["kind"] == kind]
        for index, row in enumerate(ticks[:4]):
            tx = x + 6 + index * 22
            draw.rectangle(
                [tx, 226, tx + 16, 240],
                fill=(24, 24, 32)
                if row["visible"]
                else (220, 90, 90))
        x += width
    mid = _state(
        req["layers"], req["total_frames"] // 2)
    y = 290
    for row in mid["layers"][:8]:
        draw.text((30, y),
                  "%s %s x %.1f y %.1f scale %.2f "
                  "rot %.1f opacity %.2f"
                  % (row["id"][:12], row["label"][:24],
                     row["x"], row["y"], row["scale"],
                     row["rotation"], row["opacity"]),
                  fill=(220, 220, 232))
        y += 22
    notes = [
        "frame %d visible %s masks %s "
        "captions %.0f%%"
        % (mid["frame"],
           ",".join(mid["visible"]) or "none",
           ",".join(mid["masks"]) or "none",
           100 * st["caption_coverage"]),
        "frameeval sha %s" % req["sha256"][:16]]
    y = 516
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def frameeval_svg_text(
        title, layers, duration_s, **kwargs):
    """Layer blocks coloured by kind as SVG."""
    req = frameeval_compile(
        title, layers, duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    palette = {"normal": "#35a58c",
               "masked": "#2a9d8f",
               "mask": "#e9c46a",
               "guide": "#7882a0",
               "motion_guide": "#7882a0",
               "folder": "#5a6480",
               "audio": "#5a6480",
               "camera": "#9a86c8"}
    x = 50.0
    for row in req["layers"][:10]:
        width = 104.0
        fill = palette.get(row["kind"], "#888888")
        out.append(
            '<rect id="layer-%s" x="%.0f" y="80" '
            'width="%.0f" height="140" fill="%s"/>'
            % (row["id"], x, width - 12, fill))
        out.append(
            '<text x="%.0f" y="244" fill="#f0f0f5" '
            'font-size="12">%s %s</text>'
            % (x + 4, row["id"], row["kind"][:12]))
        out.append(
            '<text x="%.0f" y="262" fill="#a0a0af" '
            'font-size="11">keys %d visible %s</text>'
            % (x + 4, len(row["keyframes"]),
               row["visible"]))
        x += width
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">frameeval %s: %s, %d layers, '
        'probes %d/%d</text>'
        % (req["title"], req["format"],
           req["stats"]["layers"],
           req["stats"]["probes_passed"],
           req["stats"]["probes"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"format": d.get("format", "mp4"),
            "project_format": d.get(
                "project_format", "frame-doc"),
            "probes": d.get("probes"),
            "captions": d.get("captions"),
            "fps": d.get("fps", 30),
            "width": d.get("width", 1080),
            "height": d.get("height", 1920)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("frameeval-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "") \
        .strip().lower()
    if licence != "contract-only":
        add("frameeval-licence", "error",
            "licence %r is not contract-only "
            "(storytold/anicraft, MIT OR "
            "Apache-2.0, pure-function frame "
            "evaluation model; house pattern "
            "contract-only, host outside, no "
            "code or text copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = frameeval_compile(
            d.get("title"), d.get("layers"),
            d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("frameeval-invalid-input", "error",
            str(exc),
            "declare layers the compiler can hold",
            "layers")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"layers": st["layers"],
                 "keyframes": st["keyframes"],
                 "renderable": st["renderable"],
                 "probes_passed":
                     st["probes_passed"],
                 "total_frames": st["total_frames"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_layers"]:
            add("frameeval-empty", "error",
                "no layers declared",
                "declare the layer document",
                "layers")
        if st["bad_format"]:
            add("frameeval-format", "error",
                "declared format/project/fps/size "
                "%s is not mp4/mov/webm/gif/png "
                "with a project format and sane "
                "fps and frame size"
                % (st["bad_format"],),
                "declare an export format, the "
                "project format, fps, width and "
                "height honestly",
                "kinds")
        if st["duplicate_layers"]:
            add("frameeval-duplicate-id", "error",
                "duplicate layer %s"
                % (st["duplicate_layers"],),
                "one id per layer",
                "layers")
        if st["duplicate_keyframes"]:
            add("frameeval-duplicate-keyframe",
                "error",
                "duplicate keyframe frame(s) %s"
                % (st["duplicate_keyframes"],),
                "one keyframe per layer per frame",
                "layers")
        if st["keyframes_outside"] \
                or st["probe_outside"]:
            add("frameeval-keyframe-outside",
                "error",
                "keyframe/probe frame outside "
                "[0, %d): %s %s"
                % (st["total_frames"],
                   st["keyframes_outside"],
                   st["probe_outside"]),
                "keep every keyframe and probe "
                "inside the piece",
                "evaluation")
        if st["bad_layers"]:
            add("frameeval-bad-input", "error",
                "bad layer %s" % (st["bad_layers"],),
                "kinds, easings, visibility, "
                "scale and opacity inside their "
                "ranges",
                "layers")
        if st["probe_unknown"]:
            add("frameeval-unknown-ref", "error",
                "unknown probe reference %s"
                % (st["probe_unknown"],),
                "probe declared layers only",
                "probes")
        if st["masked_without_mask"]:
            add("frameeval-masked-no-mask", "error",
                "masked layer(s) with no "
                "preceding mask: %s"
                % (st["masked_without_mask"],),
                "place a mask layer before every "
                "masked layer",
                "kinds")
        if st["probe_mismatches"]:
            add("frameeval-probe-mismatch", "error",
                "probe frame(s) whose evaluated "
                "visible set differs from the "
                "declared expectation: %s"
                % (st["probe_mismatches"],),
                "fix the document or the probe "
                "expectation; evaluation is pure",
                "probes")
        if st["timeline_outside"]:
            add("frameeval-timeline-outside",
                "error",
                "caption outside the %.3fs "
                "piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep the captions inside the "
                "duration",
                "exports")
        if st["caption_coverage"] < 0.5:
            add("frameeval-caption-coverage",
                "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"],),
                "caption at least half the timeline",
                "exports")
        if st["unlabelled"]:
            add("frameeval-unlabelled", "warning",
                "unlabelled layer(s) %s"
                % (st["unlabelled"],),
                "label every layer",
                "layers")
        if st["duplicate_label_text"]:
            add("frameeval-duplicate-label",
                "warning",
                "label(s) shared: %s"
                % (st["duplicate_label_text"],),
                "one label per layer", "layers")
        if st["no_keyframes"]:
            add("frameeval-no-keyframes", "warning",
                "layer(s) with no keyframes %s"
                % (st["no_keyframes"],),
                "key every layer or remove it",
                "layers")
        if st["invisible_normal"]:
            add("frameeval-invisible", "warning",
                "invisible normal layer(s) %s"
                % (st["invisible_normal"],),
                "show it, guide it, or remove it",
                "layers")
        if st["fast_captions"]:
            add("frameeval-fast-caption",
                "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "exports")
        if complete:
            if rendered != proof:
                add("frameeval-rendered-mismatch",
                    "error",
                    "rendered frameeval compile "
                    "differs from frameeval_compile "
                    "output",
                    "ship frameeval_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in FRAMEEVAL_STATUSES:
        add("frameeval-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("frameeval-output-failed", "error",
            "frameeval marked failed",
            "recompile the layer document; do not "
            "ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'frameeval', raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'frameeval',
        ('board', 'licence', 'title', 'layers',
         'duration_s'),
        _compile_kwargs)


def frameeval_plan(d):
    """Plan the frameeval gate. ``d`` is
    {"board": {"name"}, "licence":
    "contract-only", "title", "layers",
    "duration_s", "format", "project_format",
    "probes", "captions",
    "rendered": <frameeval_compile output>,
    "status", "accepted": [...]}.
    Ready needs zero errors AND completeness
    AND verification."""
    return _gate_plan("frameeval",
                      _normalise,
                      _evaluate, d)


def frameeval_check(plan):
    """Validate a :func:`frameeval_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("frameeval", "a",
                       _evaluate,
                       frameeval_coverage, plan)


def frameeval_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(frameeval_check,
                        frameeval_text, plan)


def frameeval_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("frameeval",
                      frameeval_check, plan)


def frameeval_coverage():
    """The seven frameeval guarantees, all
    enforced, plus honest pipeline coverage: the
    Pen compiles and evaluates the declared
    layer document itself (kinds, keyframes,
    easings, pure per-frame interpolation,
    masks, probes, caption coverage); the
    anicraft host (MIT OR Apache-2.0, contract
    only), its renderer and host file write
    stay outside."""
    return _gate_coverage(
        FRAMEEVAL_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('layers', 'covered',
          'id, label, kind, keyframes, easing'),
         ('kinds', 'covered',
          'guides excluded, masks not drawn'),
         ('evaluation', 'covered',
          'pure, deterministic, hashed state'),
         ('probes', 'covered',
          'declared visible set verified'),
         ('coverage', 'covered',
          'totals, mixes, per-kind rollups'),
         ('exports', 'covered',
          'report, captions, sheet, renders')])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    layers, duration_s} فيُجمَّع هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "frameeval needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("layers") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "frameeval needs rendered, or "
                "title+layers+duration_s")
        bundle["rendered"] = frameeval_compile(
            bundle["title"], bundle["layers"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = frameeval_report(frameeval_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تقييم الإطار: عقد تقييم نقي "
        "لوثيقة طبقات معلنة بأنواع normal و"
        "guide وmask وmasked وfolder و"
        "motion_guide وaudio وcamera وإطارات "
        "مفتاحية بتخفيفات، حالة أي إطار دالة "
        "حتمية من الوثيقة، الدليل والكاميرا "
        "خارج الرسم والقناع لا يُرسم والمقنّعة "
        "بلا قناع سابق تحظر والمجسّات المرئية "
        "تُتحقق ضد التقييم الفعلي، وورقة "
        "طبقات PNG ومخطط SVG وتقرير طبقات "
        "وبيان وتصدير JSON وCSV قبل الشحن "
        "(frameeval frame evaluation pure "
        "function layer keyframe easing mask "
        "masked guide probe visible "
        "deterministic storyboard ship "
        "auditable)",
        "board{name}, licence, title, layers, "
        "duration_s, format?, project_format?, "
        "probes?, captions?, fps?, width?, "
        "height?, rendered? | "
        "title+layers+duration_s, accepted?"),
}
