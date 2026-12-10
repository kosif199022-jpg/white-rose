"""بوابة التكبير عند استقرار المؤشر (film.settlezoom).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``settlezoom`` في القلم الحي: من سجل أحداث
مؤشر (حركة/نقرة/مفتاح) تُكتشف الاستقرارات — بقاء
المؤشر داخل نصف قطر صغير مدة ``settle_s`` على
الأقل — ودفعات الكتابة وعناقيد النقرات، وكلٌّ منها
يصير إطار تكبير مفتاحيًا (زمن ومركز ومقياس بحسب
الانتشار وإبقاء)، والمفتاحية القريبة زمنًا ومكانًا
تندمج والفجوات الخاملة الطويلة تُسمّى، والكاميرا
تستوفي بين المفتاحية بتخفيف smoothstep وتخرج إلى
1.0 في الفجوات الطويلة والقصّ محصور داخل إطار
المصدر، واحتواء المؤشر المستقر داخل القصّ يُقاس
لكل إطار استقرار، وتغطية التعليقات وسرعة قراءتها
تُقاسان والمفتاحية بلا عنوان وغياب النقرات
والكتابة تُسمّى، وورقة PNG وخريطة SVG وفصول وبيان
تُجمَّع حتميًا وتُهشَّم. نموذج استقرار FollowCursor
مدروس منها (عقد فقط كما دوّنه القلم؛ المضيف
المسجّل نفسه غير مضمّن ولا أي رندر MP4) — عقد
فقط، لا مضيف ولا كود منسوخ، والرخصة المعلنة MIT.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.elemzoom`` كل نقرة تُحلّ إلى أصغر عنصر
مكتشف حاوٍ والمقياس يُفتّ على العنصر زائد حشوة،
و``film.caretzoom`` مناطق تكبير تُشتق من دفعات
الكتابة ومركز يتبع مؤشر النص، و``film.springcam``
سجل أحداث يُعاد توقيته بتسريع الخمول ونقرات
تُجمَّع أهدافًا تطاردها كاميرا نابض،
و``film.focuszone`` نص ضربات بمناطق تركيز/واسعة
معلنة، و``film.openscreen`` تحرير مقاطع بقصّ
وحشوة/زوايا ومناطق تكبير مخففة وعيّنات مؤشر،
و``film.autokast`` أحداث مؤشر خام إلى كاميرا
ملساء وبقعة ضوء؛ لا شيء قبلها اكتشف أين يستقر
المؤشر نفسه (نصف قطر × مدة) وحوّل الاستقرارات
ودفعات الكتابة وعناقيد النقرات إلى مفتاحية
تكبير مدمجة بمقياس من الانتشار وقاس احتواء
المؤشر المستقر لكل إطار استقرار.

- :func:`settlezoom_compile` اكتشاف الاستقرارات
  والمفتاحية وقياسهما.
- :func:`settlezoom_at` الكاميرا عند زمن.
- :func:`settlezoom_png_bytes` ورقة اتصال PNG.
- :func:`settlezoom_svg_text` خريطة الاستقرارات SVG.
- :func:`settlezoom_chapters_text` فصول المفتاحية.
- :func:`settlezoom_manifest_text` بيان الاستقرارات
  والمفتاحية.
- البوابة ``settlezoom_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, events, duration_s, fps, width, height,
  settle_s, settle_radius, hold_s, ease_s,
  min_zoom, max_zoom, merge_gap_s, merge_dist,
  typing_gap_s, click_gap_s, captions, rendered,
  status, accepted} بست ضمانات. الإعفاءات بكود
  دقيق + سبب.

حد صريح: مضيف FollowCursor المسجّل وأي رندر MP4
يبقون خارجًا؛ البوابة تكتشف الاستقرارات على سجل
الأحداث المعلن هنا محليًا وتحكم عليها.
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

CAPABILITY = "film.settlezoom"

SETTLEZOOM_GUARANTEES = (
    ("declared", "board declared; licence MIT "
     "(FollowCursor settlement model per author "
     "blog; contract only, recorder host outside, "
     "no code copied)"),
    ("detected", "settlements (cursor within a "
     "small radius for at least settle_s), typing "
     "bursts and click clusters detected from the "
     "cursor event log; outside and out-of-order "
     "events named"),
    ("keyframed", "each settlement/burst/cluster "
     "becomes a zoom keyframe (t, centre, scale "
     "by spread, hold); keyframes close in time "
     "and space merge, long idle gaps named"),
    ("eased", "camera interpolates between "
     "keyframes with smoothstep, zooms out to "
     "1.0 in long gaps, crop clamped in frame; "
     "settled-cursor containment measured per "
     "settlement frame"),
    ("captioned", "caption coverage and reading "
     "speed measured; unlabelled keyframes, "
     "no-clicks and no-typing named"),
    ("rendered", "contact sheet, SVG map, "
     "chapters and manifest compiled "
     "deterministically and hashed; tampered "
     "blocks"),
)
SETTLEZOOM_STATUSES = ("completed", "failed")
SETTLEZOOM_MAX_EVENTS = 4096
SETTLEZOOM_KINDS = ("move", "click", "key")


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
            events) > SETTLEZOOM_MAX_EVENTS:
        raise ValueError(
            "events 0..%d" % SETTLEZOOM_MAX_EVENTS)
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
        if kind not in SETTLEZOOM_KINDS:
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


def _summarise(group, kind, prefix, pos):
    """One detected group: centre, spread, label."""
    cx = sum(e["x"] for e in group) / len(group)
    cy = sum(e["y"] for e in group) / len(group)
    spread = max(
        ((e["x"] - cx) ** 2
         + (e["y"] - cy) ** 2) ** 0.5
        for e in group)
    return {
        "id": "%s-%d" % (prefix, pos + 1),
        "kind": kind,
        "start_s": group[0]["t"],
        "end_s": group[-1]["t"],
        "t": round((group[0]["t"]
                    + group[-1]["t"]) / 2.0, 6),
        "centre": [round(cx, 3), round(cy, 3)],
        "spread": round(spread, 3),
        "events": len(group),
        "label": next((e["label"] for e in group
                       if e["label"]), "")}


def _settlements(ordered, settle_s, settle_radius):
    """Greedy anchor scan: a run staying within the
    radius of its first event for >= settle_s."""
    found, i = [], 0
    while i < len(ordered):
        anchor = ordered[i]
        j = i + 1
        while j < len(ordered) and (
                (ordered[j]["x"] - anchor["x"]) ** 2
                + (ordered[j]["y"] - anchor["y"]) ** 2
                ) ** 0.5 <= settle_radius:
            j += 1
        group = ordered[i:j]
        if group[-1]["t"] - group[0]["t"] >= settle_s:
            found.append(_summarise(
                group, "settlement", "settle",
                len(found)))
            i = j
        else:
            i += 1
    return found


def _clusters(ordered, kind, gap_s, minimum, name,
              prefix):
    """Same-kind events chained by gaps <= gap_s."""
    found, group = [], []
    for event in ordered:
        if event["kind"] != kind:
            continue
        if group and event["t"] - group[-1]["t"] > gap_s:
            if len(group) >= minimum:
                found.append(_summarise(
                    group, name, prefix, len(found)))
            group = []
        group.append(event)
    if len(group) >= minimum:
        found.append(_summarise(
            group, name, prefix, len(found)))
    return found


def _scale_for(spread, width, height, min_zoom,
               max_zoom):
    """Fit by spread, clamped to [min_zoom, max_zoom]."""
    fit = min(width, height) / (2.0 * (spread + 200.0))
    return fit, min(max(fit, min_zoom), max_zoom)


def _keyframes(sources, duration, hold_s, ease_s,
               width, height, min_zoom, max_zoom,
               merge_gap_s, merge_dist):
    """Detected groups -> merged zoom keyframes;
    returns (keyframes, raw_count, merged, idle_gaps)."""
    raw_keyframes = []
    for source in sources:
        fit, scale = _scale_for(
            source["spread"], width, height,
            min_zoom, max_zoom)
        raw_keyframes.append({
            "kind": source["kind"],
            "source": source["id"],
            "start_s": source["start_s"],
            "end_s": source["end_s"],
            "t": source["t"],
            "centre": source["centre"],
            "spread": source["spread"],
            "events": source["events"],
            "label": source["label"],
            "fit_scale": round(fit, 6),
            "scale": round(scale, 6),
            "clamped": ("max" if fit > max_zoom else
                        "min" if fit < min_zoom else None),
            "hold_s": round(source["end_s"]
                            - source["start_s"]
                            + hold_s, 6)})
    kind_order = {"settlement": 0, "typing": 1,
                  "clicks": 2}
    raw_keyframes.sort(key=lambda k: (
        k["start_s"], kind_order[k["kind"]],
        k["t"], k["source"]))
    keyframes, merged = [], 0
    for frame_k in raw_keyframes:
        if keyframes:
            prev = keyframes[-1]
            dist = ((frame_k["centre"][0]
                     - prev["centre"][0]) ** 2
                    + (frame_k["centre"][1]
                       - prev["centre"][1]) ** 2) ** 0.5
            if frame_k["start_s"] <= prev["end_s"] \
                    + merge_gap_s and dist <= merge_dist:
                total = prev["events"] + frame_k["events"]
                prev["centre"] = [
                    round((prev["centre"][0]
                           * prev["events"]
                           + frame_k["centre"][0]
                           * frame_k["events"]) / total, 3),
                    round((prev["centre"][1]
                           * prev["events"]
                           + frame_k["centre"][1]
                           * frame_k["events"]) / total, 3)]
                prev["start_s"] = min(prev["start_s"],
                                      frame_k["start_s"])
                prev["end_s"] = max(prev["end_s"],
                                    frame_k["end_s"])
                prev["t"] = round(
                    (prev["start_s"] + prev["end_s"])
                    / 2.0, 6)
                prev["spread"] = round(max(
                    prev["spread"], frame_k["spread"],
                    dist / 2.0), 3)
                fit, scale = _scale_for(
                    prev["spread"], width, height,
                    min_zoom, max_zoom)
                prev["fit_scale"] = round(fit, 6)
                prev["scale"] = round(max(
                    prev["scale"], scale), 6)
                prev["clamped"] = (
                    "max" if prev["fit_scale"] > max_zoom
                    else "min"
                    if prev["fit_scale"] < min_zoom
                    else None)
                prev["events"] = total
                prev["kinds"].append(frame_k["kind"])
                prev["sources"].append(frame_k["source"])
                if not prev["label"]:
                    prev["label"] = frame_k["label"]
                prev["hold_s"] = round(
                    prev["end_s"] - prev["start_s"]
                    + hold_s, 6)
                merged += 1
                continue
        keyframes.append({
            "start_s": frame_k["start_s"],
            "end_s": frame_k["end_s"], "t": frame_k["t"],
            "centre": list(frame_k["centre"]),
            "spread": frame_k["spread"],
            "events": frame_k["events"],
            "label": frame_k["label"],
            "fit_scale": frame_k["fit_scale"],
            "scale": frame_k["scale"],
            "clamped": frame_k["clamped"],
            "hold_s": frame_k["hold_s"],
            "kinds": [frame_k["kind"]],
            "sources": [frame_k["source"]]})
    for pos, frame_k in enumerate(keyframes):
        frame_k["id"] = "key-%d" % (pos + 1)
        frame_k["window"] = [
            round(max(0.0, frame_k["start_s"] - ease_s), 6),
            round(min(duration,
                      frame_k["end_s"] + hold_s), 6)]
    idle_gaps = []
    for prev, nxt in zip(keyframes, keyframes[1:]):
        gap = nxt["window"][0] - prev["window"][1]
        if gap > 0:
            idle_gaps.append({
                "start_s": prev["window"][1],
                "end_s": nxt["window"][0],
                "duration_s": round(gap, 6)})
    return keyframes, len(raw_keyframes), merged, idle_gaps


def _camera_at(keyframes, width, height, ease_s, t):
    """Smoothstep-blended keyframe camera wanted at t:
    (lead keyframe, centre x, centre y, scale)."""
    weights = []
    for frame_k in keyframes:
        start, end = frame_k["window"]
        if start <= t < end:
            into = (t - start) / ease_s
            outof = (end - t) / ease_s
            frac = max(min(into, outof, 1.0), 0.0)
            weights.append((
                frame_k,
                frac * frac * (3.0 - 2.0 * frac)))
    if not weights:
        return None, width / 2.0, height / 2.0, 1.0
    total_w = sum(w for _, w in weights)
    lead = max(weights, key=lambda pair: pair[1])[0]
    if total_w >= 1.0:
        cx = sum(k["centre"][0] * w
                 for k, w in weights) / total_w
        cy = sum(k["centre"][1] * w
                 for k, w in weights) / total_w
        scale = sum(k["scale"] * w
                    for k, w in weights) / total_w
    else:
        cx = sum(k["centre"][0] * w
                 for k, w in weights) \
            + (1.0 - total_w) * width / 2.0
        cy = sum(k["centre"][1] * w
                 for k, w in weights) \
            + (1.0 - total_w) * height / 2.0
        scale = 1.0 + sum(
            (k["scale"] - 1.0) * w
            for k, w in weights)
    return lead, cx, cy, scale


def _samples(keyframes, settlements, frames, fps,
             width, height, ease_s):
    """Per-frame camera; returns (samples, travel,
    peak, contained, settle_frames, zoom_frames)."""
    samples = []
    cx, cy = width / 2.0, height / 2.0
    scale = 1.0
    travel = peak_speed = 0.0
    prev = None
    contained = settle_frames = zoom_frames = 0
    alpha = 1.0 - 2.718281828 ** (-3.0 / fps)
    for frame in range(frames + 1):
        t = frame / fps
        lead, tx, ty, desired = _camera_at(
            keyframes, width, height, ease_s, t)
        cx += (tx - cx) * alpha
        cy += (ty - cy) * alpha
        scale += (desired - scale) * alpha
        crop_w, crop_h = width / scale, height / scale
        left = min(max(cx - crop_w / 2.0, 0.0),
                   width - crop_w)
        top = min(max(cy - crop_h / 2.0, 0.0),
                  height - crop_h)
        if scale > 1.01:
            zoom_frames += 1
        for settle in settlements:
            if settle["start_s"] <= t <= settle["end_s"]:
                settle_frames += 1
                sx, sy = settle["centre"]
                r = settle["spread"]
                if left <= sx - r and top <= sy - r \
                        and sx + r <= left + crop_w \
                        and sy + r <= top + crop_h:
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
            "keyframe": lead["id"] if lead else None,
            "kinds": list(lead["kinds"]) if lead else []})
    return (samples, travel, peak_speed, contained,
            settle_frames, zoom_frames)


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


def settlezoom_compile(title, events, duration_s,
                       fps=30, width=1920, height=1080,
                       settle_s=0.8, settle_radius=60,
                       hold_s=1.2, ease_s=0.6,
                       min_zoom=1.2, max_zoom=2.5,
                       merge_gap_s=1.0, merge_dist=320,
                       typing_gap_s=1.0,
                       click_gap_s=1.5, captions=None):
    """Compile settlement zoom keyframes.

    ``events`` is a cursor log [{t, kind, x, y,
    label}] with kind move/click/key. A settlement
    is the cursor staying within ``settle_radius``
    px for at least ``settle_s``; typing bursts
    (key clusters, gap <= ``typing_gap_s``) and
    click clusters (gap <= ``click_gap_s``) are
    detected too. Each becomes a zoom keyframe
    (t, centre, scale by cluster spread, hold);
    keyframes close in time and space merge; the
    camera interpolates between keyframes with
    smoothstep and zooms out to 1.0 in long gaps;
    crop clamped in the ``width`` x ``height``
    frame, settled-cursor containment and caption
    coverage measured per frame. Structural
    problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("settlezoom title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    settle_s = _num(settle_s, "settle_s")
    settle_radius = _num(settle_radius, "settle_radius")
    hold_s = _num(hold_s, "hold_s")
    ease_s = _num(ease_s, "ease_s")
    min_zoom = _num(min_zoom, "min_zoom")
    max_zoom = _num(max_zoom, "max_zoom")
    merge_gap_s = _num(merge_gap_s, "merge_gap_s")
    merge_dist = _num(merge_dist, "merge_dist")
    typing_gap_s = _num(typing_gap_s, "typing_gap_s")
    click_gap_s = _num(click_gap_s, "click_gap_s")
    if min(duration, fps, width, height) <= 0 \
            or settle_s <= 0 or settle_radius <= 0 \
            or hold_s < 0 or ease_s <= 0 \
            or min_zoom < 1.0 or max_zoom < min_zoom \
            or merge_gap_s < 0 or merge_dist < 0 \
            or typing_gap_s <= 0 or click_gap_s <= 0:
        raise ValueError(
            "duration/fps/frame/settle/hold/ease/"
            "zoom/merge/gap invalid")
    parsed, out_of_order = _parse_events(
        events, duration, width, height)
    ordered = sorted(parsed, key=lambda e: (
        e["t"], e["index"]))
    settlements = _settlements(
        ordered, settle_s, settle_radius)
    bursts = _clusters(ordered, "key", typing_gap_s, 3,
                       "typing", "burst")
    click_clusters = _clusters(
        ordered, "click", click_gap_s, 2,
        "clicks", "cluster")
    keyframes, raw_count, merged, idle_gaps = _keyframes(
        settlements + bursts + click_clusters,
        duration, hold_s, ease_s, width, height,
        min_zoom, max_zoom, merge_gap_s, merge_dist)
    long_gaps = [g for g in idle_gaps
                 if g["duration_s"] >= 1.0]
    frames = int(round(duration * fps))
    samples, travel, peak_speed, contained, \
        settle_frames, zoom_frames = _samples(
            keyframes, settlements, frames, fps,
            width, height, ease_s)
    caption_spans, covered, fast_captions = _captions(
        captions, duration)
    zoom_time = sum(k["window"][1] - k["window"][0]
                    for k in keyframes)
    counts = {kind: sum(1 for e in parsed
                        if e["kind"] == kind)
              for kind in SETTLEZOOM_KINDS}
    out = {
        "title": title, "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "settle_s": settle_s,
        "settle_radius": settle_radius,
        "hold_s": hold_s, "ease_s": ease_s,
        "min_zoom": min_zoom, "max_zoom": max_zoom,
        "merge_gap_s": merge_gap_s,
        "merge_dist": merge_dist,
        "typing_gap_s": typing_gap_s,
        "click_gap_s": click_gap_s,
        "frames": frames, "events": parsed,
        "settlements": settlements, "bursts": bursts,
        "click_clusters": click_clusters,
        "keyframes": keyframes,
        "samples": samples, "captions": caption_spans,
        "stats": {
            "events": len(parsed),
            "moves": counts["move"],
            "clicks": counts["click"],
            "keys": counts["key"],
            "settlements": len(settlements),
            "typing_bursts": len(bursts),
            "click_clusters": len(click_clusters),
            "raw_keyframes": raw_count,
            "keyframes": len(keyframes),
            "merged": merged,
            "idle_gaps": len(long_gaps),
            "gaps": idle_gaps,
            "longest_gap_s": round(max(
                (g["duration_s"] for g in idle_gaps),
                default=0.0), 6),
            "duration_s": round(duration, 6),
            "frames": frames,
            "zoom_time_s": round(zoom_time, 6),
            "zoom_coverage": round(
                zoom_time / duration, 6),
            "max_scale": round(max(
                (s["scale"] for s in samples),
                default=1.0), 6),
            "containment": round(
                contained / settle_frames, 6)
            if settle_frames else 0.0,
            "contained_frames": contained,
            "settlement_frames": settle_frames,
            "zoom_frames": zoom_frames,
            "camera_travel_px": round(travel, 3),
            "peak_speed_px_s": round(peak_speed, 3),
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "outside_events": [
                e["index"] for e in parsed
                if not e["inside"]],
            "unlabelled_keyframes": [
                k["id"] for k in keyframes
                if not k["label"]],
            "excessive_zoom": [
                k["id"] for k in keyframes
                if k["clamped"] == "max"],
            "out_of_order": out_of_order,
            "no_events": not parsed,
            "no_settlements": not settlements,
            "no_clicks": counts["click"] == 0,
            "no_typing": counts["key"] == 0}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def _compile_args(title, events, duration_s, fps,
                  width, height, settle_s,
                  settle_radius, hold_s, ease_s,
                  min_zoom, max_zoom, merge_gap_s,
                  merge_dist, typing_gap_s,
                  click_gap_s, captions):
    return settlezoom_compile(
        title, events, duration_s, fps, width, height,
        settle_s, settle_radius, hold_s, ease_s,
        min_zoom, max_zoom, merge_gap_s, merge_dist,
        typing_gap_s, click_gap_s, captions)


def settlezoom_at(title, events, duration_s, time_s,
                  fps=30, width=1920, height=1080,
                  settle_s=0.8, settle_radius=60,
                  hold_s=1.2, ease_s=0.6,
                  min_zoom=1.2, max_zoom=2.5,
                  merge_gap_s=1.0, merge_dist=320,
                  typing_gap_s=1.0, click_gap_s=1.5,
                  captions=None):
    """Camera state at ``time_s``: scale, centre,
    crop, active keyframe and its kinds.
    Out-of-range raises."""
    req = _compile_args(
        title, events, duration_s, fps, width, height,
        settle_s, settle_radius, hold_s, ease_s,
        min_zoom, max_zoom, merge_gap_s, merge_dist,
        typing_gap_s, click_gap_s, captions)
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
            "keyframe": sample["keyframe"],
            "kinds": sample["kinds"]}


def settlezoom_chapters_text(title, events, duration_s,
                             fps=30, width=1920,
                             height=1080, settle_s=0.8,
                             settle_radius=60,
                             hold_s=1.2, ease_s=0.6,
                             min_zoom=1.2, max_zoom=2.5,
                             merge_gap_s=1.0,
                             merge_dist=320,
                             typing_gap_s=1.0,
                             click_gap_s=1.5,
                             captions=None):
    """One chapter line per zoom keyframe."""
    req = _compile_args(
        title, events, duration_s, fps, width, height,
        settle_s, settle_radius, hold_s, ease_s,
        min_zoom, max_zoom, merge_gap_s, merge_dist,
        typing_gap_s, click_gap_s, captions)
    lines = [
        "%s %.3f..%.3f %s %s (%.2fx, hold %.2fs)"
        % (frame_k["id"], frame_k["start_s"],
           frame_k["end_s"],
           "+".join(frame_k["kinds"]),
           frame_k["label"] or "unlabelled",
           frame_k["scale"], frame_k["hold_s"])
        for frame_k in req["keyframes"]]
    return "\n".join(lines) + ("\n" if lines else "")


def settlezoom_manifest_text(title, events, duration_s,
                             fps=30, width=1920,
                             height=1080, settle_s=0.8,
                             settle_radius=60,
                             hold_s=1.2, ease_s=0.6,
                             min_zoom=1.2, max_zoom=2.5,
                             merge_gap_s=1.0,
                             merge_dist=320,
                             typing_gap_s=1.0,
                             click_gap_s=1.5,
                             captions=None):
    """Settlement/keyframe/camera manifest."""
    req = _compile_args(
        title, events, duration_s, fps, width, height,
        settle_s, settle_radius, hold_s, ease_s,
        min_zoom, max_zoom, merge_gap_s, merge_dist,
        typing_gap_s, click_gap_s, captions)
    st = req["stats"]
    lines = ["# settlezoom %s %.3fs %d frames %d "
             "settlements %d bursts %d clusters %d "
             "keyframes (merged %d) zoom %.0f%% max "
             "%.2fx contained %.0f%% captions %.0f%% "
             "sha %s"
             % (req["title"], st["duration_s"],
                st["frames"], st["settlements"],
                st["typing_bursts"],
                st["click_clusters"], st["keyframes"],
                st["merged"],
                100 * st["zoom_coverage"],
                st["max_scale"],
                100 * st["containment"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for settle in req["settlements"]:
        lines.append(
            "settlement %s %.3f..%.3f %s centre "
            "%.0f,%.0f spread %.0f events %d"
            % (settle["id"], settle["start_s"],
               settle["end_s"], settle["label"],
               settle["centre"][0], settle["centre"][1],
               settle["spread"], settle["events"]))
    for frame_k in req["keyframes"]:
        lines.append(
            "keyframe %s t=%.3f %.3f..%.3f %s %s "
            "scale %.2fx hold %.2fs"
            % (frame_k["id"], frame_k["t"],
               frame_k["start_s"], frame_k["end_s"],
               "+".join(frame_k["kinds"]),
               frame_k["label"], frame_k["scale"],
               frame_k["hold_s"]))
    lines.append(
        "camera travel %.0fpx peak %.0fpx/s idle "
        "gaps %d longest %.2fs settlement frames %d "
        "zoom frames %d"
        % (st["camera_travel_px"],
           st["peak_speed_px_s"], st["idle_gaps"],
           st["longest_gap_s"],
           st["settlement_frames"], st["zoom_frames"]))
    return "\n".join(lines) + "\n"


def settlezoom_png_bytes(title, events, duration_s,
                         fps=30, width=1920,
                         height=1080, settle_s=0.8,
                         settle_radius=60,
                         hold_s=1.2, ease_s=0.6,
                         min_zoom=1.2, max_zoom=2.5,
                         merge_gap_s=1.0,
                         merge_dist=320,
                         typing_gap_s=1.0,
                         click_gap_s=1.5,
                         captions=None):
    """Contact sheet: events, settlements, keyframes."""
    from PIL import Image, ImageDraw
    req = _compile_args(
        title, events, duration_s, fps, width, height,
        settle_s, settle_radius, hold_s, ease_s,
        min_zoom, max_zoom, merge_gap_s, merge_dist,
        typing_gap_s, click_gap_s, captions)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20), "settlezoom %s: %.1fs %d "
              "settlements %d keyframes max %.2fx "
              "contained %.0f%%"
              % (req["title"], st["duration_s"],
                 st["settlements"], st["keyframes"],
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
    for pos, settle in enumerate(req["settlements"]):
        colour = colours[pos % len(colours)]
        cx = 90 + settle["centre"][0] * sx
        cy = 60 + settle["centre"][1] * sy
        r = max(settle["spread"] * sx, 14)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                     outline=colour, width=3)
        draw.text((cx + r + 6, cy - 6),
                  "%s %s" % (settle["id"],
                             settle["label"]),
                  fill=colour)
    kind_colours = {"move": (150, 160, 190),
                    "click": (240, 240, 245),
                    "key": (232, 179, 75)}
    for event in req["events"]:
        x = 90 + event["x"] * sx
        y = 60 + event["y"] * sy
        draw.ellipse([x - 4, y - 4, x + 4, y + 4],
                     fill=kind_colours[event["kind"]])
    total = max(st["duration_s"], 1e-9)
    for frame_k in req["keyframes"]:
        x0 = 90 + frame_k["window"][0] / total * 920
        x1 = 90 + frame_k["window"][1] / total * 920
        draw.rectangle([x0, 440, x1, 472],
                       fill=(95, 143, 209))
        draw.text((x0 + 4, 448), frame_k["id"],
                  fill=(20, 20, 28))
    lines = [
        "zoom coverage %.0f%% captions %.0f%% "
        "bursts %d clusters %d merged %d"
        % (100 * st["zoom_coverage"],
           100 * st["caption_coverage"],
           st["typing_bursts"], st["click_clusters"],
           st["merged"]),
        "camera travel %.0fpx peak %.0fpx/s idle "
        "gaps %d"
        % (st["camera_travel_px"],
           st["peak_speed_px_s"], st["idle_gaps"]),
        "settlezoom sha %s" % req["sha256"][:16]]
    y = 500
    for line in lines:
        draw.text((30, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def settlezoom_svg_text(title, events, duration_s,
                        fps=30, width=1920,
                        height=1080, settle_s=0.8,
                        settle_radius=60,
                        hold_s=1.2, ease_s=0.6,
                        min_zoom=1.2, max_zoom=2.5,
                        merge_gap_s=1.0,
                        merge_dist=320,
                        typing_gap_s=1.0,
                        click_gap_s=1.5,
                        captions=None):
    """Settlements + keyframes as SVG."""
    req = _compile_args(
        title, events, duration_s, fps, width, height,
        settle_s, settle_radius, hold_s, ease_s,
        min_zoom, max_zoom, merge_gap_s, merge_dist,
        typing_gap_s, click_gap_s, captions)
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
    for pos, settle in enumerate(req["settlements"]):
        colour = colours[pos % len(colours)]
        cx = 40 + settle["centre"][0] * sx
        cy = 40 + settle["centre"][1] * sy
        r = max(settle["spread"] * sx, 14)
        parts.append(
            '<circle cx="%.1f" cy="%.1f" r="%.1f" '
            'fill="none" stroke="%s" '
            'stroke-width="3"/>' % (cx, cy, r, colour))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="%s" '
            'font-size="12">%s %s</text>'
            % (cx + r + 6, cy, colour, settle["id"],
               settle["label"]))
    for event in req["events"]:
        parts.append(
            '<circle cx="%.1f" cy="%.1f" r="4" '
            'fill="#f0f0f5"/>'
            % (40 + event["x"] * sx,
               40 + event["y"] * sy))
    total = max(st["duration_s"], 1e-9)
    for frame_k in req["keyframes"]:
        x = 40 + frame_k["window"][0] / total * 880
        w = (frame_k["window"][1]
             - frame_k["window"][0]) / total * 880
        parts.append(
            '<rect x="%.1f" y="430" width="%.1f" '
            'height="26" fill="#5f8fd1"/>' % (x, w))
    parts.append(
        '<text x="40" y="520" fill="#b4b4c3" '
        'font-size="13">settlezoom %s: %.1fs, %d '
        'settlements, %d keyframes, max %.2fx, '
        'contained %.0f%%, captions %.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["settlements"], st["keyframes"],
           st["max_scale"],
           100 * st["containment"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "settle_s": d.get("settle_s", 0.8),
            "settle_radius": d.get("settle_radius", 60),
            "hold_s": d.get("hold_s", 1.2),
            "ease_s": d.get("ease_s", 0.6),
            "min_zoom": d.get("min_zoom", 1.2),
            "max_zoom": d.get("max_zoom", 2.5),
            "merge_gap_s": d.get("merge_gap_s", 1.0),
            "merge_dist": d.get("merge_dist", 320),
            "typing_gap_s": d.get("typing_gap_s", 1.0),
            "click_gap_s": d.get("click_gap_s", 1.5),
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
        add("settlezoom-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("settlezoom-licence", "error",
            "licence %r is not MIT" % (d.get("licence"),),
            "declare MIT; the FollowCursor recorder "
            "host stays outside, contract only")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = settlezoom_compile(
            d.get("title"), d.get("events"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("settlezoom-invalid-input", "error", str(exc),
            "declare events the detector can hold",
            "detected")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"settlements": st["settlements"],
                 "keyframes": st["keyframes"],
                 "duration_s": st["duration_s"],
                 "frames": st["frames"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_settlements"],
             "settlezoom-no-settlements", "error",
             "cursor never settles long enough",
             "declare a log where the cursor "
             "settles", "detected"),
            (st["outside_events"],
             "settlezoom-cursor-outside", "error",
             "event(s) outside the frame: %s"
             % (st["outside_events"],),
             "keep cursor events in frame", "detected"),
            (st["settlement_frames"]
             and st["containment"] < 0.9,
             "settlezoom-containment", "error",
             "settled cursor inside crop only "
             "%.0f%% of settlement frames"
             % (100 * st["containment"]),
             "lower max_zoom or spread settlements",
             "eased"),
            (st["caption_coverage"] < 0.5,
             "settlezoom-caption-coverage", "error",
             "captions cover only %.0f%%"
             % (100 * st["caption_coverage"]),
             "caption at least half the clip",
             "captioned"),
            (st["unlabelled_keyframes"],
             "settlezoom-unlabelled", "warning",
             "unlabelled keyframe(s): %s"
             % (st["unlabelled_keyframes"],),
             "label events for chapters", "keyframed"),
            (st["no_clicks"],
             "settlezoom-no-clicks", "warning",
             "no clicks in the cursor log",
             "record clicks or accept settlements "
             "only", "detected"),
            (st["no_typing"],
             "settlezoom-no-typing", "warning",
             "no key events in the cursor log",
             "record typing or accept settlements "
             "only", "detected"),
            (st["excessive_zoom"],
             "settlezoom-excessive-zoom", "warning",
             "fit clamped at max zoom for: %s"
             % (st["excessive_zoom"],),
             "raise max_zoom or accept softer zoom",
             "keyframed"),
            (st["peak_speed_px_s"] > 2400,
             "settlezoom-fast-camera", "warning",
             "camera peak %.0fpx/s"
             % st["peak_speed_px_s"],
             "spread settlements; camera whips",
             "eased"),
            (st["fast_captions"],
             "settlezoom-fast-caption", "warning",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "captioned"),
            (st["out_of_order"],
             "settlezoom-out-of-order", "warning",
             "%d event(s) out of time order"
             % st["out_of_order"],
             "sort the cursor log", "detected"),
        ]
        for hit, code, severity, message, hint, guar \
                in checks:
            if hit:
                add(code, severity, message, hint, guar)
        if complete:
            if rendered != proof:
                add("settlezoom-rendered-mismatch",
                    "error",
                    "rendered keyframes differ from "
                    "settlezoom_compile output",
                    "ship settlezoom_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SETTLEZOOM_STATUSES:
        add("settlezoom-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("settlezoom-output-failed", "error",
            "settlezoom marked failed",
            "recompile the keyframes; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "settlezoom", raw, accepted,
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
            "settlezoom bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "events": d.get("events"),
           "duration_s": d.get("duration_s")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def settlezoom_plan(d):
    """Plan the settlement zoom gate. ``d`` is
    {"board": {"name"}, "licence": "MIT",
    "title", "events", "duration_s", "fps",
    "width", "height", "settle_s",
    "settle_radius", "hold_s", "ease_s",
    "min_zoom", "max_zoom", "merge_gap_s",
    "merge_dist", "typing_gap_s", "click_gap_s",
    "captions",
    "rendered": <settlezoom_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("settlezoom", _normalise,
                      _evaluate, d)


def settlezoom_check(plan):
    """Validate a :func:`settlezoom_plan` dict; findings
    are re-derived, never trusted from the plan."""
    return _gate_check("settlezoom", "a", _evaluate,
                       settlezoom_coverage, plan)


def settlezoom_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(settlezoom_check,
                        settlezoom_text, plan)


def settlezoom_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("settlezoom", settlezoom_check,
                      plan)


def settlezoom_coverage():
    """The six settlement zoom guarantees, all
    enforced, plus honest pipeline coverage: this
    module detects settlements, typing bursts and
    click clusters, compiles merged zoom
    keyframes and chapters/manifest itself; the
    FollowCursor recorder host that inspired the
    shape and any MP4 render stay outside."""
    return {"total": len(SETTLEZOOM_GUARANTEES),
            "enforced": len(SETTLEZOOM_GUARANTEES),
            "guarantees": [g[0]
                           for g in SETTLEZOOM_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "board, MIT licence"},
                {"stage": "detected", "status": "covered",
                 "note": "settlements/bursts/clusters"},
                {"stage": "keyframed", "status": "covered",
                 "note": "scale by spread, merged"},
                {"stage": "eased", "status": "covered",
                 "note": "smoothstep, crop clamped"},
                {"stage": "captioned", "status": "covered",
                 "note": "coverage, reading speed"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, events,
    duration_s} فيُجمَّع الاكتشاف هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "settlezoom needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("events") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "settlezoom needs rendered, or "
                "title+events+duration_s")
        bundle["rendered"] = settlezoom_compile(
            bundle["title"], bundle["events"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = settlezoom_report(settlezoom_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة التكبير عند استقرار المؤشر: من سجل "
        "أحداث مؤشر تُكتشف الاستقرارات (بقاء داخل "
        "نصف قطر مدة كافية) ودفعات الكتابة وعناقيد "
        "النقرات وتتحول إلى مفتاحية تكبير بمقياس من "
        "الانتشار تندمج القريبة منها زمنًا ومكانًا، "
        "والكاميرا تستوفي بتخفيف smoothstep وتخرج "
        "إلى 1.0 في الفجوات الطويلة والقصّ محصور "
        "داخل المصدر، واحتواء المؤشر المستقر يُقاس "
        "لكل إطار استقرار، وورقة PNG وخريطة SVG "
        "وفصول وبيان قبل الشحن",
        "board{name}, licence, title, events, "
        "duration_s, fps?, width?, height?, "
        "settle_s?, settle_radius?, hold_s?, "
        "ease_s?, min_zoom?, max_zoom?, "
        "merge_gap_s?, merge_dist?, typing_gap_s?, "
        "click_gap_s?, captions?, rendered? | "
        "title+events+duration_s, accepted?"),
}
