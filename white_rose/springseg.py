"""بوابة مقاطع التكبير النابضة المندمجة (film.springseg).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``springseg`` في القلم الحي: المقطع المعلن
من إطارات نقر مفتاحية هو الوحدة، وكل مقطع يحمل
نابضه الخاص (صلابة ``stiffness`` ونسبة تخميد
``damping_ratio``)؛ المتداخلة أو المتجاورة القريبة
مكانًا ومقياسًا ونابضًا تندمج في مقطع واحد بمركز
ومقياس ونابض موزونين بالمدة محتفظًا بكل عنوان
وعضو، ومركز الكاميرا ولوغاريتم مقياسها يُكاملان
لكل إطار بنابض من الدرجة الثانية (مخمد حرجيًا
افتراضيًا) نحو المقطع النشط وتخرج إلى 1.0 في
الفجوات والقصّ محصور داخل إطار المصدر، والتجاوز
عن مقياس الهدف وزمن استقرار كل مقطع واحتواء
المركز داخل القصّ تُقاس، وتغطية التعليقات وسرعة
قراءتها تُقاسان والمقاطع ناقصة التخميد وغير
المستقرة والمتداخلة غير المندمجة تُسمّى، وورقة
PNG وخريطة SVG وفصول وبيان تُجمَّع حتميًا وتُهشَّم.
نموذج velvet-cast مدروس منها (MIT كما دوّنه القلم
من منشور المؤلف؛ المضيف المسجّل نفسه غير مضمّن
ولا أي رندر MP4) — عقد فقط، لا مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.clickblock`` كتل قابلة للتحرير تلقائية من
النقرات ويدوية معلنة، و``film.springcam`` تسريع
خمول ونقرات أهدافًا لكاميرا نابض، و
``film.settlezoom`` استقرارات المؤشر ودفعات الكتابة
وعناقيد النقرات إلى مفتاحية، و``film.elemzoom``
كل نقرة تُحلّ إلى أصغر عنصر مكتشف حاوٍ، و
``film.caretzoom`` مناطق من دفعات الكتابة ومركز
يتبع مؤشر النص؛ لا شيء قبلها جعل مقاطع إطارات
النقر المعلنة وحدةً لكلٍّ منها نابضه الخاص تندمج
بقرب المكان والمقياس والنابض وقاس التجاوز
والاستقرار لكل مقطع.

- :func:`springseg_compile` دمج المقاطع وقياس
  الكاميرا النابضة.
- :func:`springseg_at` الكاميرا عند زمن.
- :func:`springseg_png_bytes` ورقة اتصال PNG.
- :func:`springseg_svg_text` خريطة المقاطع SVG.
- :func:`springseg_chapters_text` فصول المقاطع.
- :func:`springseg_manifest_text` بيان المقاطع
  والنابض.
- البوابة ``springseg_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, segments, duration_s, fps, width, height,
  merge_gap_s, merge_dist, scale_tol, stiffness,
  damping_ratio, min_zoom, max_zoom, captions,
  rendered, status, accepted} بست ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف velvet-cast المسجّل وأي رندر MP4
يبقون خارجًا؛ البوابة تدمج المقاطع المعلنة هنا
محليًا وتحكم عليها.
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

CAPABILITY = "film.springseg"

SPRINGSEG_GUARANTEES = (
    ("declared", "board named and licence MIT "
     "(velvet-cast MIT per author post)"),
    ("segmented", "declared click-keyframe zoom "
     "segments parsed with centre, scale, label "
     "and per-segment spring stiffness/damping; "
     "outside, unlabelled and out-of-order named"),
    ("merged", "overlapping or adjacent segments "
     "close in space, scale and spring merge into "
     "one segment keeping every label; unmerged "
     "overlaps named"),
    ("sprung", "camera centre and log-scale are "
     "integrated per frame by a second-order "
     "spring (critically damped by default), "
     "zooms out to 1.0 in gaps, crop clamped; "
     "overshoot, settle time and centre "
     "containment measured"),
    ("captioned", "caption coverage and reading "
     "speed measured; underdamped segments named"),
    ("rendered", "contact sheet, SVG map, "
     "chapters and manifest compiled "
     "deterministically and hashed; tampered "
     "blocks"),
)
SPRINGSEG_STATUSES = ("completed", "failed")
SPRINGSEG_MAX_SEGMENTS = 4096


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


def _parse_segments(segments, duration, width, height,
                    stiffness, damping_ratio,
                    min_zoom, max_zoom):
    if not isinstance(segments, list):
        raise ValueError("segments must be a list")
    if len(segments) > SPRINGSEG_MAX_SEGMENTS:
        raise ValueError("too many segments")
    parsed = []
    out_of_order = 0
    prev_start = None
    for index, raw in enumerate(segments):
        if not isinstance(raw, dict):
            raise ValueError("segment must be a dict")
        start = _num(raw.get("start_s"),
                     "segment start_s")
        end = _num(raw.get("end_s"), "segment end_s")
        centre = raw.get("centre")
        if isinstance(centre, (list, tuple)) \
                and len(centre) == 2:
            cx = _num(centre[0], "segment centre x")
            cy = _num(centre[1], "segment centre y")
        else:
            cx = _num(raw.get("x"), "segment x")
            cy = _num(raw.get("y"), "segment y")
        scale = _num(raw.get("scale", 2.0),
                     "segment scale")
        stiff = _num(raw.get("stiffness", stiffness),
                     "segment stiffness")
        zeta = _num(raw.get("damping_ratio",
                            damping_ratio),
                    "segment damping_ratio")
        if start < 0 or end <= start or end > duration:
            raise ValueError("segment span invalid")
        if scale < 1.0:
            raise ValueError("segment scale must be >= 1")
        if stiff <= 0 or zeta <= 0:
            raise ValueError("segment spring invalid")
        if prev_start is not None and start < prev_start:
            out_of_order += 1
        prev_start = start
        clamped = ("max" if scale > max_zoom else
                   "min" if scale < min_zoom else None)
        parsed.append({
            "index": index, "start_s": round(start, 6),
            "end_s": round(end, 6),
            "centre": [round(cx, 3), round(cy, 3)],
            "scale": round(min(max(scale, min_zoom),
                               max_zoom), 6),
            "declared_scale": round(scale, 6),
            "stiffness": round(stiff, 6),
            "damping_ratio": round(zeta, 6),
            "label": str(raw.get("label") or "").strip(),
            "inside": 0 <= cx <= width
            and 0 <= cy <= height,
            "clamped": clamped})
    return parsed, out_of_order


def _merge(parsed, merge_gap_s, merge_dist, scale_tol):
    ordered = sorted(parsed, key=lambda s: (s["start_s"],
                                            s["end_s"],
                                            s["index"]))
    merged_segs = []
    merged = overlaps = adjacent = 0
    unmerged_overlaps = []
    for seg in ordered:
        if merged_segs:
            cur = merged_segs[-1]
            gap = seg["start_s"] - cur["end_s"]
            dist = math.hypot(
                seg["centre"][0] - cur["centre"][0],
                seg["centre"][1] - cur["centre"][1])
            spring_ratio = max(seg["stiffness"],
                               cur["stiffness"]) / min(
                                   seg["stiffness"],
                                   cur["stiffness"])
            close = (gap <= merge_gap_s
                     and dist <= merge_dist
                     and abs(seg["scale"] - cur["scale"])
                     <= scale_tol
                     and spring_ratio <= 2.0)
            if gap < 0:
                overlaps += 1
            elif gap <= merge_gap_s:
                adjacent += 1
            if close:
                w_cur = cur["end_s"] - cur["start_s"]
                w_seg = seg["end_s"] - seg["start_s"]
                total_w = w_cur + w_seg
                for key in ("scale", "stiffness",
                            "damping_ratio"):
                    cur[key] = round(
                        (cur[key] * w_cur
                         + seg[key] * w_seg) / total_w, 6)
                cur["centre"] = [
                    round((cur["centre"][i] * w_cur
                           + seg["centre"][i] * w_seg)
                          / total_w, 3) for i in (0, 1)]
                cur["end_s"] = max(cur["end_s"],
                                   seg["end_s"])
                cur["labels"] = cur["labels"] + (
                    [seg["label"]] if seg["label"] else [])
                cur["label"] = cur["labels"][0] \
                    if cur["labels"] else ""
                cur["members"].append(seg["index"])
                cur["inside"] = cur["inside"] \
                    and seg["inside"]
                if seg["clamped"] == "max":
                    cur["clamped"] = "max"
                merged += 1
                continue
            if gap < 0:
                unmerged_overlaps.append(
                    [cur["id"],
                     "seg-%d" % (len(merged_segs) + 1)])
        merged_segs.append({
            "id": "seg-%d" % (len(merged_segs) + 1),
            "start_s": seg["start_s"],
            "end_s": seg["end_s"],
            "centre": list(seg["centre"]),
            "scale": seg["scale"],
            "stiffness": seg["stiffness"],
            "damping_ratio": seg["damping_ratio"],
            "label": seg["label"],
            "labels": [seg["label"]]
            if seg["label"] else [],
            "members": [seg["index"]],
            "inside": seg["inside"],
            "clamped": seg["clamped"]})
    for seg in merged_segs:
        seg["duration_s"] = round(
            seg["end_s"] - seg["start_s"], 6)
        seg["omega"] = round(math.sqrt(seg["stiffness"]), 6)
    return (merged_segs, merged, overlaps, adjacent,
            unmerged_overlaps)


def _samples(merged_segs, frames, fps, width, height,
             stiffness, damping_ratio):
    dt = 1.0 / fps
    cx, cy = width / 2.0, height / 2.0
    vx = vy = 0.0
    log_scale = vlog = 0.0
    samples = []
    travel = peak_speed = 0.0
    prev = None
    contained = seg_frames = zoom_frames = 0
    overshoot = 0.0
    for frame in range(frames + 1):
        t = frame * dt
        active = None
        for seg in merged_segs:
            if seg["start_s"] <= t < seg["end_s"]:
                active = seg
        if active is not None:
            tx, ty = active["centre"]
            tlog = math.log(active["scale"])
            stiff, zeta = (active["stiffness"],
                           active["damping_ratio"])
        else:
            tx, ty, tlog = width / 2.0, height / 2.0, 0.0
            stiff, zeta = stiffness, damping_ratio
        if frame:
            damp = 2.0 * zeta * math.sqrt(stiff)
            vx += (stiff * (tx - cx) - damp * vx) * dt
            vy += (stiff * (ty - cy) - damp * vy) * dt
            vlog += (stiff * (tlog - log_scale)
                     - damp * vlog) * dt
            cx += vx * dt
            cy += vy * dt
            log_scale = max(0.0, log_scale + vlog * dt)
        scale = math.exp(log_scale)
        if active is not None:
            overshoot = max(
                overshoot,
                (scale - active["scale"])
                / active["scale"])
            seg_frames += 1
        crop_w, crop_h = width / scale, height / scale
        left = min(max(cx - crop_w / 2.0, 0.0),
                   width - crop_w)
        top = min(max(cy - crop_h / 2.0, 0.0),
                  height - crop_h)
        if active is not None and active["inside"] and (
                left <= active["centre"][0]
                <= left + crop_w
                and top <= active["centre"][1]
                <= top + crop_h):
            contained += 1
        if scale > 1.01:
            zoom_frames += 1
        if prev is not None:
            step = math.hypot(cx - prev[0], cy - prev[1])
            travel += step
            peak_speed = max(peak_speed, step * fps)
        prev = (cx, cy)
        samples.append({
            "frame": frame, "t": round(t, 6),
            "scale": round(scale, 6),
            "centre": [round(cx, 3), round(cy, 3)],
            "velocity": [round(vx, 3), round(vy, 3)],
            "crop": [round(left, 3), round(top, 3),
                     round(crop_w, 3), round(crop_h, 3)],
            "segment": active["id"] if active else None,
            "labels": list(active["labels"])
            if active else []})
    for seg in merged_segs:
        settle = None
        for sample in samples:
            if sample["t"] < seg["start_s"]:
                continue
            if sample["t"] >= seg["end_s"]:
                break
            err = math.hypot(
                sample["centre"][0] - seg["centre"][0],
                sample["centre"][1] - seg["centre"][1])
            if err <= 12.0 and abs(sample["scale"]
                                   - seg["scale"]) <= 0.05:
                settle = round(
                    sample["t"] - seg["start_s"], 6)
                break
        seg["settle_s"] = settle
    return (samples, travel, peak_speed, contained,
            seg_frames, zoom_frames, overshoot)


def _captions(captions, duration):
    caption_spans = []
    for raw in captions or []:
        if not isinstance(raw, dict):
            raise ValueError("caption must be a dict")
        start = _num(raw.get("start_s"),
                     "caption start_s")
        end = _num(raw.get("end_s"), "caption end_s")
        if start < 0 or end <= start or end > duration:
            raise ValueError("caption span invalid")
        caption_spans.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "text": str(raw.get("text") or "").strip()})
    cursor = covered = 0.0
    for span in sorted(caption_spans,
                       key=lambda s: s["start_s"]):
        if span["end_s"] > cursor:
            covered += span["end_s"] - max(
                cursor, span["start_s"])
            cursor = span["end_s"]
    fast_captions = [
        s["text"][:24] for s in caption_spans
        if s["text"] and len(s["text"].split())
        / (s["end_s"] - s["start_s"]) > 4.0]
    return caption_spans, covered, fast_captions


def springseg_compile(title, segments, duration_s,
                      fps=30, width=1920, height=1080,
                      merge_gap_s=0.3, merge_dist=260,
                      scale_tol=0.25, stiffness=90,
                      damping_ratio=1.0, min_zoom=1.15,
                      max_zoom=2.6, captions=None):
    """Compile merged spring zoom segments.

    Declared click-keyframe SEGMENTS are the unit,
    each carrying its own spring: ``segments`` is
    [{start_s, end_s, centre or x/y, scale, label,
    stiffness, damping_ratio}]. Overlapping/adjacent
    segments close in space, scale and stiffness
    merge (duration-weighted centre/scale/spring,
    every label kept); the camera centre and
    log-scale are integrated per frame by a
    second-order spring toward the active segment
    (wide 1.0 in gaps), crop clamped in frame;
    overshoot past the target scale, per-segment
    settle time and centre containment are measured.
    Structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("springseg title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    merge_gap_s = _num(merge_gap_s, "merge_gap_s")
    merge_dist = _num(merge_dist, "merge_dist")
    scale_tol = _num(scale_tol, "scale_tol")
    stiffness = _num(stiffness, "stiffness")
    damping_ratio = _num(damping_ratio, "damping_ratio")
    min_zoom = _num(min_zoom, "min_zoom")
    max_zoom = _num(max_zoom, "max_zoom")
    if duration <= 0 or fps <= 0 or width <= 0 \
            or height <= 0:
        raise ValueError("duration/fps/width/height > 0")
    if merge_gap_s < 0 or merge_dist < 0 or scale_tol < 0:
        raise ValueError("merge tolerances must be >= 0")
    if stiffness <= 0 or damping_ratio <= 0:
        raise ValueError("stiffness/damping_ratio > 0")
    if min_zoom < 1.0 or max_zoom < min_zoom:
        raise ValueError("zoom range invalid")
    parsed, out_of_order = _parse_segments(
        segments, duration, width, height,
        stiffness, damping_ratio, min_zoom, max_zoom)
    (merged_segs, merged, overlaps, adjacent,
     unmerged_overlaps) = _merge(
         parsed, merge_gap_s, merge_dist, scale_tol)
    frames = int(round(duration * fps))
    (samples, travel, peak_speed, contained,
     seg_frames, zoom_frames, overshoot) = _samples(
         merged_segs, frames, fps, width, height,
         stiffness, damping_ratio)
    caption_spans, covered, fast_captions = _captions(
        captions, duration)
    zoom_time = sum(s["duration_s"] for s in merged_segs)
    settles = [s["settle_s"] for s in merged_segs
               if s["settle_s"] is not None]
    out = {
        "title": title, "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "merge_gap_s": merge_gap_s,
        "merge_dist": merge_dist,
        "scale_tol": scale_tol, "stiffness": stiffness,
        "damping_ratio": damping_ratio,
        "min_zoom": min_zoom, "max_zoom": max_zoom,
        "frames": frames, "declared_segments": parsed,
        "raw_segments": len(parsed),
        "segments": merged_segs,
        "samples": samples, "captions": caption_spans,
        "stats": {
            "raw_segments": len(parsed),
            "segments": len(merged_segs),
            "merged": merged,
            "overlaps": overlaps, "adjacent": adjacent,
            "unmerged_overlaps": unmerged_overlaps,
            "duration_s": round(duration, 6),
            "frames": frames,
            "zoom_time_s": round(zoom_time, 6),
            "zoom_coverage": round(
                zoom_time / duration, 6),
            "max_scale": round(max(
                (s["scale"] for s in samples),
                default=1.0), 6),
            "overshoot_pct": round(
                100 * max(overshoot, 0.0), 6),
            "settle_max_s": round(max(settles), 6)
            if settles else None,
            "unsettled": [s["id"] for s in merged_segs
                          if s["settle_s"] is None],
            "containment": round(
                contained / seg_frames, 6)
            if seg_frames else 0.0,
            "contained_frames": contained,
            "segment_frames": seg_frames,
            "zoom_frames": zoom_frames,
            "camera_travel_px": round(travel, 3),
            "peak_speed_px_s": round(peak_speed, 3),
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "outside_segments": [s["id"]
                                 for s in merged_segs
                                 if not s["inside"]],
            "unlabelled_segments": [s["id"]
                                    for s in merged_segs
                                    if not s["label"]],
            "excessive_zoom": [s["id"] for s in merged_segs
                               if s["clamped"] == "max"],
            "underdamped": [s["id"] for s in merged_segs
                            if s["damping_ratio"] < 0.7],
            "out_of_order": out_of_order,
            "no_segments": not merged_segs}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def _compile_args(title, segments, duration_s, fps,
                  width, height, merge_gap_s,
                  merge_dist, scale_tol, stiffness,
                  damping_ratio, min_zoom, max_zoom,
                  captions):
    return springseg_compile(
        title, segments, duration_s, fps=fps,
        width=width, height=height,
        merge_gap_s=merge_gap_s, merge_dist=merge_dist,
        scale_tol=scale_tol, stiffness=stiffness,
        damping_ratio=damping_ratio, min_zoom=min_zoom,
        max_zoom=max_zoom, captions=captions)


def springseg_at(title, segments, duration_s, time_s,
                 **kwargs):
    """Spring camera state at ``time_s``: scale,
    centre, velocity, crop, active segment and its
    labels. Out-of-range raises."""
    req = springseg_compile(title, segments, duration_s,
                            **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    frame = int(round(t * req["fps"]))
    sample = req["samples"][min(frame, req["frames"])]
    return {"time_s": round(t, 6), "frame": frame,
            "scale": sample["scale"],
            "centre": sample["centre"],
            "velocity": sample["velocity"],
            "crop": sample["crop"],
            "segment": sample["segment"],
            "labels": sample["labels"]}


def springseg_chapters_text(title, segments, duration_s,
                            **kwargs):
    """One chapter line per merged spring segment."""
    req = springseg_compile(title, segments, duration_s,
                            **kwargs)
    lines = [
        "%s %.3f..%.3f %s (%.2fx, k=%.0f, zeta=%.2f, "
        "members %d, settle %s)"
        % (s["id"], s["start_s"], s["end_s"],
           s["label"] or "unlabelled", s["scale"],
           s["stiffness"], s["damping_ratio"],
           len(s["members"]),
           ("%.2fs" % s["settle_s"])
           if s["settle_s"] is not None else "never")
        for s in req["segments"]]
    return "\n".join(lines) + ("\n" if lines else "")


def springseg_manifest_text(title, segments, duration_s,
                            **kwargs):
    """Segment/spring/camera manifest."""
    req = springseg_compile(title, segments, duration_s,
                            **kwargs)
    st = req["stats"]
    lines = ["# springseg %s %.3fs %d frames %d segments "
             "(raw %d, merged %d, overlaps %d, "
             "adjacent %d) zoom %.0f%% max %.2fx "
             "overshoot %.1f%% contained %.0f%% "
             "captions %.0f%% sha %s"
             % (req["title"], st["duration_s"],
                st["frames"], st["segments"],
                st["raw_segments"], st["merged"],
                st["overlaps"], st["adjacent"],
                100 * st["zoom_coverage"], st["max_scale"],
                st["overshoot_pct"],
                100 * st["containment"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for seg in req["segments"]:
        lines.append(
            "segment %s %.3f..%.3f %s centre %.0f,%.0f "
            "scale %.2fx k=%.0f zeta=%.2f members %s "
            "settle %s"
            % (seg["id"], seg["start_s"], seg["end_s"],
               seg["label"], seg["centre"][0],
               seg["centre"][1], seg["scale"],
               seg["stiffness"], seg["damping_ratio"],
               seg["members"],
               ("%.2fs" % seg["settle_s"])
               if seg["settle_s"] is not None else "never"))
    lines.append("camera travel %.0fpx peak %.0fpx/s "
                 "segment frames %d zoom frames %d"
                 % (st["camera_travel_px"],
                    st["peak_speed_px_s"],
                    st["segment_frames"],
                    st["zoom_frames"]))
    return "\n".join(lines) + "\n"


def springseg_png_bytes(title, segments, duration_s,
                        **kwargs):
    """Contact sheet: segments, springs, camera."""
    from PIL import Image, ImageDraw
    req = springseg_compile(title, segments, duration_s,
                            **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "springseg %s: %.1fs %d segments (raw %d, "
              "merged %d) max %.2fx overshoot %.1f%% "
              "contained %.0f%%"
              % (req["title"], st["duration_s"],
                 st["segments"], st["raw_segments"],
                 st["merged"], st["max_scale"],
                 st["overshoot_pct"],
                 100 * st["containment"]),
              fill=(240, 240, 245))
    sx, sy = 920.0 / req["width"], 360.0 / req["height"]
    draw.rectangle([90, 60, 1010, 420], fill=(38, 44, 66),
                   outline=(90, 100, 130))
    colours = [(95, 209, 201), (232, 179, 75),
               (168, 110, 220), (120, 210, 130)]
    path = [(90 + s["centre"][0] * sx,
             60 + s["centre"][1] * sy)
            for s in req["samples"][::6]]
    if len(path) > 1:
        draw.line(path, fill=(240, 240, 245), width=2)
    for pos, seg in enumerate(req["segments"]):
        colour = colours[pos % len(colours)]
        cx = 90 + seg["centre"][0] * sx
        cy = 60 + seg["centre"][1] * sy
        r = max(90.0 / seg["scale"] * sx * 2, 24)
        draw.rectangle([cx - r, cy - r * 0.6, cx + r,
                        cy + r * 0.6], outline=colour,
                       width=3)
        draw.text((cx - r, cy - r * 0.6 - 18),
                  "%s %s k=%.0f z=%.2f"
                  % (seg["id"], seg["label"],
                     seg["stiffness"],
                     seg["damping_ratio"]),
                  fill=colour)
    total = max(st["duration_s"], 1e-9)
    for pos, seg in enumerate(req["segments"]):
        x0 = 90 + seg["start_s"] / total * 920
        x1 = 90 + seg["end_s"] / total * 920
        draw.rectangle([x0, 440, x1, 472],
                       fill=colours[pos % len(colours)])
        draw.text((x0 + 4, 448), seg["id"],
                  fill=(20, 20, 28))
    lines = [
        "zoom coverage %.0f%% captions %.0f%% "
        "overlaps %d adjacent %d unmerged %d"
        % (100 * st["zoom_coverage"],
           100 * st["caption_coverage"], st["overlaps"],
           st["adjacent"], len(st["unmerged_overlaps"])),
        "settle max %s unsettled %d"
        % (("%.2fs" % st["settle_max_s"])
           if st["settle_max_s"] is not None else "never",
           len(st["unsettled"])),
        "camera travel %.0fpx peak %.0fpx/s"
        % (st["camera_travel_px"], st["peak_speed_px_s"]),
        "springseg sha %s" % req["sha256"][:16]]
    y = 500
    for line in lines:
        draw.text((30, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def springseg_svg_text(title, segments, duration_s,
                       **kwargs):
    """Segments + spring camera path as SVG."""
    req = springseg_compile(title, segments, duration_s,
                            **kwargs)
    st = req["stats"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="560">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>',
             '<rect x="40" y="40" width="880" '
             'height="360" fill="#262c42"/>']
    sx, sy = 880.0 / req["width"], 360.0 / req["height"]
    colours = ["#5fd1c9", "#e8b34b", "#a86edc", "#78d282"]
    points = " ".join(
        "%.1f,%.1f" % (40 + s["centre"][0] * sx,
                       40 + s["centre"][1] * sy)
        for s in req["samples"][::6])
    parts.append('<polyline points="%s" fill="none" '
                 'stroke="#f0f0f5" stroke-width="2"/>'
                 % points)
    for pos, seg in enumerate(req["segments"]):
        colour = colours[pos % len(colours)]
        cx = 40 + seg["centre"][0] * sx
        cy = 40 + seg["centre"][1] * sy
        r = max(90.0 / seg["scale"] * sx * 2, 24)
        parts.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" '
            'height="%.1f" fill="none" stroke="%s" '
            'stroke-width="3"/>'
            % (cx - r, cy - r * 0.6, 2 * r, 1.2 * r,
               colour))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="%s" '
            'font-size="12">%s %s k=%.0f</text>'
            % (cx - r, cy - r * 0.6 - 6, colour, seg["id"],
               seg["label"], seg["stiffness"]))
    total = max(st["duration_s"], 1e-9)
    for pos, seg in enumerate(req["segments"]):
        x = 40 + seg["start_s"] / total * 880
        w = (seg["end_s"] - seg["start_s"]) / total * 880
        parts.append('<rect x="%.1f" y="430" '
                     'width="%.1f" height="26" '
                     'fill="%s"/>'
                     % (x, w, colours[pos % len(colours)]))
    parts.append(
        '<text x="40" y="520" fill="#b4b4c3" '
        'font-size="13">springseg %s: %.1fs, '
        '%d segments, max %.2fx, overshoot %.1f%%, '
        'contained %.0f%%, captions %.0f%%</text>'
        % (req["title"], st["duration_s"], st["segments"],
           st["max_scale"], st["overshoot_pct"],
           100 * st["containment"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "merge_gap_s": d.get("merge_gap_s", 0.3),
            "merge_dist": d.get("merge_dist", 260),
            "scale_tol": d.get("scale_tol", 0.25),
            "stiffness": d.get("stiffness", 90),
            "damping_ratio": d.get("damping_ratio", 1.0),
            "min_zoom": d.get("min_zoom", 1.15),
            "max_zoom": d.get("max_zoom", 2.6),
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
        add("springseg-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("springseg-licence", "error",
            "licence %r is not MIT" % (d.get("licence"),),
            "declare MIT; the velvet-cast recorder host "
            "stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = springseg_compile(
            d.get("title"), d.get("segments"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("springseg-invalid-input", "error", str(exc),
            "declare segments the compiler can hold",
            "segmented")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"segments": st["segments"],
                 "raw_segments": st["raw_segments"],
                 "duration_s": st["duration_s"],
                 "frames": st["frames"],
                 "sha256": proof["sha256"]}
        if st["no_segments"]:
            add("springseg-no-segments", "error",
                "no zoom segments declared",
                "declare click-keyframe segments",
                "segmented")
        if st["outside_segments"]:
            add("springseg-segment-outside", "error",
                "segment centre(s) outside the frame: %s"
                % (st["outside_segments"],),
                "keep segment centres in frame",
                "segmented")
        if st["segment_frames"] \
                and st["containment"] < 0.9:
            add("springseg-containment", "error",
                "segment centres inside crop only %.0f%% "
                "of segment frames"
                % (100 * st["containment"]),
                "lower max_zoom or spread segments",
                "sprung")
        if st["overshoot_pct"] > 10.0:
            add("springseg-overshoot", "error",
                "spring overshoots target scale by %.1f%%"
                % st["overshoot_pct"],
                "raise damping_ratio toward 1.0", "sprung")
        if st["caption_coverage"] < 0.5:
            add("springseg-caption-coverage", "error",
                "captions cover only %.0f%%"
                % (100 * st["caption_coverage"]),
                "caption at least half the clip",
                "captioned")
        if st["unlabelled_segments"]:
            add("springseg-unlabelled", "warning",
                "unlabelled segment(s): %s"
                % (st["unlabelled_segments"],),
                "label segments for chapters", "segmented")
        if st["unmerged_overlaps"]:
            add("springseg-overlap", "warning",
                "overlapping segments not merged: %s"
                % (st["unmerged_overlaps"],),
                "move segments apart in time/space/spring",
                "merged")
        if st["underdamped"]:
            add("springseg-underdamped", "warning",
                "underdamped segment(s) zeta<0.7: %s"
                % (st["underdamped"],),
                "critically damped zeta=1.0 is the velvet "
                "default", "sprung")
        if st["unsettled"]:
            add("springseg-unsettled", "warning",
                "segment(s) never settle: %s"
                % (st["unsettled"],),
                "lengthen segments or stiffen the spring",
                "sprung")
        if st["excessive_zoom"]:
            add("springseg-excessive-zoom", "warning",
                "scale clamped at max zoom for: %s"
                % (st["excessive_zoom"],),
                "raise max_zoom or accept softer zoom",
                "segmented")
        if st["peak_speed_px_s"] > 2400:
            add("springseg-fast-camera", "warning",
                "camera peak %.0fpx/s"
                % st["peak_speed_px_s"],
                "spread segments; camera whips", "sprung")
        if st["fast_captions"]:
            add("springseg-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["out_of_order"]:
            add("springseg-out-of-order", "warning",
                "%d segment(s) out of time order"
                % st["out_of_order"],
                "sort the segment list", "segmented")
        if complete:
            if rendered != proof:
                add("springseg-rendered-mismatch", "error",
                    "rendered segments differ from "
                    "springseg_compile output",
                    "ship springseg_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SPRINGSEG_STATUSES:
        add("springseg-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("springseg-output-failed", "error",
            "springseg marked failed",
            "recompile the segments; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "springseg", raw, accepted,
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
        raise ValueError("springseg bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "segments": d.get("segments"),
           "duration_s": d.get("duration_s")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def springseg_plan(d):
    """Plan the spring-segment merge gate. ``d`` is
    {"board": {"name"}, "licence": "MIT", "title",
    "segments", "duration_s", "fps", "width",
    "height", "merge_gap_s", "merge_dist",
    "scale_tol", "stiffness", "damping_ratio",
    "min_zoom", "max_zoom", "captions",
    "rendered": <springseg_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("springseg", _normalise,
                      _evaluate, d)


def springseg_check(plan):
    """Validate a :func:`springseg_plan` dict; findings
    are re-derived, never trusted from the plan."""
    return _gate_check("springseg", "a", _evaluate,
                       springseg_coverage, plan)


def springseg_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(springseg_check,
                        springseg_text, plan)


def springseg_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("springseg", springseg_check, plan)


def springseg_coverage():
    """The six spring-segment guarantees, all
    enforced, plus honest pipeline coverage: this
    module merges declared click-keyframe zoom
    segments, integrates the critically-damped
    spring camera, measures overshoot/settle/
    containment and compiles chapters/manifest
    itself; the velvet-cast recorder host that
    inspired the shape and any MP4 render stay
    outside."""
    return {"total": len(SPRINGSEG_GUARANTEES),
            "enforced": len(SPRINGSEG_GUARANTEES),
            "guarantees": [g[0]
                           for g in SPRINGSEG_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "board, MIT licence"},
                {"stage": "segmented", "status": "covered",
                 "note": "click-keyframe segments"},
                {"stage": "merged", "status": "covered",
                 "note": "space/scale/spring merge"},
                {"stage": "sprung", "status": "covered",
                 "note": "spring, overshoot, settle"},
                {"stage": "captioned", "status": "covered",
                 "note": "coverage, reading speed"},
                {"stage": "rendered", "status": "covered",
                 "note": "sheet, SVG, chapters, manifest"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, segments,
    duration_s} فيُجمَّع البناء هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "springseg needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("segments") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "springseg needs rendered, or "
                "title+segments+duration_s")
        bundle["rendered"] = springseg_compile(
            bundle["title"], bundle["segments"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = springseg_report(springseg_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة مقاطع التكبير النابضة المندمجة: "
        "مقاطع إطارات نقر مفتاحية معلنة لكلٍّ منها "
        "نابضه الخاص (صلابة وتخميد) والمتداخلة أو "
        "المتجاورة القريبة مكانًا ومقياسًا ونابضًا "
        "تندمج محتفظة بكل عنوان وعضو، ومركز "
        "الكاميرا ولوغاريتم مقياسها يُكاملان بنابض "
        "درجة ثانية مخمد حرجيًا وتخرج إلى 1.0 في "
        "الفجوات والقصّ محصور في الإطار، والتجاوز "
        "عن الهدف وزمن الاستقرار واحتواء المركز "
        "تُقاس لكل مقطع، وورقة PNG وخريطة SVG "
        "وفصول وبيان قبل الشحن",
        "board{name}, licence, title, segments, "
        "duration_s, fps?, width?, height?, "
        "merge_gap_s?, merge_dist?, scale_tol?, "
        "stiffness?, damping_ratio?, min_zoom?, "
        "max_zoom?, captions?, rendered? | "
        "title+segments+duration_s, accepted?"),
}
