"""بوابة ورقة التعريض متعددة الطبقات (film.xsheet).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``xsheet`` في القلم الحي (run148): طبقات
معلنة بمعرّف وعنوان ومخزون رسوم، ومقاطع معلنة
على طبقة ببداية ونهاية ونوع (hold وsequence و
cycle وboil وtween) وخطوة ones/twos/threes
ووضع loop/swing وجدول تباعد even/halves/thirds،
تُوسَّع حتميًا إلى خريطة رسم لكل إطار لكل طبقة:
الثبات يمسك رسمًا واحدًا، والتسلسل يوزّع الرسوم
على المقطع، والدورة تلفّ أو تتأرجح، والغليان
يعيد استعمال الرسوم ببذرة مهشّمة، والبينيات
تُخفف بجدول التباعد مع قيمة blend، ومعدِّلات
repeat وreverse وmirror وtime-stretch وحركة
pegbar تُطبَّق على التسلسل المعلن قبل التوسيع.
تُقاس الرسوم المستعملة وغير المستعملة والثباتات
وأطول ثبات وتكرارات الغليان وفجوات الطبقات
والتداخلات، وتُصدَّر قائمة الإطارات JSON وCSV
(فكرة جسر XDTS: قائمة إطارات تقرأها أدوات أخرى)،
وتُقاس تغطية التعليقات. نموذج bestrroi.media
xsheet مدروس منها (MIT حسب منشور المشروع
2026-12-08، الرخصة غير مدققة بملف LICENSE كما
دوّن القلم؛ نمط البيت يبقي المضيف خارجًا) —
عقد فقط، لا مضيف ولا كود منسوخ، ولا يُدّعى أن
ملف مضيف كُتب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.keylib`` يوسّع ورقة تعريض
أحادية الطبقة [{key, hold}] إلى إطارات،
و``film.inkstudio`` خلايا وقشر بصل،
و``film.stripboard`` لوحة جدولة؛ لا شيء قبلها
جمّع مقاطع معلنة متعددة الطبقات بخطوات
ones/twos/threes ودورة loop/swing وغليان
مبذور وجداول تباعد بينيات ومعدِّلات إلى خريطة
رسم لكل إطار مع تغطية تعليقات.

- :func:`xsheet_compile` توسيع الورقة المعلنة.
- :func:`xsheet_at` رسم كل طبقة عند لحظة.
- :func:`xsheet_frames_json_text` إطارات JSON.
- :func:`xsheet_frames_csv_text` إطارات CSV.
- :func:`xsheet_png_bytes` ورقة طبقات PNG.
- :func:`xsheet_svg_text` مقاطع الطبقات SVG.
- :func:`xsheet_chapters_text` فصول المقاطع.
- :func:`xsheet_manifest_text` بيان التوسيع.
- البوابة ``xsheet_plan/check/report/text/
  coverage`` تحكم على الحزمة {sheet, licence,
  title, layers, segments, duration_s, fps,
  captions, max_hold_frames, rendered, status,
  accepted} بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف bestrroi.media xsheet (MIT حسب
منشور المشروع، غير مدققة بملف LICENSE، عقد فقط
بنمط البيت) وإنتاج الرسوم وكتابة ملفات المضيف
يبقون خارجًا؛ البوابة توسّع وتقيس وتحكم هنا
محليًا.
"""

import csv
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

CAPABILITY = "film.xsheet"

XSHEET_GUARANTEES = (
    ("declared", "sheet named and licence contract-only "
     "(bestrroi.media xsheet MIT per project post "
     "2026-12-08, licence not LICENSE-audited, so the "
     "house pattern keeps the host outside, no code "
     "copied, and a claimed non-contract licence "
     "blocks)"),
    ("layers", "every layer declares an id and its "
     "drawing pool; duplicate layer ids and segment "
     "refs to unknown layers or drawings outside the "
     "pool are measured, never guessed"),
    ("segments", "every segment declares an id, a "
     "layer, a start/end and a kind (hold, sequence, "
     "cycle, boil, tween); duplicate ids, bad kinds, "
     "bad steps and empty drawing lists are measured"),
    ("expansion", "compact timing expands into a "
     "concrete per-frame drawing map: holds, ones / "
     "twos / threes steps, cycle loop and swing, "
     "seeded boil reuse and tween keys with spacing "
     "charts (even, halves, thirds)"),
    ("modifiers", "repeat, reverse, mirror, "
     "time-stretch and pegbar moves apply "
     "deterministically to the declared sequence "
     "before expansion; bad modifier values are "
     "measured"),
    ("frames", "the expanded frame list exports as "
     "JSON and CSV (the XDTS-bridge idea: an "
     "exportable frame list other tools can read); "
     "drawings used/unused, holds and the longest "
     "hold are measured"),
    ("captioned", "caption coverage and reading speed "
     "are measured; captions under half block; sheet, "
     "SVG, chapters and manifest are compiled "
     "deterministically and hashed"),
)
XSHEET_STATUSES = ("completed", "failed")
XSHEET_KINDS = ("hold", "sequence", "cycle", "boil",
                "tween")
