"""بوابة التكبير الواعي بالعنصر (film.elemzoom).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``elemzoom`` في القلم الحي: كل نقرة تُحلّ إلى
أصغر عنصر مكتشف حاوٍ لها (والغامضة وغير المطابقة
تُسمّى)، ومقياس التكبير يُفتّ بحيث يملأ العنصر زائد
حشوة ``pad_frac`` القصّ محصورًا بين حدين أدنى
وأقصى، والمناطق تُخفَّف دخولًا قبل النقرة وتُبقي
بعدها والمتداخلة تندمج، ومركز الكاميرا والمقياس
يُخفَّفان أسيًا نحو مركز العنصر ومقياسه المفتوت
والقصّ محصور داخل إطار المصدر، واحتواء العنصر
داخل القصّ يُقاس لكل إطار إبقاء، وتغطية التعليقات
وسرعة قراءتها تُقاسان والعناصر منخفضة الثقة
والضئيلة وبلا عنوان تُسمّى، وورقة PNG وخريطة SVG
وفصول وبيان تُجمَّع حتميًا وتُهشَّم.
فكرة مضيف Screenize مدروسة منها (عقد فقط كما
دوّنها القلم؛ المضيف نفسه غير مضمّن ورخصته غير
موثقة، ولا أي كشف عناصر أو رندر MP4) — عقد فقط،
لا مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.springcam`` سجل أحداث يُعاد توقيته بتسريع
الخمول ونقرات تُجمَّع أهدافًا تطاردها كاميرا
نابض، و``film.focuszone`` نص ضربات بمناطق
تركيز/واسعة معلنة، و``film.autokast`` أحداث مؤشر
خام إلى كاميرا ملساء وبقعة ضوء، و``film.openscreen``
تحرير مقاطع بقصّ وحشوة/زوايا ومناطق تكبير مخففة
وعيّنات مؤشر، و``film.caretzoom`` مناطق تكبير
تُشتق من دفعات الكتابة ومركز يتبع مؤشر النص؛
لا شيء قبلها حلّ النقرات إلى أصغر عنصر مكتشف
حاوٍ وفتّ المقياس على العنصر زائد حشوة وقاس
احتواء العنصر داخل القصّ لكل إطار إبقاء.

- :func:`elemzoom_compile` حلّ النقرات وفتّ
  المقياس وقياسهما.
- :func:`elemzoom_at` الكاميرا عند زمن.
- :func:`elemzoom_png_bytes` ورقة اتصال PNG.
- :func:`elemzoom_svg_text` خريطة العناصر SVG.
- :func:`elemzoom_chapters_text` فصول المناطق.
- :func:`elemzoom_manifest_text` بيان العناصر
  والمناطق.
- البوابة ``elemzoom_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, elements, clicks, duration_s, fps, width,
  height, pad_frac, min_zoom, max_zoom, hold_s,
  ease_s, min_confidence, captions, rendered,
  status, accepted} بست ضمانات. الإعفاءات بكود
  دقيق + سبب.

حد صريح: مضيف Screenize وأي كشف عناصر أو رندر
MP4 يبقون خارجًا؛ البوابة تحلّ النقرات على
العناصر المعلنة هنا محليًا وتحكم عليها.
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

CAPABILITY = "film.elemzoom"

ELEMZOOM_GUARANTEES = (
    ("declared", "board declared; licence "
     "contract-only (Screenize host stays outside, "
     "no code copied, licence to verify)"),
    ("resolved", "each click resolves to the "
     "smallest detected element containing it; "
     "ambiguous and unmatched clicks named"),
    ("fitted", "zoom scale fitted so the element "
     "plus padding fills the crop, clamped to "
     "min/max; element containment inside the "
     "crop measured per hold frame"),
    ("eased", "regions ease in and out over the "
     "ease span and hold; overlapping regions "
     "merge, camera centre eases toward the "
     "element centre, crop clamped in frame"),
    ("captioned", "caption coverage and reading "
     "speed measured; low-confidence, tiny and "
     "unlabelled elements named"),
    ("rendered", "contact sheet, SVG map, "
     "chapters and manifest compiled "
     "deterministically and hashed; tampered "
     "blocks"),
)
ELEMZOOM_STATUSES = ("completed", "failed")
ELEMZOOM_MAX_ELEMENTS = 2048
ELEMZOOM_MAX_CLICKS = 2048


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


def _parse_elements(elements, width, height,
                    pad_frac, min_zoom, max_zoom):
    """Validate rects and fit each zoom scale;
    returns (parsed, duplicate_ids)."""
    if not isinstance(elements, (list, tuple)) or len(
            elements) > ELEMZOOM_MAX_ELEMENTS:
        raise ValueError(
            "elements 0..%d" % ELEMZOOM_MAX_ELEMENTS)
    parsed, seen_ids, duplicate_ids = [], {}, []
    for pos, raw in enumerate(elements):
        if not isinstance(raw, dict):
            raise ValueError(
                "element %d must be a dict" % pos)
        eid = str(raw.get("id") or "").strip() \
            or "el-%d" % (pos + 1)
        if eid in seen_ids and eid not in duplicate_ids:
            duplicate_ids.append(eid)
        seen_ids[eid] = pos
        x = _num(raw.get("x"), "element x")
        y = _num(raw.get("y"), "element y")
        w = _num(raw.get("w"), "element w")
        h = _num(raw.get("h"), "element h")
        if w <= 0 or h <= 0:
            raise ValueError(
                "element %d w/h must be positive" % pos)
        confidence = _num(
            raw.get("confidence", 1.0), "confidence")
        if not 0.0 <= confidence <= 1.0:
            raise ValueError(
                "element %d confidence outside 0..1" % pos)
        fit = min(
            width / (w * (1.0 + 2.0 * pad_frac)),
            height / (h * (1.0 + 2.0 * pad_frac)))
        scale = min(max(fit, min_zoom), max_zoom)
        parsed.append({
            "index": pos, "id": eid,
            "label": str(raw.get("label") or "").strip(),
            "kind": str(raw.get("kind") or "").strip(),
            "x": round(x, 3), "y": round(y, 3),
            "w": round(w, 3), "h": round(h, 3),
            "confidence": round(confidence, 6),
            "centre": [round(x + w / 2.0, 3),
                       round(y + h / 2.0, 3)],
            "fit_scale": round(fit, 6),
            "scale": round(scale, 6),
            "clamped": ("max" if fit > max_zoom else
                        "min" if fit < min_zoom else None),
            "inside": bool(
                0 <= x and 0 <= y
                and x + w <= width and y + h <= height)})
    return parsed, duplicate_ids


def _parse_clicks(clicks, elements, duration,
                  width, height):
    """Resolve each click to the smallest element
    containing it; returns (parsed, out_of_order)."""
    if not isinstance(clicks, (list, tuple)) or len(
            clicks) > ELEMZOOM_MAX_CLICKS:
        raise ValueError(
            "clicks 0..%d" % ELEMZOOM_MAX_CLICKS)
    parsed, out_of_order, prev_t = [], 0, None
    for pos, raw in enumerate(clicks):
        if not isinstance(raw, dict):
            raise ValueError("click %d must be a dict" % pos)
        t = _num(raw.get("t", raw.get("time_s")),
                 "click t")
        if t < 0 or t > duration:
            raise ValueError(
                "click %d t outside 0..duration" % pos)
        if prev_t is not None and t < prev_t - 1e-9:
            out_of_order += 1
        prev_t = t
        x = _num(raw.get("x"), "click x")
        y = _num(raw.get("y"), "click y")
        containing = sorted(
            (e for e in elements
             if e["x"] <= x <= e["x"] + e["w"]
             and e["y"] <= y <= e["y"] + e["h"]),
            key=lambda e: (e["w"] * e["h"], e["index"]))
        chosen = containing[0] if containing else None
        parsed.append({
            "index": pos, "t": round(t, 6),
            "x": round(x, 3), "y": round(y, 3),
            "label": str(raw.get("label") or "").strip(),
            "element": chosen["id"] if chosen else None,
            "candidates": [e["id"] for e in containing],
            "ambiguous": len(containing) > 1,
            "inside": bool(0 <= x <= width
                           and 0 <= y <= height)})
    return parsed, out_of_order


def _regions(matched, by_id, duration, hold_s, ease_s):
    """Matched clicks -> merged zoom regions spanning
    ease-in before to hold after each click."""
    regions = []
    for click in matched:
        start = max(0.0, click["t"] - ease_s)
        end = min(duration, click["t"] + hold_s)
        if regions and start <= regions[-1]["end_s"] \
                + 1e-9:
            region = regions[-1]
            region["end_s"] = round(
                max(region["end_s"], end), 6)
            region["clicks"].append(click)
        else:
            regions.append({"start_s": round(start, 6),
                            "end_s": round(end, 6),
                            "clicks": [click]})
    for pos, region in enumerate(regions):
        element_ids = []
        for click in region["clicks"]:
            if click["element"] not in element_ids:
                element_ids.append(click["element"])
        region["id"] = "zoom-%d" % (pos + 1)
        region["elements"] = element_ids
        region["label"] = next(
            (by_id[eid]["label"] for eid in element_ids
             if by_id[eid]["label"]),
            next((c["label"] for c in region["clicks"]
                  if c["label"]), ""))
        region["scale"] = round(max(
            by_id[eid]["scale"] for eid in element_ids), 6)
        region["duration_s"] = round(
            region["end_s"] - region["start_s"], 6)
        region["clicks"] = [
            {"t": c["t"], "x": c["x"], "y": c["y"],
             "element": c["element"],
             "label": c["label"]}
            for c in region["clicks"]]
    return regions


def _active_at(regions, by_id, t, ease_s):
    """Region, click, element, desired scale and
    ease fraction wanted at t."""
    for region in regions:
        if region["start_s"] <= t < region["end_s"]:
            click = region["clicks"][0]
            for cand in region["clicks"]:
                if cand["t"] <= t:
                    click = cand
            into = (t - region["start_s"]) / ease_s
            outof = (region["end_s"] - t) / ease_s
            frac = max(min(into, outof, 1.0), 0.0)
            smooth = frac * frac * (3.0 - 2.0 * frac)
            element = by_id[click["element"]]
            desired = 1.0 + (
                element["scale"] - 1.0) * smooth
            return region, click, element, desired, frac
    return None, None, None, 1.0, 0.0


def _samples(regions, by_id, frames, fps, width,
             height, ease_s):
    """Per-frame camera; returns (samples, travel,
    peak, contained, hold_frames, zoom_frames)."""
    samples = []
    cx, cy = width / 2.0, height / 2.0
    scale = 1.0
    travel = peak_speed = 0.0
    prev = None
    contained = hold_frames = zoom_frames = 0
    alpha = 1.0 - 2.718281828 ** (-3.0 / fps)
    for frame in range(frames + 1):
        t = frame / fps
        region, click, element, desired, frac = \
            _active_at(regions, by_id, t, ease_s)
        if element is not None:
            tx, ty = element["centre"]
        else:
            tx, ty = width / 2.0, height / 2.0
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
        if element is not None and frac >= 0.999 \
                and t >= click["t"] - 1e-9:
            hold_frames += 1
            if left <= element["x"] \
                    and top <= element["y"] \
                    and element["x"] + element["w"] \
                    <= left + crop_w \
                    and element["y"] + element["h"] \
                    <= top + crop_h:
                contained += 1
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
            "region": region["id"] if region else None,
            "element": element["id"] if element else None})
    return (samples, travel, peak_speed, contained,
            hold_frames, zoom_frames)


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


def elemzoom_compile(title, elements, clicks, duration_s,
                     fps=30, width=1920, height=1080,
                     pad_frac=0.35, min_zoom=1.2,
                     max_zoom=2.5, hold_s=1.2,
                     ease_s=0.6, min_confidence=0.6,
                     captions=None):
    """Compile element-aware auto-zoom regions.

    ``elements`` is [{id, label, kind, x, y, w, h,
    confidence}] and ``clicks`` is [{t, x, y,
    label}]. Each click resolves to the smallest
    element containing it; the zoom scale is fitted
    so element plus ``pad_frac`` padding fills the
    crop, clamped to [min_zoom, max_zoom]. Regions
    ease in before the click and hold after it,
    overlapping regions merge, the camera centre
    and scale ease toward the element centre and
    its fitted scale, the crop stays clamped in
    the ``width`` x ``height`` frame, and element
    containment during the hold plus caption
    coverage are measured per frame. Structural
    problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("elemzoom title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    pad_frac = _num(pad_frac, "pad_frac")
    min_zoom = _num(min_zoom, "min_zoom")
    max_zoom = _num(max_zoom, "max_zoom")
    hold_s = _num(hold_s, "hold_s")
    ease_s = _num(ease_s, "ease_s")
    min_confidence = _num(min_confidence,
                          "min_confidence")
    if min(duration, fps, width, height) <= 0 \
            or pad_frac < 0 or min_zoom < 1.0 \
            or max_zoom < min_zoom or hold_s < 0 \
            or ease_s <= 0 \
            or not 0.0 <= min_confidence <= 1.0:
        raise ValueError(
            "duration/fps/frame/pad/zoom/hold/ease/"
            "confidence invalid")
    parsed_elements, duplicate_ids = _parse_elements(
        elements, width, height, pad_frac,
        min_zoom, max_zoom)
    parsed_clicks, out_of_order = _parse_clicks(
        clicks, parsed_elements, duration, width, height)
    by_id = {}
    for element in parsed_elements:
        by_id.setdefault(element["id"], element)
    matched = sorted(
        (c for c in parsed_clicks if c["element"]),
        key=lambda c: (c["t"], c["index"]))
    regions = _regions(matched, by_id, duration,
                       hold_s, ease_s)
    frames = int(round(duration * fps))
    samples, travel, peak_speed, contained, \
        hold_frames, zoom_frames = _samples(
            regions, by_id, frames, fps, width, height,
            ease_s)
    caption_spans, covered, fast_captions = _captions(
        captions, duration)
    zoom_time = sum(r["duration_s"] for r in regions)
    out = {
        "title": title, "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "pad_frac": pad_frac, "min_zoom": min_zoom,
        "max_zoom": max_zoom, "hold_s": hold_s,
        "ease_s": ease_s,
        "min_confidence": min_confidence,
        "frames": frames, "elements": parsed_elements,
        "clicks": parsed_clicks, "regions": regions,
        "samples": samples, "captions": caption_spans,
        "stats": {
            "elements": len(parsed_elements),
            "clicks": len(parsed_clicks),
            "matched_clicks": len(matched),
            "regions": len(regions),
            "duration_s": round(duration, 6),
            "frames": frames,
            "zoom_time_s": round(zoom_time, 6),
            "zoom_coverage": round(
                zoom_time / duration, 6),
            "max_scale": round(max(
                (s["scale"] for s in samples),
                default=1.0), 6),
            "containment": round(
                contained / hold_frames, 6)
            if hold_frames else 0.0,
            "contained_frames": contained,
            "hold_frames": hold_frames,
            "zoom_frames": zoom_frames,
            "camera_travel_px": round(travel, 3),
            "peak_speed_px_s": round(peak_speed, 3),
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "outside_elements": [
                e["id"] for e in parsed_elements
                if not e["inside"]],
            "unmatched_clicks": [
                c["index"] for c in parsed_clicks
                if not c["element"]],
            "outside_clicks": [
                c["index"] for c in parsed_clicks
                if not c["inside"]],
            "ambiguous_clicks": [
                c["index"] for c in parsed_clicks
                if c["ambiguous"]],
            "duplicate_ids": duplicate_ids,
            "low_confidence": [
                e["id"] for e in parsed_elements
                if e["confidence"] < min_confidence],
            "tiny_elements": [
                e["id"] for e in parsed_elements
                if e["w"] < 32 or e["h"] < 20],
            "unlabelled_elements": [
                e["id"] for e in parsed_elements
                if not e["label"]],
            "unlabelled_regions": [
                r["id"] for r in regions
                if not r["label"]],
            "excessive_zoom": [
                e["id"] for e in parsed_elements
                if e["clamped"] == "max"],
            "clamped_min_zoom": [
                e["id"] for e in parsed_elements
                if e["clamped"] == "min"],
            "out_of_order": out_of_order,
            "no_elements": not parsed_elements,
            "no_clicks": not parsed_clicks}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def elemzoom_at(title, elements, clicks, duration_s,
                time_s, fps=30, width=1920, height=1080,
                pad_frac=0.35, min_zoom=1.2,
                max_zoom=2.5, hold_s=1.2, ease_s=0.6,
                min_confidence=0.6, captions=None):
    """Camera state at ``time_s``: scale, centre,
    crop, active region and element. Out-of-range
    raises."""
    req = elemzoom_compile(
        title, elements, clicks, duration_s, fps, width,
        height, pad_frac, min_zoom, max_zoom, hold_s,
        ease_s, min_confidence, captions)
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
            "region": sample["region"],
            "element": sample["element"]}


def elemzoom_chapters_text(title, elements, clicks,
                           duration_s, fps=30,
                           width=1920, height=1080,
                           pad_frac=0.35, min_zoom=1.2,
                           max_zoom=2.5, hold_s=1.2,
                           ease_s=0.6,
                           min_confidence=0.6,
                           captions=None):
    """One chapter line per zoom region."""
    req = elemzoom_compile(
        title, elements, clicks, duration_s, fps, width,
        height, pad_frac, min_zoom, max_zoom, hold_s,
        ease_s, min_confidence, captions)
    lines = [
        "%s %.3f..%.3f %s %s (%.2fx, %d clicks)"
        % (region["id"], region["start_s"],
           region["end_s"],
           "+".join(region["elements"]),
           region["label"] or "unlabelled",
           region["scale"], len(region["clicks"]))
        for region in req["regions"]]
    return "\n".join(lines) + ("\n" if lines else "")


def elemzoom_manifest_text(title, elements, clicks,
                           duration_s, fps=30,
                           width=1920, height=1080,
                           pad_frac=0.35, min_zoom=1.2,
                           max_zoom=2.5, hold_s=1.2,
                           ease_s=0.6,
                           min_confidence=0.6,
                           captions=None):
    """Element/region/camera manifest."""
    req = elemzoom_compile(
        title, elements, clicks, duration_s, fps, width,
        height, pad_frac, min_zoom, max_zoom, hold_s,
        ease_s, min_confidence, captions)
    st = req["stats"]
    lines = ["# elemzoom %s %.3fs %d frames %d regions "
             "%d elements %d clicks zoom %.0f%% max "
             "%.2fx contained %.0f%% captions %.0f%% "
             "sha %s"
             % (req["title"], st["duration_s"],
                st["frames"], st["regions"],
                st["elements"], st["clicks"],
                100 * st["zoom_coverage"],
                st["max_scale"],
                100 * st["containment"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for element in req["elements"]:
        lines.append(
            "element %s %s %gx%g+%g+%g conf %.2f "
            "fit %.2fx scale %.2fx"
            % (element["id"], element["label"],
               element["w"], element["h"],
               element["x"], element["y"],
               element["confidence"],
               element["fit_scale"], element["scale"]))
    for region in req["regions"]:
        lines.append(
            "region %s %.3f..%.3f %s %s clicks %d"
            % (region["id"], region["start_s"],
               region["end_s"],
               "+".join(region["elements"]),
               region["label"], len(region["clicks"])))
    lines.append(
        "camera travel %.0fpx peak %.0fpx/s "
        "hold frames %d zoom frames %d"
        % (st["camera_travel_px"],
           st["peak_speed_px_s"], st["hold_frames"],
           st["zoom_frames"]))
    return "\n".join(lines) + "\n"


def elemzoom_png_bytes(title, elements, clicks,
                       duration_s, fps=30, width=1920,
                       height=1080, pad_frac=0.35,
                       min_zoom=1.2, max_zoom=2.5,
                       hold_s=1.2, ease_s=0.6,
                       min_confidence=0.6,
                       captions=None):
    """Contact sheet: element rects, clicks, regions."""
    from PIL import Image, ImageDraw
    req = elemzoom_compile(
        title, elements, clicks, duration_s, fps, width,
        height, pad_frac, min_zoom, max_zoom, hold_s,
        ease_s, min_confidence, captions)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20), "elemzoom %s: %.1fs %d regions "
              "%d elements max %.2fx contained %.0f%%"
              % (req["title"], st["duration_s"],
                 st["regions"], st["elements"],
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
    for pos, element in enumerate(req["elements"]):
        colour = colours[pos % len(colours)]
        x0 = 90 + element["x"] * sx
        y0 = 60 + element["y"] * sy
        x1 = 90 + (element["x"] + element["w"]) * sx
        y1 = 60 + (element["y"] + element["h"]) * sy
        draw.rectangle([x0, y0, x1, y1], outline=colour,
                       width=3)
        draw.text((x0 + 6, y0 + 5),
                  "%s %.2fx" % (element["id"],
                                element["scale"]),
                  fill=colour)
    for click in req["clicks"]:
        x = 90 + click["x"] * sx
        y = 60 + click["y"] * sy
        draw.ellipse([x - 5, y - 5, x + 5, y + 5],
                     fill=(240, 240, 245))
    total = max(st["duration_s"], 1e-9)
    for region in req["regions"]:
        x0 = 90 + region["start_s"] / total * 920
        x1 = 90 + region["end_s"] / total * 920
        draw.rectangle([x0, 440, x1, 472],
                       fill=(95, 143, 209))
        draw.text((x0 + 4, 448), region["id"],
                  fill=(20, 20, 28))
    lines = [
        "zoom coverage %.0f%% captions %.0f%% "
        "clicks %d matched %d"
        % (100 * st["zoom_coverage"],
           100 * st["caption_coverage"], st["clicks"],
           st["matched_clicks"]),
        "camera travel %.0fpx peak %.0fpx/s"
        % (st["camera_travel_px"],
           st["peak_speed_px_s"]),
        "elemzoom sha %s" % req["sha256"][:16]]
    y = 500
    for line in lines:
        draw.text((30, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def elemzoom_svg_text(title, elements, clicks,
                      duration_s, fps=30, width=1920,
                      height=1080, pad_frac=0.35,
                      min_zoom=1.2, max_zoom=2.5,
                      hold_s=1.2, ease_s=0.6,
                      min_confidence=0.6,
                      captions=None):
    """Element rects + zoom regions as SVG."""
    req = elemzoom_compile(
        title, elements, clicks, duration_s, fps, width,
        height, pad_frac, min_zoom, max_zoom, hold_s,
        ease_s, min_confidence, captions)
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
    for pos, element in enumerate(req["elements"]):
        colour = colours[pos % len(colours)]
        parts.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" '
            'height="%.1f" fill="none" stroke="%s" '
            'stroke-width="3"/>'
            % (40 + element["x"] * sx,
               40 + element["y"] * sy,
               element["w"] * sx, element["h"] * sy,
               colour))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="%s" '
            'font-size="12">%s %.2fx</text>'
            % (46 + element["x"] * sx,
               56 + element["y"] * sy, colour,
               element["id"], element["scale"]))
    for click in req["clicks"]:
        parts.append(
            '<circle cx="%.1f" cy="%.1f" r="5" '
            'fill="#f0f0f5"/>'
            % (40 + click["x"] * sx,
               40 + click["y"] * sy))
    total = max(st["duration_s"], 1e-9)
    for region in req["regions"]:
        x = 40 + region["start_s"] / total * 880
        w = region["duration_s"] / total * 880
        parts.append(
            '<rect x="%.1f" y="430" width="%.1f" '
            'height="26" fill="#5f8fd1"/>' % (x, w))
    parts.append(
        '<text x="40" y="520" fill="#b4b4c3" '
        'font-size="13">elemzoom %s: %.1fs, %d '
        'regions, %d elements, max %.2fx, contained '
        '%.0f%%, captions %.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["regions"], st["elements"],
           st["max_scale"],
           100 * st["containment"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "pad_frac": d.get("pad_frac", 0.35),
            "min_zoom": d.get("min_zoom", 1.2),
            "max_zoom": d.get("max_zoom", 2.5),
            "hold_s": d.get("hold_s", 1.2),
            "ease_s": d.get("ease_s", 0.6),
            "min_confidence": d.get(
                "min_confidence", 0.6),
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
        add("elemzoom-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("elemzoom-licence", "error",
            "licence %r is not contract-only"
            % (d.get("licence"),),
            "declare contract-only; the Screenize "
            "host stays outside until its licence is "
            "verified")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = elemzoom_compile(
            d.get("title"), d.get("elements"),
            d.get("clicks"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("elemzoom-invalid-input", "error", str(exc),
            "declare elements/clicks the fitter can hold",
            "resolved")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"regions": st["regions"],
                 "elements": st["elements"],
                 "duration_s": st["duration_s"],
                 "frames": st["frames"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_elements"],
             "elemzoom-no-elements", "error",
             "no detected elements to fit zoom to",
             "declare detected element rects",
             "resolved"),
            (st["no_clicks"],
             "elemzoom-no-clicks", "error",
             "no clicks to anchor zoom regions",
             "declare clicks on elements", "resolved"),
            (st["outside_elements"],
             "elemzoom-element-outside", "error",
             "element(s) outside the frame: %s"
             % (st["outside_elements"],),
             "keep element rects in frame", "fitted"),
            (st["unmatched_clicks"],
             "elemzoom-unmatched-click", "error",
             "click(s) inside no element: %s"
             % (st["unmatched_clicks"],),
             "click detected elements or detect "
             "more of the screen", "resolved"),
            (st["duplicate_ids"],
             "elemzoom-duplicate-id", "error",
             "duplicate element id(s): %s"
             % (st["duplicate_ids"],),
             "give every element a unique id",
             "resolved"),
            (st["hold_frames"]
             and st["containment"] < 0.9,
             "elemzoom-containment", "error",
             "element inside crop only %.0f%% of "
             "hold frames"
             % (100 * st["containment"]),
             "lower min_zoom or widen pad_frac",
             "fitted"),
            (st["caption_coverage"] < 0.5,
             "elemzoom-caption-coverage", "error",
             "captions cover only %.0f%%"
             % (100 * st["caption_coverage"]),
             "caption at least half the clip",
             "captioned"),
            (st["unlabelled_elements"]
             or st["unlabelled_regions"],
             "elemzoom-unlabelled", "warning",
             "unlabelled element(s)/region(s): %s %s"
             % (st["unlabelled_elements"],
                st["unlabelled_regions"]),
             "label elements for chapters", "resolved"),
            (st["low_confidence"],
             "elemzoom-low-confidence", "warning",
             "element(s) below confidence floor: %s"
             % (st["low_confidence"],),
             "re-detect or drop weak elements",
             "captioned"),
            (st["ambiguous_clicks"],
             "elemzoom-ambiguous-click", "warning",
             "click(s) inside several elements: %s"
             % (st["ambiguous_clicks"],),
             "smallest element wins; check nesting",
             "resolved"),
            (st["excessive_zoom"],
             "elemzoom-excessive-zoom", "warning",
             "fit clamped at max zoom for: %s"
             % (st["excessive_zoom"],),
             "raise max_zoom or accept softer zoom",
             "fitted"),
            (st["peak_speed_px_s"] > 2400,
             "elemzoom-fast-camera", "warning",
             "camera peak %.0fpx/s"
             % st["peak_speed_px_s"],
             "spread clicks; camera whips", "eased"),
            (st["fast_captions"],
             "elemzoom-fast-caption", "warning",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "captioned"),
            (st["tiny_elements"],
             "elemzoom-tiny-element", "warning",
             "tiny element(s): %s"
             % (st["tiny_elements"],),
             "merge tiny targets before zooming",
             "fitted"),
            (st["out_of_order"],
             "elemzoom-out-of-order", "warning",
             "%d click(s) out of time order"
             % st["out_of_order"],
             "sort the click log", "resolved"),
        ]
        for hit, code, severity, message, hint, guar \
                in checks:
            if hit:
                add(code, severity, message, hint, guar)
        if complete:
            if rendered != proof:
                add("elemzoom-rendered-mismatch", "error",
                    "rendered regions differ from "
                    "elemzoom_compile output",
                    "ship elemzoom_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in ELEMZOOM_STATUSES:
        add("elemzoom-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("elemzoom-output-failed", "error",
            "elemzoom marked failed",
            "recompile the regions; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "elemzoom", raw, accepted,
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
        raise ValueError("elemzoom bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "elements": d.get("elements"),
           "clicks": d.get("clicks"),
           "duration_s": d.get("duration_s")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def elemzoom_plan(d):
    """Plan the element-aware zoom gate. ``d`` is
    {"board": {"name"}, "licence": "contract-only",
    "title", "elements", "clicks", "duration_s",
    "fps", "width", "height", "pad_frac",
    "min_zoom", "max_zoom", "hold_s", "ease_s",
    "min_confidence", "captions",
    "rendered": <elemzoom_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("elemzoom", _normalise,
                      _evaluate, d)


def elemzoom_check(plan):
    """Validate an :func:`elemzoom_plan` dict; findings
    are re-derived, never trusted from the plan."""
    return _gate_check("elemzoom", "an", _evaluate,
                       elemzoom_coverage, plan)


def elemzoom_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(elemzoom_check,
                        elemzoom_text, plan)


def elemzoom_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("elemzoom", elemzoom_check,
                      plan)


def elemzoom_coverage():
    """The six element-aware zoom guarantees, all
    enforced, plus honest pipeline coverage: this
    module resolves clicks to detected elements,
    fits zoom to element plus padding, eases
    regions and compiles chapters/manifest itself;
    the Screenize host that inspired the shape, any
    element detection and any MP4 render stay
    outside."""
    return {"total": len(ELEMZOOM_GUARANTEES),
            "enforced": len(ELEMZOOM_GUARANTEES),
            "guarantees": [g[0]
                           for g in ELEMZOOM_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "board, contract-only licence"},
                {"stage": "resolved", "status": "covered",
                 "note": "click to smallest element"},
                {"stage": "fitted", "status": "covered",
                 "note": "pad fit, containment/frame"},
                {"stage": "eased", "status": "covered",
                 "note": "ease/hold, crop clamped"},
                {"stage": "captioned", "status": "covered",
                 "note": "coverage, reading speed"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, elements,
    clicks, duration_s} فيُجمَّع الفتّ هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "elemzoom needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("elements") is None \
                or bundle.get("clicks") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "elemzoom needs rendered, or "
                "title+elements+clicks+duration_s")
        bundle["rendered"] = elemzoom_compile(
            bundle["title"], bundle["elements"],
            bundle["clicks"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = elemzoom_report(elemzoom_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة التكبير الواعي بالعنصر: كل نقرة تُحلّ "
        "إلى أصغر عنصر مكتشف حاوٍ ومقياس التكبير "
        "يُفتّ على العنصر زائد حشوة محصورًا بين "
        "حدين، والمناطق تُخفَّف وتُبقي والمتداخلة "
        "تندمج ومركز الكاميرا يخفّ نحو مركز العنصر "
        "والقصّ محصور داخل المصدر، واحتواء العنصر "
        "يُقاس لكل إطار إبقاء، وورقة PNG وخريطة "
        "SVG وفصول وبيان قبل الشحن",
        "board{name}, licence, title, elements, "
        "clicks, duration_s, fps?, width?, height?, "
        "pad_frac?, min_zoom?, max_zoom?, hold_s?, "
        "ease_s?, min_confidence?, captions?, "
        "rendered? | title+elements+clicks+"
        "duration_s, accepted?"),
}
