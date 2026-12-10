"""بوابة كتل التكبير عند النقر (film.clickblock).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``clickblock`` في القلم الحي: الكتلة هي وحدة
التحرير — كل نقرة في سجل الأحداث تصير تلقائيًا كتلة
تكبير [t-lead_s, t+hold_s] بمقياس ``auto_zoom``،
والكتل اليدوية المعلنة (قرص/مفتاح) تنضم إليها،
والمتداخلة أو المتجاورة القريبة مكانًا تندمج في كتلة
واحدة تحتفظ بكل مصدر ونقرة وعنوان، والكاميرا تخفف
بغلاف smoothstep وتنبض نابضًا مخمدًا حرجيًا بين
الكتل وتخرج إلى 1.0 في الفجوات والقصّ محصور داخل
إطار المصدر، واحتواء مراسي النقر داخل القصّ يُقاس
لكل إطار كتلة، وتموّج النقرة يبقى ثابتًا على الشاشة
(نصف قطره في المصدر ينكمش مع التكبير) بينما الهالة
مقيّسة بالمصدر (نصف قطرها على الشاشة يكبر مع
التكبير) وكلاهما يُقاس لكل نقرة، وتغطية التعليقات
وسرعة قراءتها تُقاسان والكتل بلا عنوان وغياب
اليدوي/التلقائي والتداخلات غير المندمجة تُسمّى،
وورقة PNG وخريطة SVG وفصول وبيان تُجمَّع حتميًا
وتُهشَّم. نموذج كتل tahadx/reel مدروس منها (عقد
فقط كما دوّنه القلم؛ رخصته للتحقق، المضيف المسجّل
نفسه غير مضمّن ولا أي رندر MP4) — عقد فقط، لا
مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.settlezoom`` استقرارات المؤشر ودفعات الكتابة
وعناقيد النقرات إلى مفتاحية، و``film.elemzoom`` كل
نقرة تُحلّ إلى أصغر عنصر مكتشف حاوٍ والمقياس يُفتّ
على العنصر، و``film.caretzoom`` مناطق من دفعات
الكتابة ومركز يتبع مؤشر النص، و``film.springcam``
تسريع خمول ونقرات أهدافًا لكاميرا نابض،
و``film.openscreen`` تحرير مقاطع بمناطق تكبير
مخففة؛ لا شيء قبلها جعل الكتلة القابلة للتحرير
(تلقائية من نقرة + يدوية معلنة) وحدةً تندمج
متداخلاتها وقاس تموّجًا ثابت الشاشة مقابل هالة
مقيّسة بالمصدر لكل نقرة.

- :func:`clickblock_compile` بناء الكتل ودمجها
  وقياس الكاميرا والتموّج.
- :func:`clickblock_at` الكاميرا عند زمن.
- :func:`clickblock_png_bytes` ورقة اتصال PNG.
- :func:`clickblock_svg_text` خريطة الكتل SVG.
- :func:`clickblock_chapters_text` فصول الكتل.
- :func:`clickblock_manifest_text` بيان الكتل
  والتموّج.
- البوابة ``clickblock_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, events, blocks, duration_s, fps, width,
  height, auto_zoom, lead_s, hold_s, ease_s,
  min_zoom, max_zoom, merge_gap_s, merge_dist,
  ripple_radius, halo_radius, auto, captions,
  rendered, status, accepted} بست ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف tahadx/reel المسجّل وأي رندر MP4
يبقون خارجًا؛ البوابة تبني الكتل على سجل الأحداث
والكتل المعلنة هنا محليًا وتحكم عليها.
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

CAPABILITY = "film.clickblock"

CLICKBLOCK_GUARANTEES = (
    ("declared", "board declared; licence "
     "contract-only (tahadx/reel click-block "
     "model, licence to verify; recorder host "
     "outside, no code copied)"),
    ("blocked", "each click (auto) and each "
     "declared manual pinch/key block becomes an "
     "editable zoom block (start/end, centre, "
     "scale, source auto/manual, label); outside "
     "and out-of-order events named"),
    ("merged", "overlapping or adjacent blocks "
     "close in space merge into one editable "
     "block keeping every source, click and "
     "label; unmerged overlaps named"),
    ("sprung", "camera eases and springs "
     "between blocks, zooms out to 1.0 in gaps, "
     "crop clamped in frame; click containment "
     "measured per block frame and click "
     "ripple/halo radius follows zoom scale "
     "(screen-constant ripple vs source-scaled "
     "halo measured)"),
    ("captioned", "caption coverage and reading "
     "speed measured; unlabelled blocks, "
     "no-manual and no-auto named"),
    ("rendered", "contact sheet, SVG map, "
     "chapters and manifest compiled "
     "deterministically and hashed; tampered "
     "blocks"),
)
CLICKBLOCK_STATUSES = ("completed", "failed")
CLICKBLOCK_MAX_EVENTS = 4096
CLICKBLOCK_KINDS = ("move", "click", "key")
CLICKBLOCK_SOURCES = ("auto", "manual")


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


def _parse_events(events, duration, width, height):
    """Validate the cursor log; (parsed, out_of_order)."""
    if not isinstance(events, (list, tuple)) or len(
            events) > CLICKBLOCK_MAX_EVENTS:
        raise ValueError(
            "events 0..%d" % CLICKBLOCK_MAX_EVENTS)
    parsed, out_of_order, prev_t = [], 0, None
    for pos, raw in enumerate(events):
        if not isinstance(raw, dict):
            raise ValueError(
                "event %d must be a dict" % pos)
        t = _num(raw.get("t", raw.get("time_s")),
                 "event t")
        if t < 0 or t > duration:
            raise ValueError(
                "event %d t outside 0..duration" % pos)
        if prev_t is not None and t < prev_t - 1e-9:
            out_of_order += 1
        prev_t = t
        kind = str(raw.get("kind") or "").strip().lower()
        if kind not in CLICKBLOCK_KINDS:
            raise ValueError(
                "event %d kind must be move/click/key"
                % pos)
        x = _num(raw.get("x"), "event x")
        y = _num(raw.get("y"), "event y")
        parsed.append({
            "index": pos, "t": round(t, 6),
            "kind": kind, "x": round(x, 3),
            "y": round(y, 3),
            "label": str(raw.get("label") or "").strip(),
            "inside": bool(0 <= x <= width
                           and 0 <= y <= height)})
    return parsed, out_of_order


def _clamp(scale, min_zoom, max_zoom):
    return (min(max(scale, min_zoom), max_zoom),
            "max" if scale > max_zoom else
            "min" if scale < min_zoom else None)


def _raw_blocks(ordered, blocks, duration, width,
                height, auto, auto_zoom, lead_s,
                hold_s, min_zoom, max_zoom):
    """Auto click blocks + declared manual blocks;
    returns (raw_blocks, manual_declared)."""
    if not isinstance(blocks, (list, tuple)) or len(
            blocks) > CLICKBLOCK_MAX_EVENTS:
        raise ValueError(
            "blocks 0..%d" % CLICKBLOCK_MAX_EVENTS)
    raw_blocks = []
    if auto:
        for event in ordered:
            if event["kind"] != "click":
                continue
            scale, clamped = _clamp(
                auto_zoom, min_zoom, max_zoom)
            raw_blocks.append({
                "start_s": round(max(
                    0.0, event["t"] - lead_s), 6),
                "end_s": round(min(
                    duration, event["t"] + hold_s), 6),
                "centre": [event["x"], event["y"]],
                "scale": round(scale, 6),
                "declared_scale": round(auto_zoom, 6),
                "clamped": clamped,
                "source": "auto", "gesture": "click",
                "label": event["label"],
                "clicks": [event["index"]],
                "anchors": [[event["x"], event["y"]]],
                "inside": event["inside"]})
    manual_declared = []
    for pos, raw in enumerate(blocks):
        if not isinstance(raw, dict):
            raise ValueError(
                "block %d must be a dict" % pos)
        start = _num(raw.get("start_s"), "block start_s")
        end = _num(raw.get("end_s"), "block end_s")
        if start < 0 or end <= start or end > duration:
            raise ValueError(
                "block %d span outside 0..duration" % pos)
        centre = raw.get("centre", raw.get("center"))
        if isinstance(centre, (list, tuple)) \
                and len(centre) == 2:
            cx = _num(centre[0], "block centre x")
            cy = _num(centre[1], "block centre y")
        else:
            cx = _num(raw.get("x"), "block x")
            cy = _num(raw.get("y"), "block y")
        declared = _num(raw.get("scale", auto_zoom),
                        "block scale")
        if declared < 1.0:
            raise ValueError(
                "block %d scale below 1.0" % pos)
        source = str(raw.get("source")
                     or "manual").strip().lower()
        if source != "manual":
            raise ValueError(
                "block %d declared source must be manual"
                % pos)
        scale, clamped = _clamp(
            declared, min_zoom, max_zoom)
        entry = {
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "centre": [round(cx, 3), round(cy, 3)],
            "scale": round(scale, 6),
            "declared_scale": round(declared, 6),
            "clamped": clamped,
            "source": "manual",
            "gesture": str(raw.get("gesture")
                           or "pinch").strip().lower(),
            "label": str(raw.get("label") or "").strip(),
            "clicks": [],
            "anchors": [[round(cx, 3), round(cy, 3)]],
            "inside": bool(0 <= cx <= width
                           and 0 <= cy <= height)}
        manual_declared.append(entry)
        raw_blocks.append(entry)
    return raw_blocks, manual_declared


def _merge(raw_blocks, merge_gap_s, merge_dist):
    """Sort + merge overlapping/adjacent close blocks;
    returns (blocks, merged, overlaps, adjacent,
    unmerged_overlaps)."""
    raw_blocks.sort(key=lambda b: (
        b["start_s"], b["end_s"],
        0 if b["source"] == "manual" else 1,
        b["centre"][0], b["centre"][1]))
    overlaps = adjacent = 0
    for prev, nxt in zip(raw_blocks, raw_blocks[1:]):
        if nxt["start_s"] < prev["end_s"]:
            overlaps += 1
        elif nxt["start_s"] - prev["end_s"] \
                <= merge_gap_s:
            adjacent += 1
    merged_blocks, merged = [], 0
    for block in raw_blocks:
        if merged_blocks:
            prev = merged_blocks[-1]
            dist = ((block["centre"][0]
                     - prev["centre"][0]) ** 2
                    + (block["centre"][1]
                       - prev["centre"][1]) ** 2) ** 0.5
            if block["start_s"] <= prev["end_s"] \
                    + merge_gap_s and dist <= merge_dist:
                weight = len(prev["anchors"])
                total = weight + len(block["anchors"])
                prev["centre"] = [
                    round((prev["centre"][0] * weight
                           + block["centre"][0]
                           * len(block["anchors"]))
                          / total, 3),
                    round((prev["centre"][1] * weight
                           + block["centre"][1]
                           * len(block["anchors"]))
                          / total, 3)]
                prev["start_s"] = min(prev["start_s"],
                                      block["start_s"])
                prev["end_s"] = max(prev["end_s"],
                                    block["end_s"])
                prev["scale"] = max(prev["scale"],
                                    block["scale"])
                prev["declared_scale"] = max(
                    prev["declared_scale"],
                    block["declared_scale"])
                if prev["clamped"] != "max":
                    prev["clamped"] = block["clamped"]
                prev["sources"].append(block["source"])
                prev["gestures"].append(block["gesture"])
                prev["clicks"].extend(block["clicks"])
                prev["anchors"].extend(block["anchors"])
                prev["inside"] = bool(
                    prev["inside"] and block["inside"])
                if not prev["label"]:
                    prev["label"] = block["label"]
                merged += 1
                continue
        merged_blocks.append({
            "start_s": block["start_s"],
            "end_s": block["end_s"],
            "centre": list(block["centre"]),
            "scale": block["scale"],
            "declared_scale": block["declared_scale"],
            "clamped": block["clamped"],
            "sources": [block["source"]],
            "gestures": [block["gesture"]],
            "label": block["label"],
            "clicks": list(block["clicks"]),
            "anchors": [list(a)
                        for a in block["anchors"]],
            "inside": block["inside"]})
    for pos, block in enumerate(merged_blocks):
        block["id"] = "block-%d" % (pos + 1)
        block["duration_s"] = round(
            block["end_s"] - block["start_s"], 6)
    unmerged = [[prev["id"], nxt["id"]]
                for prev, nxt in zip(merged_blocks,
                                     merged_blocks[1:])
                if nxt["start_s"] < prev["end_s"]]
    return merged_blocks, merged, overlaps, adjacent, \
        unmerged


def _camera_target(blocks, width, height, ease_s,
                   max_zoom, t):
    """Smoothstep-envelope block target wanted at t:
    (lead block, centre x, centre y, scale)."""
    weights = []
    for block in blocks:
        if block["start_s"] <= t < block["end_s"]:
            into = (t - block["start_s"]) / ease_s
            outof = (block["end_s"] - t) / ease_s
            frac = max(min(into, outof, 1.0), 0.0)
            weights.append((
                block,
                frac * frac * (3.0 - 2.0 * frac)))
    if not weights:
        return None, width / 2.0, height / 2.0, 1.0
    total_w = sum(w for _, w in weights)
    lead = max(weights, key=lambda pair: pair[1])[0]
    if total_w >= 1.0:
        cx = sum(b["centre"][0] * w
                 for b, w in weights) / total_w
        cy = sum(b["centre"][1] * w
                 for b, w in weights) / total_w
        scale = sum(b["scale"] * w
                    for b, w in weights) / total_w
    else:
        cx = sum(b["centre"][0] * w
                 for b, w in weights) \
            + (1.0 - total_w) * width / 2.0
        cy = sum(b["centre"][1] * w
                 for b, w in weights) \
            + (1.0 - total_w) * height / 2.0
        scale = 1.0 + sum(
            (b["scale"] - 1.0) * w for b, w in weights)
    return (lead, min(max(cx, 0.0), width),
            min(max(cy, 0.0), height),
            min(scale, max_zoom))


def _samples(blocks, frames, fps, width, height,
             ease_s, max_zoom, ripple_radius,
             halo_radius):
    """Per-frame sprung camera; returns (samples,
    travel, peak, contained, block_frames,
    zoom_frames)."""
    samples = []
    cx, cy = width / 2.0, height / 2.0
    scale = 1.0
    vx = vy = vscale = 0.0
    omega, dt = 6.0, 1.0 / fps
    travel = peak_speed = 0.0
    prev = None
    contained = block_frames = zoom_frames = 0
    for frame in range(frames + 1):
        t = frame / fps
        lead, tx, ty, desired = _camera_target(
            blocks, width, height, ease_s, max_zoom, t)
        # critically damped spring toward the target
        vx += (omega * omega * (tx - cx)
               - 2.0 * omega * vx) * dt
        vy += (omega * omega * (ty - cy)
               - 2.0 * omega * vy) * dt
        vscale += (omega * omega * (desired - scale)
                   - 2.0 * omega * vscale) * dt
        cx += vx * dt
        cy += vy * dt
        scale = max(1.0, scale + vscale * dt)
        crop_w, crop_h = width / scale, height / scale
        left = min(max(cx - crop_w / 2.0, 0.0),
                   width - crop_w)
        top = min(max(cy - crop_h / 2.0, 0.0),
                  height - crop_h)
        if scale > 1.01:
            zoom_frames += 1
        for block in blocks:
            if block["start_s"] <= t < block["end_s"]:
                anchors = [a for a in block["anchors"]
                           if 0 <= a[0] <= width
                           and 0 <= a[1] <= height]
                if anchors:
                    block_frames += 1
                    if all(left <= a[0] <= left + crop_w
                           and top <= a[1]
                           <= top + crop_h
                           for a in anchors):
                        contained += 1
                break
        if prev is not None:
            step = ((cx - prev[0]) ** 2
                    + (cy - prev[1]) ** 2) ** 0.5
            travel += step
            peak_speed = max(peak_speed, step * fps)
        prev = (cx, cy)
        samples.append({
            "frame": frame, "t": round(t, 6),
            "scale": round(scale, 6),
            "centre": [round(cx, 3), round(cy, 3)],
            "crop": [round(left, 3), round(top, 3),
                     round(crop_w, 3), round(crop_h, 3)],
            "block": lead["id"] if lead else None,
            "sources": list(lead["sources"])
            if lead else [],
            "ripple_screen_radius": round(
                ripple_radius, 6),
            "ripple_source_radius": round(
                ripple_radius / scale, 6),
            "halo_source_radius": round(halo_radius, 6),
            "halo_screen_radius": round(
                halo_radius * scale, 6)})
    return (samples, travel, peak_speed, contained,
            block_frames, zoom_frames)


def _ripples(ordered, blocks, samples, frames, fps):
    """One measured ripple/halo per click event."""
    ripples = []
    for event in ordered:
        if event["kind"] != "click":
            continue
        frame = min(int(round(event["t"] * fps)), frames)
        sample = samples[frame]
        owner = next(
            (b["id"] for b in blocks
             if event["index"] in b["clicks"]), None)
        ripples.append({
            "index": event["index"], "t": event["t"],
            "x": event["x"], "y": event["y"],
            "label": event["label"], "block": owner,
            "scale": sample["scale"],
            "ripple_screen_radius":
                sample["ripple_screen_radius"],
            "ripple_source_radius":
                sample["ripple_source_radius"],
            "halo_source_radius":
                sample["halo_source_radius"],
            "halo_screen_radius":
                sample["halo_screen_radius"]})
    return ripples


def _captions(captions, duration):
    """Caption spans, union coverage, fast readers."""
    spans = []
    for raw in captions or []:
        if not isinstance(raw, dict):
            raise ValueError("caption must be a dict")
        start = _num(raw.get("start_s"), "caption start_s")
        end = _num(raw.get("end_s"), "caption end_s")
        if start < 0 or end <= start or end > duration:
            raise ValueError("caption span invalid")
        spans.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "text": str(raw.get("text") or "").strip()})
    cursor = covered = 0.0
    for span in sorted(spans, key=lambda s: s["start_s"]):
        if span["end_s"] > cursor:
            covered += span["end_s"] - max(
                cursor, span["start_s"])
            cursor = span["end_s"]
    fast = [s["text"][:24] for s in spans
            if s["text"] and len(s["text"].split())
            / (s["end_s"] - s["start_s"]) > 4.0]
    return spans, covered, fast


def clickblock_compile(title, events, blocks, duration_s,
                       fps=30, width=1920, height=1080,
                       auto_zoom=2.0, lead_s=0.4,
                       hold_s=1.6, ease_s=0.5,
                       min_zoom=1.2, max_zoom=2.5,
                       merge_gap_s=0.25, merge_dist=320,
                       ripple_radius=28, halo_radius=36,
                       auto=True, captions=None):
    """Compile editable click/manual zoom blocks.

    ``events`` is a cursor log [{t, kind, x, y,
    label}] and each click (when ``auto``) becomes
    an auto zoom block [t-lead_s, t+hold_s] at
    ``auto_zoom``; ``blocks`` are declared manual
    pinch/key blocks [{start_s, end_s, centre or
    x/y, scale, label, gesture}]. Overlapping or
    adjacent blocks close in space merge keeping
    every source/click/label; the camera eases
    (smoothstep envelope) and springs between
    blocks and zooms out to 1.0 in gaps; crop
    clamped in the ``width`` x ``height`` frame;
    click containment measured per block frame;
    the click ripple stays screen-constant (source
    radius shrinks as zoom grows) while the halo
    is source-scaled (screen radius grows with
    zoom), both measured per click. Structural
    problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("clickblock title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    auto_zoom = _num(auto_zoom, "auto_zoom")
    lead_s = _num(lead_s, "lead_s")
    hold_s = _num(hold_s, "hold_s")
    ease_s = _num(ease_s, "ease_s")
    min_zoom = _num(min_zoom, "min_zoom")
    max_zoom = _num(max_zoom, "max_zoom")
    merge_gap_s = _num(merge_gap_s, "merge_gap_s")
    merge_dist = _num(merge_dist, "merge_dist")
    ripple_radius = _num(ripple_radius, "ripple_radius")
    halo_radius = _num(halo_radius, "halo_radius")
    if min(duration, fps, width, height) <= 0 \
            or auto_zoom < 1.0 or lead_s < 0 \
            or hold_s <= 0 or ease_s <= 0 \
            or min_zoom < 1.0 or max_zoom < min_zoom \
            or merge_gap_s < 0 or merge_dist < 0 \
            or ripple_radius <= 0 or halo_radius <= 0:
        raise ValueError(
            "duration/fps/frame/zoom/lead/hold/ease/"
            "merge/ripple invalid")
    parsed, out_of_order = _parse_events(
        events, duration, width, height)
    ordered = sorted(parsed, key=lambda e: (
        e["t"], e["index"]))
    raw_blocks, manual_declared = _raw_blocks(
        ordered, blocks, duration, width, height, auto,
        auto_zoom, lead_s, hold_s, min_zoom, max_zoom)
    merged_blocks, merged, overlaps, adjacent, \
        unmerged_overlaps = _merge(
            raw_blocks, merge_gap_s, merge_dist)
    frames = int(round(duration * fps))
    samples, travel, peak_speed, contained, \
        block_frames, zoom_frames = _samples(
            merged_blocks, frames, fps, width, height,
            ease_s, max_zoom, ripple_radius, halo_radius)
    ripples = _ripples(ordered, merged_blocks, samples,
                       frames, fps)
    caption_spans, covered, fast_captions = _captions(
        captions, duration)
    zoom_time = sum(b["duration_s"]
                    for b in merged_blocks)
    counts = {kind: sum(1 for e in parsed
                        if e["kind"] == kind)
              for kind in CLICKBLOCK_KINDS}
    ripple_screen = [r["ripple_screen_radius"]
                     for r in ripples]
    halo_screen = [r["halo_screen_radius"]
                   for r in ripples]
    out = {
        "title": title, "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "auto_zoom": auto_zoom, "lead_s": lead_s,
        "hold_s": hold_s, "ease_s": ease_s,
        "min_zoom": min_zoom, "max_zoom": max_zoom,
        "merge_gap_s": merge_gap_s,
        "merge_dist": merge_dist,
        "ripple_radius": ripple_radius,
        "halo_radius": halo_radius, "auto": bool(auto),
        "frames": frames, "events": parsed,
        "manual_blocks": manual_declared,
        "raw_blocks": len(raw_blocks),
        "blocks": merged_blocks,
        "samples": samples, "ripples": ripples,
        "captions": caption_spans,
        "stats": {
            "events": len(parsed),
            "moves": counts["move"],
            "clicks": counts["click"],
            "keys": counts["key"],
            "auto_blocks": sum(
                1 for b in raw_blocks
                if b["source"] == "auto"),
            "manual_blocks": len(manual_declared),
            "raw_blocks": len(raw_blocks),
            "blocks": len(merged_blocks),
            "merged": merged,
            "overlaps": overlaps,
            "adjacent": adjacent,
            "unmerged_overlaps": unmerged_overlaps,
            "duration_s": round(duration, 6),
            "frames": frames,
            "zoom_time_s": round(zoom_time, 6),
            "zoom_coverage": round(
                zoom_time / duration, 6),
            "max_scale": round(max(
                (s["scale"] for s in samples),
                default=1.0), 6),
            "containment": round(
                contained / block_frames, 6)
            if block_frames else 0.0,
            "contained_frames": contained,
            "block_frames": block_frames,
            "zoom_frames": zoom_frames,
            "camera_travel_px": round(travel, 3),
            "peak_speed_px_s": round(peak_speed, 3),
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "ripple_screen_min": round(min(
                ripple_screen, default=0.0), 6),
            "ripple_screen_max": round(max(
                ripple_screen, default=0.0), 6),
            "ripple_source_min": round(min(
                (r["ripple_source_radius"]
                 for r in ripples), default=0.0), 6),
            "ripple_source_max": round(max(
                (r["ripple_source_radius"]
                 for r in ripples), default=0.0), 6),
            "halo_screen_min": round(min(
                halo_screen, default=0.0), 6),
            "halo_screen_max": round(max(
                halo_screen, default=0.0), 6),
            "outside_events": [
                e["index"] for e in parsed
                if not e["inside"]],
            "outside_blocks": [
                b["id"] for b in merged_blocks
                if not b["inside"]],
            "unlabelled_blocks": [
                b["id"] for b in merged_blocks
                if not b["label"]],
            "excessive_zoom": [
                b["id"] for b in merged_blocks
                if b["clamped"] == "max"],
            "out_of_order": out_of_order,
            "no_blocks": not merged_blocks,
            "no_clicks": counts["click"] == 0,
            "no_manual": not manual_declared,
            "no_auto": not auto or counts["click"] == 0}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def _compile_args(title, events, blocks, duration_s, fps,
                  width, height, auto_zoom, lead_s,
                  hold_s, ease_s, min_zoom, max_zoom,
                  merge_gap_s, merge_dist, ripple_radius,
                  halo_radius, auto, captions):
    return clickblock_compile(
        title, events, blocks, duration_s, fps, width,
        height, auto_zoom, lead_s, hold_s, ease_s,
        min_zoom, max_zoom, merge_gap_s, merge_dist,
        ripple_radius, halo_radius, auto, captions)


def clickblock_at(title, events, blocks, duration_s,
                  time_s, fps=30, width=1920,
                  height=1080, auto_zoom=2.0,
                  lead_s=0.4, hold_s=1.6, ease_s=0.5,
                  min_zoom=1.2, max_zoom=2.5,
                  merge_gap_s=0.25, merge_dist=320,
                  ripple_radius=28, halo_radius=36,
                  auto=True, captions=None):
    """Camera state at ``time_s``: scale, centre,
    crop, active block, its sources and the
    ripple/halo radii. Out-of-range raises."""
    req = _compile_args(
        title, events, blocks, duration_s, fps, width,
        height, auto_zoom, lead_s, hold_s, ease_s,
        min_zoom, max_zoom, merge_gap_s, merge_dist,
        ripple_radius, halo_radius, auto, captions)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError(
            "time %ss outside 0..%ss"
            % (t, req["duration_s"]))
    frame = int(round(t * req["fps"]))
    sample = req["samples"][min(frame, req["frames"])]
    return {"time_s": round(t, 6), "frame": frame,
            "scale": sample["scale"],
            "centre": sample["centre"],
            "crop": sample["crop"],
            "block": sample["block"],
            "sources": sample["sources"],
            "ripple_screen_radius":
                sample["ripple_screen_radius"],
            "ripple_source_radius":
                sample["ripple_source_radius"],
            "halo_screen_radius":
                sample["halo_screen_radius"]}


def clickblock_chapters_text(title, events, blocks,
                             duration_s, fps=30,
                             width=1920, height=1080,
                             auto_zoom=2.0, lead_s=0.4,
                             hold_s=1.6, ease_s=0.5,
                             min_zoom=1.2, max_zoom=2.5,
                             merge_gap_s=0.25,
                             merge_dist=320,
                             ripple_radius=28,
                             halo_radius=36, auto=True,
                             captions=None):
    """One chapter line per editable zoom block."""
    req = _compile_args(
        title, events, blocks, duration_s, fps, width,
        height, auto_zoom, lead_s, hold_s, ease_s,
        min_zoom, max_zoom, merge_gap_s, merge_dist,
        ripple_radius, halo_radius, auto, captions)
    lines = [
        "%s %.3f..%.3f %s %s (%.2fx, clicks %d)"
        % (block["id"], block["start_s"],
           block["end_s"],
           "+".join(block["sources"]),
           block["label"] or "unlabelled",
           block["scale"], len(block["clicks"]))
        for block in req["blocks"]]
    return "\n".join(lines) + ("\n" if lines else "")


def clickblock_manifest_text(title, events, blocks,
                             duration_s, fps=30,
                             width=1920, height=1080,
                             auto_zoom=2.0, lead_s=0.4,
                             hold_s=1.6, ease_s=0.5,
                             min_zoom=1.2, max_zoom=2.5,
                             merge_gap_s=0.25,
                             merge_dist=320,
                             ripple_radius=28,
                             halo_radius=36, auto=True,
                             captions=None):
    """Block/camera/ripple manifest."""
    req = _compile_args(
        title, events, blocks, duration_s, fps, width,
        height, auto_zoom, lead_s, hold_s, ease_s,
        min_zoom, max_zoom, merge_gap_s, merge_dist,
        ripple_radius, halo_radius, auto, captions)
    st = req["stats"]
    lines = ["# clickblock %s %.3fs %d frames %d "
             "auto %d manual %d blocks (merged %d, "
             "overlaps %d, adjacent %d) zoom %.0f%% "
             "max %.2fx contained %.0f%% captions "
             "%.0f%% ripple screen %.0f..%.0fpx "
             "source %.1f..%.1fpx halo screen "
             "%.0f..%.0fpx sha %s"
             % (req["title"], st["duration_s"],
                st["frames"], st["blocks"],
                st["auto_blocks"], st["manual_blocks"],
                st["merged"], st["overlaps"],
                st["adjacent"],
                100 * st["zoom_coverage"],
                st["max_scale"],
                100 * st["containment"],
                100 * st["caption_coverage"],
                st["ripple_screen_min"],
                st["ripple_screen_max"],
                st["ripple_source_min"],
                st["ripple_source_max"],
                st["halo_screen_min"],
                st["halo_screen_max"],
                req["sha256"][:16])]
    for block in req["blocks"]:
        lines.append(
            "block %s %.3f..%.3f %s %s centre "
            "%.0f,%.0f scale %.2fx clicks %d"
            % (block["id"], block["start_s"],
               block["end_s"],
               "+".join(block["sources"]),
               block["label"],
               block["centre"][0], block["centre"][1],
               block["scale"], len(block["clicks"])))
    for ripple in req["ripples"]:
        lines.append(
            "ripple click %d t=%.3f %s scale %.2fx "
            "screen %.0fpx source %.1fpx halo "
            "screen %.0fpx"
            % (ripple["index"], ripple["t"],
               ripple["block"], ripple["scale"],
               ripple["ripple_screen_radius"],
               ripple["ripple_source_radius"],
               ripple["halo_screen_radius"]))
    lines.append(
        "camera travel %.0fpx peak %.0fpx/s block "
        "frames %d zoom frames %d"
        % (st["camera_travel_px"],
           st["peak_speed_px_s"], st["block_frames"],
           st["zoom_frames"]))
    return "\n".join(lines) + "\n"


def clickblock_png_bytes(title, events, blocks,
                         duration_s, fps=30,
                         width=1920, height=1080,
                         auto_zoom=2.0, lead_s=0.4,
                         hold_s=1.6, ease_s=0.5,
                         min_zoom=1.2, max_zoom=2.5,
                         merge_gap_s=0.25,
                         merge_dist=320,
                         ripple_radius=28,
                         halo_radius=36, auto=True,
                         captions=None):
    """Contact sheet: clicks, blocks, ripples."""
    from PIL import Image, ImageDraw
    req = _compile_args(
        title, events, blocks, duration_s, fps, width,
        height, auto_zoom, lead_s, hold_s, ease_s,
        min_zoom, max_zoom, merge_gap_s, merge_dist,
        ripple_radius, halo_radius, auto, captions)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20), "clickblock %s: %.1fs %d "
              "blocks (%d auto, %d manual, merged %d) "
              "max %.2fx contained %.0f%%"
              % (req["title"], st["duration_s"],
                 st["blocks"], st["auto_blocks"],
                 st["manual_blocks"], st["merged"],
                 st["max_scale"],
                 100 * st["containment"]),
              fill=(240, 240, 245))
    sx = 920.0 / req["width"]
    sy = 360.0 / req["height"]
    draw.rectangle([90, 60, 1010, 420],
                   fill=(38, 44, 66),
                   outline=(90, 100, 130))
    colours = [(95, 209, 201), (232, 179, 75),
               (168, 110, 220), (120, 210, 130)]
    for pos, block in enumerate(req["blocks"]):
        colour = colours[pos % len(colours)]
        cx = 90 + block["centre"][0] * sx
        cy = 60 + block["centre"][1] * sy
        r = max(90.0 / block["scale"] * sx * 2, 24)
        draw.rectangle([cx - r, cy - r * 0.6,
                        cx + r, cy + r * 0.6],
                       outline=colour, width=3)
        draw.text((cx - r, cy - r * 0.6 - 18),
                  "%s %s %s" % (
                      block["id"],
                      "+".join(block["sources"]),
                      block["label"]),
                  fill=colour)
    for ripple in req["ripples"]:
        x = 90 + ripple["x"] * sx
        y = 60 + ripple["y"] * sy
        r = ripple["ripple_screen_radius"] * sx
        draw.ellipse([x - r, y - r, x + r, y + r],
                     outline=(240, 240, 245), width=2)
        draw.ellipse([x - 4, y - 4, x + 4, y + 4],
                     fill=(240, 240, 245))
    total = max(st["duration_s"], 1e-9)
    for pos, block in enumerate(req["blocks"]):
        x0 = 90 + block["start_s"] / total * 920
        x1 = 90 + block["end_s"] / total * 920
        draw.rectangle([x0, 440, x1, 472],
                       fill=colours[pos % len(colours)])
        draw.text((x0 + 4, 448), block["id"],
                  fill=(20, 20, 28))
    lines = [
        "zoom coverage %.0f%% captions %.0f%% "
        "overlaps %d adjacent %d unmerged %d"
        % (100 * st["zoom_coverage"],
           100 * st["caption_coverage"],
           st["overlaps"], st["adjacent"],
           len(st["unmerged_overlaps"])),
        "ripple screen %.0fpx constant, source "
        "%.1f..%.1fpx; halo screen %.0f..%.0fpx"
        % (st["ripple_screen_max"],
           st["ripple_source_min"],
           st["ripple_source_max"],
           st["halo_screen_min"],
           st["halo_screen_max"]),
        "camera travel %.0fpx peak %.0fpx/s"
        % (st["camera_travel_px"],
           st["peak_speed_px_s"]),
        "clickblock sha %s" % req["sha256"][:16]]
    y = 500
    for line in lines:
        draw.text((30, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def clickblock_svg_text(title, events, blocks,
                        duration_s, fps=30,
                        width=1920, height=1080,
                        auto_zoom=2.0, lead_s=0.4,
                        hold_s=1.6, ease_s=0.5,
                        min_zoom=1.2, max_zoom=2.5,
                        merge_gap_s=0.25,
                        merge_dist=320,
                        ripple_radius=28,
                        halo_radius=36, auto=True,
                        captions=None):
    """Blocks + click ripples as SVG."""
    req = _compile_args(
        title, events, blocks, duration_s, fps, width,
        height, auto_zoom, lead_s, hold_s, ease_s,
        min_zoom, max_zoom, merge_gap_s, merge_dist,
        ripple_radius, halo_radius, auto, captions)
    st = req["stats"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="560">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>',
             '<rect x="40" y="40" width="880" '
             'height="360" fill="#262c42"/>']
    sx = 880.0 / req["width"]
    sy = 360.0 / req["height"]
    colours = ["#5fd1c9", "#e8b34b", "#a86edc",
               "#78d282"]
    for pos, block in enumerate(req["blocks"]):
        colour = colours[pos % len(colours)]
        cx = 40 + block["centre"][0] * sx
        cy = 40 + block["centre"][1] * sy
        r = max(90.0 / block["scale"] * sx * 2, 24)
        parts.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" '
            'height="%.1f" fill="none" stroke="%s" '
            'stroke-width="3"/>'
            % (cx - r, cy - r * 0.6, 2 * r,
               1.2 * r, colour))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="%s" '
            'font-size="12">%s %s %s</text>'
            % (cx - r, cy - r * 0.6 - 6, colour,
               block["id"],
               "+".join(block["sources"]),
               block["label"]))
    for ripple in req["ripples"]:
        parts.append(
            '<circle cx="%.1f" cy="%.1f" r="%.1f" '
            'fill="none" stroke="#f0f0f5" '
            'stroke-width="2"/>'
            % (40 + ripple["x"] * sx,
               40 + ripple["y"] * sy,
               ripple["ripple_screen_radius"] * sx))
    total = max(st["duration_s"], 1e-9)
    for pos, block in enumerate(req["blocks"]):
        x = 40 + block["start_s"] / total * 880
        w = (block["end_s"] - block["start_s"]) \
            / total * 880
        parts.append(
            '<rect x="%.1f" y="430" width="%.1f" '
            'height="26" fill="%s"/>'
            % (x, w, colours[pos % len(colours)]))
    parts.append(
        '<text x="40" y="520" fill="#b4b4c3" '
        'font-size="13">clickblock %s: %.1fs, %d '
        'blocks, max %.2fx, contained %.0f%%, '
        'captions %.0f%%, ripple screen %.0fpx '
        'constant</text>'
        % (req["title"], st["duration_s"],
           st["blocks"], st["max_scale"],
           100 * st["containment"],
           100 * st["caption_coverage"],
           st["ripple_screen_max"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "auto_zoom": d.get("auto_zoom", 2.0),
            "lead_s": d.get("lead_s", 0.4),
            "hold_s": d.get("hold_s", 1.6),
            "ease_s": d.get("ease_s", 0.5),
            "min_zoom": d.get("min_zoom", 1.2),
            "max_zoom": d.get("max_zoom", 2.5),
            "merge_gap_s": d.get("merge_gap_s", 0.25),
            "merge_dist": d.get("merge_dist", 320),
            "ripple_radius": d.get("ripple_radius", 28),
            "halo_radius": d.get("halo_radius", 36),
            "auto": d.get("auto", True),
            "captions": d.get("captions")}


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("clickblock-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("clickblock-licence", "error",
            "licence %r is not contract-only"
            % (d.get("licence"),),
            "declare contract-only; the tahadx/reel "
            "recorder host stays outside until its "
            "licence is verified")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = clickblock_compile(
            d.get("title"), d.get("events"),
            d.get("blocks"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("clickblock-invalid-input", "error", str(exc),
            "declare events/blocks the compiler "
            "can hold", "blocked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"blocks": st["blocks"],
                 "clicks": st["clicks"],
                 "duration_s": st["duration_s"],
                 "frames": st["frames"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_blocks"],
             "clickblock-no-blocks", "error",
             "no auto or manual zoom blocks",
             "record clicks or declare manual "
             "blocks", "blocked"),
            (st["outside_events"],
             "clickblock-click-outside", "error",
             "event(s) outside the frame: %s"
             % (st["outside_events"],),
             "keep click events in frame", "blocked"),
            (st["outside_blocks"]
             and not st["outside_events"],
             "clickblock-block-outside", "error",
             "block centre(s) outside the frame: %s"
             % (st["outside_blocks"],),
             "keep block centres in frame", "blocked"),
            (st["block_frames"]
             and st["containment"] < 0.9,
             "clickblock-containment", "error",
             "clicks inside crop only %.0f%% of "
             "block frames"
             % (100 * st["containment"]),
             "lower max_zoom or spread blocks",
             "sprung"),
            (st["caption_coverage"] < 0.5,
             "clickblock-caption-coverage", "error",
             "captions cover only %.0f%%"
             % (100 * st["caption_coverage"]),
             "caption at least half the clip",
             "captioned"),
            (st["unlabelled_blocks"],
             "clickblock-unlabelled", "warning",
             "unlabelled block(s): %s"
             % (st["unlabelled_blocks"],),
             "label clicks/blocks for chapters",
             "blocked"),
            (st["no_manual"],
             "clickblock-no-manual", "warning",
             "no declared manual pinch/key blocks",
             "declare manual blocks or accept "
             "auto only", "blocked"),
            (st["no_auto"],
             "clickblock-no-auto", "warning",
             "auto click blocks off or no clicks",
             "enable auto zoom or accept manual "
             "only", "blocked"),
            (st["unmerged_overlaps"],
             "clickblock-overlap", "warning",
             "overlapping blocks not merged: %s"
             % (st["unmerged_overlaps"],),
             "move blocks apart in time or space",
             "merged"),
            (st["excessive_zoom"],
             "clickblock-excessive-zoom", "warning",
             "scale clamped at max zoom for: %s"
             % (st["excessive_zoom"],),
             "raise max_zoom or accept softer zoom",
             "blocked"),
            (st["peak_speed_px_s"] > 2400,
             "clickblock-fast-camera", "warning",
             "camera peak %.0fpx/s"
             % st["peak_speed_px_s"],
             "spread blocks; camera whips",
             "sprung"),
            (st["fast_captions"],
             "clickblock-fast-caption", "warning",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "captioned"),
            (st["out_of_order"],
             "clickblock-out-of-order", "warning",
             "%d event(s) out of time order"
             % st["out_of_order"],
             "sort the cursor log", "blocked"),
        ]
        for hit, code, severity, message, hint, guar \
                in checks:
            if hit:
                add(code, severity, message, hint, guar)
        if complete:
            if rendered != proof:
                add("clickblock-rendered-mismatch",
                    "error",
                    "rendered blocks differ from "
                    "clickblock_compile output",
                    "ship clickblock_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CLICKBLOCK_STATUSES:
        add("clickblock-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("clickblock-output-failed", "error",
            "clickblock marked failed",
            "recompile the blocks; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "clickblock", raw, accepted,
        errors_first=True)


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
            "clickblock bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "events": d.get("events"),
           "blocks": d.get("blocks"),
           "duration_s": d.get("duration_s")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def clickblock_plan(d):
    """Plan the click-block zoom gate. ``d`` is
    {"board": {"name"}, "licence": "contract-only",
    "title", "events", "blocks", "duration_s",
    "fps", "width", "height", "auto_zoom",
    "lead_s", "hold_s", "ease_s", "min_zoom",
    "max_zoom", "merge_gap_s", "merge_dist",
    "ripple_radius", "halo_radius", "auto",
    "captions",
    "rendered": <clickblock_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("clickblock", _normalise,
                      _evaluate, d)


def clickblock_check(plan):
    """Validate a :func:`clickblock_plan` dict; findings
    are re-derived, never trusted from the plan."""
    return _gate_check("clickblock", "a", _evaluate,
                       clickblock_coverage, plan)


def clickblock_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(clickblock_check,
                        clickblock_text, plan)


def clickblock_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("clickblock", clickblock_check,
                      plan)


def clickblock_coverage():
    """The six click-block zoom guarantees, all
    enforced, plus honest pipeline coverage: this
    module turns clicks and declared manual blocks
    into merged editable zoom blocks, springs the
    camera between them, measures click
    containment and ripple/halo radii and compiles
    chapters/manifest itself; the tahadx/reel
    recorder host that inspired the shape and any
    MP4 render stay outside."""
    return {"total": len(CLICKBLOCK_GUARANTEES),
            "enforced": len(CLICKBLOCK_GUARANTEES),
            "guarantees": [g[0]
                           for g in CLICKBLOCK_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "board, contract-only licence"},
                {"stage": "blocked", "status": "covered",
                 "note": "auto click + manual blocks"},
                {"stage": "merged", "status": "covered",
                 "note": "overlap/adjacent merge"},
                {"stage": "sprung", "status": "covered",
                 "note": "spring/ease, ripple/halo"},
                {"stage": "captioned", "status": "covered",
                 "note": "coverage, reading speed"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, events,
    blocks, duration_s} فيُجمَّع البناء هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "clickblock needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("events") is None \
                or bundle.get("blocks") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "clickblock needs rendered, or "
                "title+events+blocks+duration_s")
        bundle["rendered"] = clickblock_compile(
            bundle["title"], bundle["events"],
            bundle["blocks"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = clickblock_report(clickblock_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة كتل التكبير عند النقر: كل نقرة تصير "
        "كتلة تكبير تلقائية والكتل اليدوية المعلنة "
        "(قرص/مفتاح) تنضم إليها والمتداخلة أو "
        "المتجاورة القريبة مكانًا تندمج محتفظة بكل "
        "مصدر ونقرة وعنوان، والكاميرا تخفف وتنبض "
        "بين الكتل وتخرج إلى 1.0 في الفجوات والقصّ "
        "محصور داخل المصدر، واحتواء النقرات يُقاس "
        "لكل إطار كتلة وتموّج النقرة ثابت على "
        "الشاشة مقابل هالة مقيّسة بالمصدر يُقاسان "
        "لكل نقرة، وورقة PNG وخريطة SVG وفصول "
        "وبيان قبل الشحن",
        "board{name}, licence, title, events, "
        "blocks, duration_s, fps?, width?, height?, "
        "auto_zoom?, lead_s?, hold_s?, ease_s?, "
        "min_zoom?, max_zoom?, merge_gap_s?, "
        "merge_dist?, ripple_radius?, halo_radius?, "
        "auto?, captions?, rendered? | "
        "title+events+blocks+duration_s, accepted?"),
}