XSHEET_MODES = ("loop", "swing")
XSHEET_SPACINGS = ("even", "halves", "thirds")
XSHEET_MAX_ITEMS = 65536
XSHEET_MAX_HOLD = 48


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


def _check_list(name, value):
    if value is not None and (
            not isinstance(value, (list, tuple))
            or len(value) > XSHEET_MAX_ITEMS):
        raise ValueError("%s must be a list" % name)


def _text(item, key):
    return str(item.get(key) or "").strip()


def _dups(values):
    seen = {}
    for value in values:
        if value:
            seen[value] = seen.get(value, 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _layer_rows(layers):
    rows, bad, pools = [], [], {}
    for item in layers or []:
        if not isinstance(item, dict):
            raise ValueError("layer must be a dict")
        lid = _text(item, "id")
        pool_raw = item.get("drawings") or []
        if not isinstance(pool_raw, (list, tuple)):
            raise ValueError(
                "layer drawings must be a list")
        pool = [str(d).strip() for d in pool_raw
                if str(d).strip()]
        if not lid or not pool:
            bad.append(lid or "?")
        if lid and lid not in pools:
            pools[lid] = pool
        rows.append({"id": lid,
                     "label": _text(item, "label"),
                     "drawings": pool})
    return rows, bad, pools


def _spacing_pos(spacing, p):
    # Spacing-chart easing: halves ease toward the
    # middle key, thirds favour the outer thirds.
    if spacing == "halves":
        return p * p * (3.0 - 2.0 * p)
    if spacing == "thirds":
        return (2.0 * p
                + p * p * (3.0 - 2.0 * p)) / 3.0
    return p


def _segment_drawing(kind, mode, spacing, seq, offset,
                     eff_step, seg_frames, seed, sid):
    """Drawing (and tween blend) for one frame offset."""
    slot = offset // eff_step
    slots = max(1, (seg_frames + eff_step - 1)
                // eff_step)
    p = offset / max(1, seg_frames - 1) \
        if seg_frames > 1 else 0.0
    if not seq:
        return None, None, p, slot
    if kind == "hold":
        return seq[0], None, p, slot
    if kind == "cycle":
        if mode == "swing" and len(seq) > 1:
            period = 2 * len(seq) - 2
            pos = slot % period
            index = pos if pos < len(seq) \
                else period - pos
        else:
            index = slot % len(seq)
        return seq[index], None, p, slot
    if kind == "boil":
        digest = hashlib.sha256(
            ("%s:%s:%d" % (seed, sid, slot))
            .encode()).hexdigest()
        return seq[int(digest[:8], 16) % len(seq)], \
            None, p, slot
    if kind == "tween":
        eased = _spacing_pos(spacing, p)
        index = min(len(seq) - 1,
                    int(round(eased * (len(seq) - 1))))
        return seq[index], round(eased, 6), p, slot
    # sequence spreads across the segment
    eased = _spacing_pos(spacing, slot / slots)
    index = min(len(seq) - 1, int(eased * len(seq)))
    return seq[index], None, p, slot


def _expand_segments(segments, layer_ids, pools,
                     duration, fps, total_frames):
    rows, bad = [], []
    unknown_layer, unknown_drawing, outside = [], [], []
    frame_map = [{lid: None for lid in layer_ids}
                 for _ in range(total_frames)]
    peg_map = [{} for _ in range(total_frames)]
    blend_map = [{} for _ in range(total_frames)]
    occupied = {lid: [False] * total_frames
                for lid in layer_ids}
    overlaps, boil_repeats = [], 0
    for item in segments or []:
        if not isinstance(item, dict):
            raise ValueError("segment must be a dict")
        sid = _text(item, "id")
        layer = _text(item, "layer")
        kind = str(item.get("kind") or "hold") \
            .strip().lower()
        mode = str(item.get("mode") or "loop") \
            .strip().lower()
        spacing = str(item.get("spacing") or "even") \
            .strip().lower()
        start = _num(item.get("start_s",
                              item.get("start")),
                     "segment start_s")
        end = _num(item.get("end_s", item.get("end")),
                   "segment end_s")
        step = _num(item.get("step", 1), "segment step")
        drawings_raw = item.get("drawings")
        if drawings_raw is None and item.get("drawing"):
            drawings_raw = [item.get("drawing")]
        if drawings_raw is not None and not isinstance(
                drawings_raw, (list, tuple)):
            raise ValueError(
                "segment drawings must be a list")
        drawings = [str(d).strip()
                    for d in (drawings_raw or [])
                    if str(d).strip()]
        mods = item.get("modifiers") or {}
        if not isinstance(mods, dict):
            raise ValueError("modifiers must be a dict")
        repeat = _num(mods.get("repeat", 1),
                      "modifier repeat")
        stretch = _num(mods.get("time_stretch", 1.0),
                       "modifier time_stretch")
        pegbar = mods.get("pegbar") or [0, 0]
        if not isinstance(pegbar, (list, tuple)) \
                or len(pegbar) != 2:
            raise ValueError("pegbar must be [dx, dy]")
        peg_dx = _num(pegbar[0], "pegbar dx")
        peg_dy = _num(pegbar[1], "pegbar dy")
        seed = item.get("seed")
        if (not sid or not layer or end <= start
                or kind not in XSHEET_KINDS
                or mode not in XSHEET_MODES
                or spacing not in XSHEET_SPACINGS
                or step != int(step)
                or not (1 <= step <= 3)
                or not drawings
                or (kind == "hold" and len(drawings) != 1)
                or (kind == "tween" and len(drawings) < 2)
                or (kind == "boil" and seed is None)
                or repeat != int(repeat) or repeat < 1
                or stretch <= 0):
            bad.append(sid or "?")
        if layer and layer not in layer_ids:
            unknown_layer.append(sid or "?")
        pool = pools.get(layer, [])
        for drawing in drawings:
            if pool and drawing not in pool:
                unknown_drawing.append(
                    "%s:%s" % (sid or "?", drawing))
        if start < 0 or end > duration + 1e-9:
            outside.append(sid or "?")
        # Modifiers reshape the declared sequence first.
        seq = list(drawings)
        if mods.get("mirror") and len(seq) > 2:
            seq = seq + seq[-2:0:-1]
        if mods.get("reverse"):
            seq = list(reversed(seq))
        if int(repeat) > 1:
            seq = seq * int(repeat)
        eff_step = max(1, int(round(step * stretch)))
        f0 = max(0, int(round(start * fps)))
        f1 = min(total_frames, int(round(end * fps)))
        seg_frames = max(0, f1 - f0)
        prev_boil = None
        for offset in range(seg_frames):
            frame = f0 + offset
            drawing, blend, p, slot = _segment_drawing(
                kind, mode, spacing, seq, offset,
                eff_step, seg_frames, seed, sid)
            if kind == "boil" and offset % eff_step == 0:
                if drawing == prev_boil:
                    boil_repeats += 1
                prev_boil = drawing
            if layer in frame_map[frame]:
                if occupied[layer][frame]:
                    overlaps.append(
                        "%s@%d" % (layer, frame))
                occupied[layer][frame] = True
                frame_map[frame][layer] = drawing
                if peg_dx or peg_dy:
                    peg_map[frame][layer] = [
                        round(peg_dx * p, 6),
                        round(peg_dy * p, 6)]
                if blend is not None:
                    blend_map[frame][layer] = blend
        rows.append({
            "id": sid, "label": _text(item, "label"),
            "layer": layer, "kind": kind, "mode": mode,
            "spacing": spacing,
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "step": int(step) if step == int(step)
            else step,
            "effective_step": eff_step,
            "drawings": drawings, "sequence": seq,
            "seed": seed,
            "modifiers": {
                "repeat": int(repeat),
                "reverse": bool(mods.get("reverse")),
                "mirror": bool(mods.get("mirror")),
                "time_stretch": round(stretch, 6),
                "pegbar": [round(peg_dx, 6),
                           round(peg_dy, 6)]},
            "frames": seg_frames})
    flags = {"bad": bad, "unknown_layer": unknown_layer,
             "unknown_drawing": unknown_drawing,
             "outside": outside, "overlaps": overlaps,
             "boil_repeats": boil_repeats}
    return rows, frame_map, peg_map, blend_map, flags


def _frame_stats(layer_ids, layer_rows, frame_map,
                 total_frames):
    used, holds, longest = set(), 0, 0
    gap_frames = {}
    for lid in layer_ids:
        run, prev, gaps = 0, object(), 0
        for index in range(total_frames):
            drawing = frame_map[index][lid]
            if drawing is None:
                gaps += 1
            else:
                used.add(drawing)
            if drawing == prev and drawing is not None:
                run += 1
            else:
                if prev is not None and run:
                    holds += 1
                run = 1 if drawing is not None else 0
                prev = drawing
            longest = max(longest, run)
        if prev is not None and run:
            holds += 1
        gap_frames[lid] = gaps
    declared = []
    for row in layer_rows:
        declared.extend(row["drawings"])
    return used, holds, longest, gap_frames, declared


def _caption_rows(captions, duration, outside):
    rows, spans, fast = [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                     "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = _text(item, "text")
        if start < 0 or end > duration + 1e-9:
            outside.append(text[:24] or "?")
        wps = len(text.split()) / (end - start)
        rows.append({"start_s": round(start, 6),
                     "end_s": round(end, 6), "text": text,
                     "words_per_s": round(wps, 6)})
        spans.append((start, end))
        if wps > 4.0:
            fast.append(text[:24])
    covered, cur = 0.0, None
    for start, end in sorted(spans):
        start, end = max(0.0, start), min(duration, end)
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


def xsheet_compile(title, layers, segments, duration_s,
                   fps=24, captions=None,
                   max_hold_frames=XSHEET_MAX_HOLD):
    """Compile a declared exposure-sheet contract.

    Structural problems raise; contract violations are
    measured in stats."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("xsheet title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    fps_value = _num(fps, "fps")
    if fps_value != int(fps_value) \
            or not (1 <= fps_value <= 120):
        raise ValueError("fps must be an integer 1..120")
    fps_value = int(fps_value)
    hold_cap = _num(max_hold_frames, "max_hold_frames")
    if hold_cap != int(hold_cap) or hold_cap < 1:
        raise ValueError("max_hold_frames must be >= 1")
    hold_cap = int(hold_cap)
    for name, value in (("layers", layers),
                        ("segments", segments),
                        ("captions", captions)):
        _check_list(name, value)
    total_frames = max(1, int(round(duration * fps_value)))

    layer_rows, bad_layers, pools = _layer_rows(layers)
    layer_ids = [r["id"] for r in layer_rows if r["id"]]
    seg_rows, frame_map, peg_map, blend_map, flags = \
        _expand_segments(segments, layer_ids, pools,
                         duration, fps_value, total_frames)
    frames = [{
        "frame": index,
        "t": round(index / fps_value, 6),
        "layers": dict(frame_map[index]),
        "pegbar": dict(peg_map[index]),
        "blend": dict(blend_map[index])}
        for index in range(total_frames)]
    used, holds, longest, gap_frames, declared = \
        _frame_stats(layer_ids, layer_rows, frame_map,
                     total_frames)
    outside = list(flags["outside"])
    caption_rows, cap_covered, fast = _caption_rows(
        captions, duration, outside)

    labels = {}
    for row in layer_rows + seg_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps_value,
        "max_hold_frames": hold_cap,
        "layers": layer_rows,
        "segments": seg_rows,
        "frames": frames,
        "captions": caption_rows,
        "stats": {
            "layers": len(layer_rows),
            "segments": len(seg_rows),
            "total_frames": total_frames,
            "drawings_declared": len(set(declared)),
            "drawings_used": sorted(used),
            "unused_drawings": sorted(
                set(declared) - used),
            "holds": holds,
            "longest_hold": longest,
            "boil_repeats": flags["boil_repeats"],
            "gap_frames": gap_frames,
            "overlaps": sorted(
                set(flags["overlaps"]))[:16],
            "bad_layers": sorted(set(bad_layers)),
            "bad_segments": sorted(set(flags["bad"])),
            "duplicate_layers": _dups(
                [r["id"] for r in layer_rows]),
            "duplicate_segments": _dups(
                [r["id"] for r in seg_rows]),
            "unknown_layer_segments": sorted(
                set(flags["unknown_layer"])),
            "unknown_drawings": sorted(
                set(flags["unknown_drawing"])),
            "timeline_outside": sorted(set(outside)),
            "unlabelled": [r["id"] for r in
                           layer_rows + seg_rows
                           if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": round(
                cap_covered / duration, 6),
            "fast_captions": fast,
            "no_layers": not layer_rows,
            "no_segments": not seg_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def xsheet_at(title, layers, segments, duration_s, time_s,
              **kwargs):
    """Per-layer drawing at one time; out-of-range
    refused, a layer gap reports no drawing."""
    req = xsheet_compile(title, layers, segments,
                         duration_s, **kwargs)
    when = _num(time_s, "time")
    if when < 0 or when > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (when, req["duration_s"]))
    frame = min(req["stats"]["total_frames"] - 1,
                int(round(when * req["fps"])))
    row = req["frames"][frame]
    return {
        "t": round(when, 6),
        "frame": frame,
        "layers": dict(row["layers"]),
        "pegbar": dict(row["pegbar"]),
        "blend": dict(row["blend"])}


def xsheet_frames_json_text(title, layers, segments,
                            duration_s, **kwargs):
    """Exportable per-frame drawing map as JSON text
    (the XDTS-bridge idea)."""
    req = xsheet_compile(title, layers, segments,
                         duration_s, **kwargs)
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "fps": req["fps"],
               "total_frames": req["stats"]["total_frames"],
               "drawings_used":
                   req["stats"]["drawings_used"],
               "longest_hold": req["stats"]["longest_hold"],
               "sha256": req["sha256"],
               "frames": req["frames"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def xsheet_frames_csv_text(title, layers, segments,
                           duration_s, **kwargs):
    """Per-frame drawing rows as CSV text."""
    payload = json.loads(xsheet_frames_json_text(
        title, layers, segments, duration_s, **kwargs))
    layer_ids = []
    for row in payload["frames"]:
        for lid in row["layers"]:
            if lid not in layer_ids:
                layer_ids.append(lid)
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["frame", "t"] + layer_ids)
    for row in payload["frames"]:
        writer.writerow(
            [row["frame"], row["t"]]
            + [row["layers"].get(lid) or ""
               for lid in layer_ids])
    return buffer.getvalue()


def xsheet_chapters_text(title, layers, segments,
                         duration_s, **kwargs):
    """One chapter line per segment + frame summary."""
    req = xsheet_compile(title, layers, segments,
                         duration_s, **kwargs)
    rows = []
    for row in req["segments"]:
        rows.append(
            "segment %s layer %s %s %.2f-%.2f frames %d "
            "step %d drawings %s %s"
            % (row["id"], row["layer"], row["kind"],
               row["start_s"], row["end_s"],
               row["frames"], row["effective_step"],
               ",".join(row["sequence"]) or "none",
               row["label"]))
    rows.append("frames %d drawings-used %d unused %s "
                "holds %d longest-hold %d boil-repeats %d"
                % (req["stats"]["total_frames"],
                   len(req["stats"]["drawings_used"]),
                   req["stats"]["unused_drawings"]
                   or "none",
                   req["stats"]["holds"],
                   req["stats"]["longest_hold"],
                   req["stats"]["boil_repeats"]))
    return "\n".join(rows) + "\n"


def xsheet_manifest_text(title, layers, segments,
                         duration_s, **kwargs):
    """Xsheet manifest with expansion counts."""
    req = xsheet_compile(title, layers, segments,
                         duration_s, **kwargs)
    st = req["stats"]
    rows = ["# xsheet %s %.3fs %dfps %d layers "
            "%d segments frames %d drawings %d/%d "
            "holds %d longest %d captions %.0f%% sha %s"
            % (req["title"], req["duration_s"], req["fps"],
               st["layers"], st["segments"],
               st["total_frames"],
               len(st["drawings_used"]),
               st["drawings_declared"], st["holds"],
               st["longest_hold"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["segments"]:
        rows.append(
            "segment %s layer %s %s %.2f-%.2f "
            "drawings %s %s"
            % (row["id"], row["layer"], row["kind"],
               row["start_s"], row["end_s"],
               ",".join(row["sequence"]) or "none",
               row["label"]))
    rows.append(
        "bad %s unknown-layer %s unknown-drawing %s "
        "unused %s gaps %s"
        % (st["bad_segments"] or "none",
           st["unknown_layer_segments"] or "none",
           st["unknown_drawings"] or "none",
           st["unused_drawings"] or "none",
           st["gap_frames"]))
    return "\n".join(rows) + "\n"


def xsheet_png_bytes(title, layers, segments, duration_s,
                     **kwargs):
    """Layer rows with segment blocks + drawing runs."""
    from PIL import Image, ImageDraw
    req = xsheet_compile(title, layers, segments,
                         duration_s, **kwargs)
    st = req["stats"]
    layer_ids = [r["id"] for r in req["layers"]]
    height = 300 + max(1, len(layer_ids)) * 64
    img = Image.new("RGB", (1100, height), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "xsheet %s: %d layers %d segments frames %d "
              "drawings %d/%d longest-hold %d"
              % (req["title"], st["layers"],
                 st["segments"], st["total_frames"],
                 len(st["drawings_used"]),
                 st["drawings_declared"],
                 st["longest_hold"]),
              fill=(240, 240, 245))
    duration = max(req["duration_s"], 0.001)
    x0, x1 = 140, 1050
    colours = [(242, 194, 48), (120, 220, 160),
               (130, 180, 250), (240, 130, 160),
               (180, 240, 200), (250, 170, 90)]
    for row_index, lid in enumerate(layer_ids):
        y0 = 70 + row_index * 64
        y1 = y0 + 48
        draw.text((30, y0 + 16), lid[:14],
                  fill=(240, 240, 245))
        draw.rectangle([x0, y0, x1, y1],
                       outline=(200, 200, 215), width=1)
        # Drawing runs along the row.
        run_start, prev = 0, object()
        total = max(1, st["total_frames"])
        for index in range(total + 1):
            drawing = req["frames"][index]["layers"].get(lid) \
                if index < total else None
            if drawing != prev:
                if prev is not None and prev is not object:
                    rx0 = x0 + int((x1 - x0)
                                   * run_start / total)
                    rx1 = x0 + int((x1 - x0)
                                   * index / total)
                    colour = colours[
                        sum(ord(c) for c in str(prev))
                        % len(colours)]
                    draw.rectangle(
                        [rx0, y0 + 4, max(rx1, rx0 + 2),
                         y1 - 4], fill=colour)
                    if rx1 - rx0 > 26:
                        draw.text((rx0 + 3, y0 + 16),
                                  str(prev)[:6],
                                  fill=(24, 24, 32))
                run_start, prev = index, drawing
        for seg in req["segments"]:
            if seg["layer"] != lid:
                continue
            sx0 = x0 + int((x1 - x0) * seg["start_s"]
                           / duration)
            draw.line([sx0, y0, sx0, y1],
                      fill=(240, 240, 245), width=2)
            draw.text((sx0 + 4, y0 - 14),
                      "%s %s" % (seg["id"], seg["kind"]),
                      fill=(200, 200, 215))
    notes = [
        "unused %s bad %s unknown-drawing %s "
        "captions %.0f%%"
        % (st["unused_drawings"] or "none",
           st["bad_segments"] or "none",
           st["unknown_drawings"] or "none",
           100 * st["caption_coverage"]),
        "xsheet sha %s" % req["sha256"][:16]]
    y = height - 52
    for note in notes:
        draw.text((30, y), note[:88], fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def xsheet_svg_text(title, layers, segments, duration_s,
                    **kwargs):
    """Segment blocks per layer as SVG."""
    req = xsheet_compile(title, layers, segments,
                         duration_s, **kwargs)
    duration = max(req["duration_s"], 0.001)
    layer_ids = [r["id"] for r in req["layers"]]
    height = 220 + max(1, len(layer_ids)) * 64
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="%d">' % height,
           '<rect width="1100" height="%d" '
           'fill="#181820"/>' % height]
    for row_index, lid in enumerate(layer_ids):
        y = 60 + row_index * 64
        out.append(
            '<text x="30" y="%d" fill="#f0f0f5" '
            'font-size="12">%s</text>' % (y + 28, lid))
        for seg in req["segments"]:
            if seg["layer"] != lid:
                continue
            sx = 140 + int(910 * seg["start_s"] / duration)
            sw = max(3, int(910 * (seg["end_s"]
                                   - seg["start_s"])
                            / duration))
            out.append(
                '<rect id="segment-%s" x="%d" y="%d" '
                'width="%d" height="48" fill="none" '
                'stroke="#f2c230" stroke-width="2"/>'
                % (seg["id"], sx, y, sw))
            out.append(
                '<text x="%d" y="%d" fill="#f2c230" '
                'font-size="12">%s %s %s</text>'
                % (sx + 6, y + 20, seg["id"], seg["kind"],
                   ",".join(seg["sequence"])[:24]))
    out.append(
        '<text x="30" y="%d" fill="#b4f0c8" '
        'font-size="13">xsheet %s: %d layers, '
        '%d segments, %d frames, longest hold %d</text>'
        % (height - 20, req["title"],
           req["stats"]["layers"],
           req["stats"]["segments"],
           req["stats"]["total_frames"],
           req["stats"]["longest_hold"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 24),
            "captions": d.get("captions"),
            "max_hold_frames": d.get(
                "max_hold_frames", XSHEET_MAX_HOLD)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    sheet = d.get("sheet") if isinstance(d, dict) else None
    if not isinstance(sheet, dict) \
            or not str(sheet.get("name") or "").strip():
        add("xsheet-sheet-undeclared", "error",
            "sheet name not declared", "declare sheet {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("xsheet-licence", "error",
            "licence %r is not contract-only "
            "(bestrroi.media xsheet MIT per project post "
            "2026-12-08, licence not LICENSE-audited; "
            "house pattern keeps the host outside, no "
            "code copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = xsheet_compile(
            d.get("title"), d.get("layers"),
            d.get("segments"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("xsheet-invalid-input", "error", str(exc),
            "declare layers/segments the compiler "
            "can hold", "segments")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"layers": st["layers"],
                 "segments": st["segments"],
                 "total_frames": st["total_frames"],
                 "drawings_used": len(st["drawings_used"]),
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_layers"] or st["no_segments"],
             "xsheet-empty", "error",
             "no layers or no segments declared",
             "declare layers and segments", "segments"),
            (st["duplicate_layers"]
             or st["duplicate_segments"],
             "xsheet-duplicate-id", "error",
             "duplicate layer/segment %s %s"
             % (st["duplicate_layers"],
                st["duplicate_segments"]),
             "one id per layer and segment", "segments"),
            (st["bad_layers"], "xsheet-bad-layer",
             "error", "bad layer(s) %s" % (st["bad_layers"],),
             "id and a drawing pool", "layers"),
            (st["bad_segments"], "xsheet-bad-segment",
             "error",
             "bad segment(s) %s" % (st["bad_segments"],),
             "known kind/mode/spacing, step 1..3, "
             "drawings declared, boil seeded", "segments"),
            (st["unknown_layer_segments"],
             "xsheet-unknown-layer", "error",
             "segment(s) ref unknown layer %s"
             % (st["unknown_layer_segments"],),
             "segments sit on declared layers", "layers"),
            (st["unknown_drawings"],
             "xsheet-unknown-drawing", "error",
             "drawing(s) outside the layer pool %s"
             % (st["unknown_drawings"],),
             "use drawings from the layer pool", "layers"),
            (st["timeline_outside"],
             "xsheet-timeline-outside", "error",
             "segment/caption outside the %.3fs "
             "piece: %s" % (proof["duration_s"],
                            st["timeline_outside"][:8]),
             "keep segments inside the duration",
             "captioned"),
            (st["caption_coverage"] < 0.5,
             "xsheet-caption-coverage", "error",
             "captions cover only %.0f%% of the "
             "timeline"
             % (100 * st["caption_coverage"]),
             "caption at least half the timeline",
             "captioned"),
            (st["unlabelled"], "xsheet-unlabelled",
             "warning",
             "unlabelled id(s) %s" % (st["unlabelled"],),
             "label every layer and segment", "layers"),
            (st["unused_drawings"],
             "xsheet-unused-drawing", "warning",
             "declared drawing(s) never exposed %s"
             % (st["unused_drawings"],),
             "expose or drop unused drawings", "frames"),
            (st["longest_hold"] > proof["max_hold_frames"],
             "xsheet-long-hold", "warning",
             "longest hold %d frames over cap %d"
             % (st["longest_hold"],
                proof["max_hold_frames"]),
             "break long holds with new drawings",
             "expansion"),
            (any(st["gap_frames"].values()),
             "xsheet-gap", "warning",
             "layer gap frame(s) %s"
             % (st["gap_frames"],),
             "cover every layer or accept the gap",
             "expansion"),
            (st["overlaps"], "xsheet-overlap", "warning",
             "segment overlap(s) %s" % (st["overlaps"],),
             "one segment per layer per frame",
             "segments"),
            (st["duplicate_labels"],
             "xsheet-duplicate-label", "warning",
             "label(s) shared: %s"
             % (st["duplicate_labels"],),
             "one label per layer/segment", "layers"),
            (st["fast_captions"], "xsheet-fast-caption",
             "warning",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "captioned"),
        ]
        for flag, code, severity, message, hint, guarantee \
                in checks:
            if flag:
                add(code, severity, message, hint, guarantee)
        if complete:
            if rendered != proof:
                add("xsheet-rendered-mismatch", "error",
                    "rendered xsheet compile differs "
                    "from xsheet_compile output",
                    "ship xsheet_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in XSHEET_STATUSES:
        add("xsheet-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("xsheet-output-failed", "error",
            "xsheet marked failed",
            "recompile the sheet; do not ship", "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "xsheet", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "xsheet",
        ("sheet", "licence", "title", "layers",
         "segments", "duration_s"),
        _compile_kwargs)


def xsheet_plan(d):
    """Plan the xsheet gate. ``d`` is {"sheet":
    {"name"}, "licence": "contract-only", "title",
    "layers", "segments", "duration_s", "fps",
    "captions", "max_hold_frames", "rendered":
    <xsheet_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("xsheet", _normalise,
                      _evaluate, d)


def xsheet_check(plan):
    """Validate a :func:`xsheet_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("xsheet", "a", _evaluate,
                       xsheet_coverage, plan)


def xsheet_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(xsheet_check,
                        xsheet_text, plan)


def xsheet_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("xsheet",
                      xsheet_check, plan)


def xsheet_coverage():
    """The seven xsheet guarantees, all enforced,
    plus honest pipeline coverage: this module expands
    the declared sheet itself (multi-layer segments,
    ones/twos/threes, cycle loop/swing, seeded boil,
    tween spacing charts, modifiers, per-frame
    drawing map JSON/CSV, caption coverage); the
    xsheet host (bestrroi.media xsheet MIT per
    project post 2026-12-08, licence not
    LICENSE-audited, contract only by house
    pattern), drawing production and host file
    write stay outside."""
    return _gate_coverage(
        XSHEET_GUARANTEES, [
            ("declared", "covered",
             "sheet, contract-only licence"),
            ("layers", "covered",
             "drawing pools, unknown refs measured"),
            ("segments", "covered",
             "kind/mode/spacing/step validation"),
            ("expansion", "covered",
             "holds, steps, cycle, boil, tween charts"),
            ("modifiers", "covered",
             "repeat/reverse/mirror/stretch/pegbar"),
            ("frames", "covered",
             "per-frame map, holds, JSON/CSV export"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {sheet, licence, title, layers,
    segments, duration_s} فيُجمَّع هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("xsheet needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("layers") is None \
                or bundle.get("segments") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "xsheet needs rendered, or "
                "title+layers+segments+duration_s")
        bundle["rendered"] = xsheet_compile(
            bundle["title"], bundle["layers"],
            bundle["segments"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = xsheet_report(xsheet_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة ورقة التعريض متعددة الطبقات: طبقات "
        "معلنة بمخزون رسوم ومقاطع hold وsequence "
        "وcycle وboil وtween بخطوات ones/twos/"
        "threes ووضع loop/swing وجداول تباعد "
        "even/halves/thirds ومعدِّلات repeat "
        "وreverse وmirror وtime-stretch وpegbar "
        "تُوسَّع إلى خريطة رسم لكل إطار لكل طبقة "
        "وقائمة إطارات JSON وCSV، والمجهول "
        "والمكرر والسيئ وخارج الخط يحظرون، وورقة "
        "طبقات PNG ومخطط SVG وفصول وبيان قبل "
        "الشحن (xsheet exposure sheet layers "
        "segments drawings hold sequence cycle "
        "swing boil tween spacing modifiers pegbar "
        "frames)",
        "sheet{name}, licence, title, layers, "
        "segments, duration_s, fps?, captions?, "
        "max_hold_frames?, rendered? | "
        "title+layers+segments+duration_s, accepted?"),
}
