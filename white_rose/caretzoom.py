"""بوابة التكبير التلقائي بتتبع مؤشر النص (film.caretzoom).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``caretzoom`` في القلم الحي: النقرات ودفعات
الكتابة (أحداث type/caret بفجوة لا تتجاوز ثانية)
تتحول تلقائيًا إلى مناطق تكبير تبدأ قبل مرساتها
بزمن التخفيف وتنتهي بعدها بزمن الإبقاء والمتداخلة
منها تندمج والفجوات تبقى واسعة، ومركز الكاميرا
يتبع مؤشر النص أثناء الكتابة بتنعيم أسي مستوفًى
بين النقاط فيُقاس احتواء المؤشر داخل القصّ لكل
إطار، والمقياس يُخفَّف دخولًا وخروجًا smoothstep
والقصّ محصور داخل إطار المصدر، والمؤشر يُخفى
أثناء الكتابة ويُقاس سفر الكاميرا وذروة سرعتها،
وتغطية التعليقات وسرعة قراءتها تُقاسان، وورقة
PNG ومسار SVG وفصول وبيان مناطق تُجمَّع حتميًا
وتُهشَّم.
فكرة مضيف ScreenCraft مدروسة منها (عقد فقط كما
دوّنها القلم؛ المضيف نفسه غير مضمّن ورخصته MIT
كما أُعلنت، ولا أي تسجيل أو رندر MP4) — عقد
فقط، لا مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.springcam`` سجل أحداث يُعاد توقيته بتسريع
الخمول ونقرات تُجمَّع أهدافًا تطاردها كاميرا
نابض، و``film.focuszone`` نص ضربات بمناطق
تركيز/واسعة معلنة، و``film.autokast`` أحداث مؤشر
خام إلى كاميرا ملساء وبقعة ضوء، و``film.openscreen``
تحرير مقاطع بقصّ وحشوة/زوايا ومناطق تكبير مخففة
وعيّنات مؤشر؛ لا شيء قبلها اشتقّ مناطق التكبير
من النشاط نفسه وتبع مؤشر النص داخل دفعات
الكتابة وقاس احتواءه في القصّ لكل إطار.

- :func:`caretzoom_compile` اشتقاق المناطق والتتبع
  وقياسهما.
- :func:`caretzoom_at` الكاميرا عند زمن.
- :func:`caretzoom_png_bytes` ورقة اتصال PNG.
- :func:`caretzoom_svg_text` مسار المؤشر SVG.
- :func:`caretzoom_chapters_text` فصول المناطق.
- :func:`caretzoom_manifest_text` بيان المناطق.
- البوابة ``caretzoom_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, events, duration_s, fps, width, height,
  zoom, hold_s, ease_s, captions,
  hide_cursor_typing, rendered, status, accepted}
  بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف ScreenCraft وأي تسجيل أو رندر MP4
يبقون خارجًا؛ البوابة تشتق المناطق من الأحداث
المعلنة هنا محليًا وتحكم عليها.
"""

import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text

CAPABILITY = "film.caretzoom"

CARETZOOM_GUARANTEES = (
    ("declared", "board declared; licence MIT "
     "(ScreenCraft host stays outside, "
     "no code copied)"),
    ("regioned", "clicks and typing bursts become "
     "zoom regions automatically; overlapping "
     "regions merge, gaps stay wide"),
    ("tracked", "camera centre follows the text "
     "caret while typing with exponential "
     "smoothing; caret containment inside the "
     "crop measured per frame"),
    ("eased", "zoom scale eases in and out over "
     "the ease span; crop clamped inside the "
     "source frame at every frame"),
    ("cursor", "cursor hidden while typing, shown "
     "otherwise; camera travel and peak speed "
     "measured"),
    ("rendered", "contact sheet, SVG path, "
     "chapters and manifest compiled "
     "deterministically and hashed; tampered "
     "blocks"),
)
CARETZOOM_STATUSES = ("completed", "failed")
CARETZOOM_MAX_EVENTS = 2048
CARETZOOM_KINDS = ("click", "type", "caret", "move",
                   "key")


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
    """Validate/sort the log; returns (parsed,
    out_of_order). Key points are optional."""
    if not isinstance(events, (list, tuple)) or not (
            1 <= len(events) <= CARETZOOM_MAX_EVENTS):
        raise ValueError(
            "events 1..%d" % CARETZOOM_MAX_EVENTS)
    parsed = []
    out_of_order = 0
    prev_t = None
    for pos, raw in enumerate(events):
        if not isinstance(raw, dict):
            raise ValueError("event %d must be a dict" % pos)
        kind = str(raw.get("kind") or "").strip().lower()
        if kind not in CARETZOOM_KINDS:
            raise ValueError(
                "event %d kind %r unknown" % (pos, kind))
        t = _num(raw.get("t", raw.get("time_s")), "t")
        if t < 0 or t > duration:
            raise ValueError(
                "event %d t outside 0..duration" % pos)
        if prev_t is not None and t < prev_t - 1e-9:
            out_of_order += 1
        prev_t = t
        x, y = raw.get("x"), raw.get("y")
        if kind in ("click", "type", "caret", "move"):
            x, y = _num(x, "x"), _num(y, "y")
        else:
            x = _num(x, "x") if x is not None else None
            y = _num(y, "y") if y is not None else None
        parsed.append({
            "index": pos, "t": round(t, 6), "kind": kind,
            "x": round(x, 3) if x is not None else None,
            "y": round(y, 3) if y is not None else None,
            "label": str(raw.get("label") or "").strip(),
            "inside": bool(
                x is not None and y is not None
                and 0 <= x <= width and 0 <= y <= height)})
    parsed.sort(key=lambda e: (e["t"], e["index"]))
    return parsed, out_of_order


def _bursts(typing):
    """Typing bursts: a gap <= 1.0s stays one burst."""
    bursts = []
    for event in typing:
        if bursts and event["t"] - bursts[-1][-1]["t"] \
                <= 1.0 + 1e-9:
            bursts[-1].append(event)
        else:
            bursts.append([event])
    return bursts


def _regions(clicks, bursts, duration, hold_s, ease_s):
    """Click/typing anchors -> merged zoom regions
    spanning ease-in before to hold after."""
    anchors = [{
        "kind": "click", "start_t": event["t"],
        "end_t": event["t"], "label": event["label"],
        "points": [event]} for event in clicks]
    anchors += [{
        "kind": "typing", "start_t": burst[0]["t"],
        "end_t": burst[-1]["t"],
        "label": next((e["label"] for e in burst
                       if e["label"]), ""),
        "points": burst} for burst in bursts]
    anchors.sort(key=lambda a: a["start_t"])
    regions = []
    for anchor in anchors:
        start = max(0.0, anchor["start_t"] - ease_s)
        end = min(duration, anchor["end_t"] + hold_s)
        if regions and start <= regions[-1]["end_s"] \
                + 1e-9:
            region = regions[-1]
            region["end_s"] = round(
                max(region["end_s"], end), 6)
            region["anchors"].append(anchor)
        else:
            regions.append({"start_s": round(start, 6),
                            "end_s": round(end, 6),
                            "anchors": [anchor]})
    for pos, region in enumerate(regions):
        points = sorted(
            (p for a in region["anchors"]
             for p in a["points"]),
            key=lambda p: (p["t"], p["index"]))
        region["id"] = "zoom-%d" % (pos + 1)
        region["kinds"] = sorted(
            {a["kind"] for a in region["anchors"]})
        region["label"] = next(
            (a["label"] for a in region["anchors"]
             if a["label"]), "")
        region["points"] = [
            {"t": p["t"], "x": p["x"], "y": p["y"],
             "kind": p["kind"]} for p in points]
        region["duration_s"] = round(
            region["end_s"] - region["start_s"], 6)
        del region["anchors"]
    return regions


def _target_at(regions, t, width, height):
    """Caret/click target the camera wants at t,
    interpolated toward the next point within 1s."""
    point = None
    for region in regions:
        for p in region["points"]:
            if p["t"] <= t:
                point = p
    if point is None and regions:
        point = regions[0]["points"][0]
    if point is None:
        return width / 2.0, height / 2.0, None
    nxt = None
    for region in regions:
        for p in region["points"]:
            if p["t"] > t:
                nxt = p
                break
        if nxt:
            break
    if nxt is not None and nxt["t"] - point["t"] <= 1.0:
        span = max(nxt["t"] - point["t"], 1e-9)
        frac = min(max((t - point["t"]) / span, 0.0), 1.0)
        return (point["x"] + frac * (nxt["x"] - point["x"]),
                point["y"] + frac * (nxt["y"] - point["y"]),
                point)
    return point["x"], point["y"], point


def _region_scale(regions, t, zoom, ease_s):
    """Smoothstep scale in/out of the active region."""
    scale, active = 1.0, None
    for region in regions:
        if region["start_s"] <= t < region["end_s"]:
            active = region
            frac = min((t - region["start_s"]) / ease_s,
                       (region["end_s"] - t) / ease_s, 1.0)
            frac = max(frac, 0.0)
            smooth = frac * frac * (3.0 - 2.0 * frac)
            scale = 1.0 + (zoom - 1.0) * smooth
    return scale, active


def _samples(regions, bursts, frames, fps, width,
             height, zoom, ease_s, hide_cursor_typing):
    """Per-frame camera; returns (samples, travel,
    peak, contained, caret_frames, typing_frames,
    zoom_frames)."""
    samples = []
    cx, cy = width / 2.0, height / 2.0
    travel = peak_speed = 0.0
    prev = None
    contained = caret_frames = 0
    typing_frames = zoom_frames = 0
    alpha = 1.0 - 2.718281828 ** (-3.0 / fps)
    for frame in range(frames + 1):
        t = frame / fps
        scale, active = _region_scale(
            regions, t, zoom, ease_s)
        tx, ty, point = _target_at(
            regions, t, width, height)
        goal = (tx, ty) if active is not None else \
            (width / 2.0, height / 2.0)
        cx += (goal[0] - cx) * alpha
        cy += (goal[1] - cy) * alpha
        crop_w, crop_h = width / scale, height / scale
        left = min(max(cx - crop_w / 2.0, 0.0),
                   width - crop_w)
        top = min(max(cy - crop_h / 2.0, 0.0),
                  height - crop_h)
        is_typing = any(
            b[0]["t"] <= t <= b[-1]["t"] for b in bursts)
        if is_typing:
            typing_frames += 1
        if scale > 1.01:
            zoom_frames += 1
        if point is not None and active is not None \
                and point["kind"] in ("type", "caret"):
            caret_frames += 1
            margin = 24.0
            if left + margin <= tx <= left + crop_w \
                    - margin and top + margin <= ty \
                    <= top + crop_h - margin:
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
            "region": active["id"] if active else None,
            "typing": bool(is_typing),
            "cursor_visible": bool(
                not (is_typing and hide_cursor_typing))})
    return (samples, travel, peak_speed, contained,
            caret_frames, typing_frames, zoom_frames)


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


def caretzoom_compile(title, events, duration_s,
                      fps=30, width=1920, height=1080,
                      zoom=1.8, hold_s=1.2,
                      ease_s=0.6, captions=None,
                      hide_cursor_typing=True):
    """Compile caret-tracking auto-zoom regions.

    ``events`` is [{t, kind click|type|caret|move|
    key, x, y, label}]. Clicks anchor a region;
    type/caret events cluster into typing bursts
    (gap <= 1.0s) whose caret path the camera
    tracks with exponential smoothing. Regions span
    ease-in before the first anchor to ``hold_s``
    after the last, overlapping regions merge,
    scale eases in/out, the crop stays clamped in
    the ``width`` x ``height`` frame, caret
    containment and caption coverage are measured
    per frame. Structural problems raise
    ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("caretzoom title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    zoom = _num(zoom, "zoom")
    hold_s = _num(hold_s, "hold_s")
    ease_s = _num(ease_s, "ease_s")
    if min(duration, fps, width, height) <= 0 \
            or zoom < 1.0 or hold_s < 0 or ease_s <= 0:
        raise ValueError(
            "duration/fps/frame/zoom/hold/ease invalid")
    parsed, out_of_order = _parse_events(
        events, duration, width, height)
    clicks = [e for e in parsed if e["kind"] == "click"]
    typing = [e for e in parsed
              if e["kind"] in ("type", "caret")]
    outside = [e["index"] for e in parsed
               if e["x"] is not None and not e["inside"]]
    bursts = _bursts(typing)
    regions = _regions(clicks, bursts, duration,
                       hold_s, ease_s)
    frames = int(round(duration * fps))
    samples, travel, peak_speed, contained, \
        caret_frames, typing_frames, zoom_frames = \
        _samples(regions, bursts, frames, fps, width,
                 height, zoom, ease_s,
                 hide_cursor_typing)
    caption_spans, covered, fast_captions = _captions(
        captions, duration)
    zoom_time = sum(r["duration_s"] for r in regions)
    out = {
        "title": title, "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "zoom": zoom, "hold_s": hold_s, "ease_s": ease_s,
        "hide_cursor_typing": bool(hide_cursor_typing),
        "frames": frames, "events": parsed,
        "regions": regions, "samples": samples,
        "captions": caption_spans,
        "stats": {
            "events": len(parsed),
            "clicks": len(clicks),
            "typing_events": len(typing),
            "bursts": len(bursts),
            "regions": len(regions),
            "duration_s": round(duration, 6),
            "frames": frames,
            "zoom_time_s": round(zoom_time, 6),
            "zoom_coverage": round(
                zoom_time / duration, 6),
            "max_scale": round(max(
                (s["scale"] for s in samples),
                default=1.0), 6),
            "caret_containment": round(
                contained / caret_frames, 6)
            if caret_frames else 0.0,
            "caret_frames": caret_frames,
            "typing_frames": typing_frames,
            "zoom_frames": zoom_frames,
            "camera_travel_px": round(travel, 3),
            "peak_speed_px_s": round(peak_speed, 3),
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "outside_events": outside,
            "out_of_order": out_of_order,
            "unlabelled_regions": [
                r["id"] for r in regions
                if not r["label"]],
            "no_typing": not typing,
            "no_clicks": not clicks,
            "cursor_shown_typing": bool(
                typing and not hide_cursor_typing)}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def caretzoom_at(title, events, duration_s, time_s,
                 fps=30, width=1920, height=1080,
                 zoom=1.8, hold_s=1.2, ease_s=0.6,
                 captions=None,
                 hide_cursor_typing=True):
    """Camera state at ``time_s``: scale, centre,
    crop, active region, typing/cursor state.
    Out-of-range raises."""
    req = caretzoom_compile(
        title, events, duration_s, fps, width, height,
        zoom, hold_s, ease_s, captions,
        hide_cursor_typing)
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
            "typing": sample["typing"],
            "cursor_visible": sample["cursor_visible"]}


def caretzoom_chapters_text(title, events, duration_s,
                            fps=30, width=1920,
                            height=1080, zoom=1.8,
                            hold_s=1.2, ease_s=0.6,
                            captions=None,
                            hide_cursor_typing=True):
    """One chapter line per zoom region."""
    req = caretzoom_compile(
        title, events, duration_s, fps, width, height,
        zoom, hold_s, ease_s, captions,
        hide_cursor_typing)
    lines = [
        "%s %.3f..%.3f %s %s (%d points)"
        % (region["id"], region["start_s"],
           region["end_s"], "+".join(region["kinds"]),
           region["label"] or "unlabelled",
           len(region["points"]))
        for region in req["regions"]]
    return "\n".join(lines) + ("\n" if lines else "")


def caretzoom_manifest_text(title, events, duration_s,
                            fps=30, width=1920,
                            height=1080, zoom=1.8,
                            hold_s=1.2, ease_s=0.6,
                            captions=None,
                            hide_cursor_typing=True):
    """Region/camera manifest."""
    req = caretzoom_compile(
        title, events, duration_s, fps, width, height,
        zoom, hold_s, ease_s, captions,
        hide_cursor_typing)
    st = req["stats"]
    lines = ["# caretzoom %s %.3fs %d frames %d regions "
             "%d bursts zoom %.0f%% max %.2fx caret "
             "contained %.0f%% captions %.0f%% sha %s"
             % (req["title"], st["duration_s"],
                st["frames"], st["regions"],
                st["bursts"], 100 * st["zoom_coverage"],
                st["max_scale"],
                100 * st["caret_containment"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for region in req["regions"]:
        lines.append(
            "region %s %.3f..%.3f %s %s points %d"
            % (region["id"], region["start_s"],
               region["end_s"],
               "+".join(region["kinds"]),
               region["label"], len(region["points"])))
    lines.append(
        "camera travel %.0fpx peak %.0fpx/s "
        "typing frames %d zoom frames %d"
        % (st["camera_travel_px"],
           st["peak_speed_px_s"], st["typing_frames"],
           st["zoom_frames"]))
    return "\n".join(lines) + "\n"


def caretzoom_png_bytes(title, events, duration_s,
                        fps=30, width=1920, height=1080,
                        zoom=1.8, hold_s=1.2,
                        ease_s=0.6, captions=None,
                        hide_cursor_typing=True):
    """Contact sheet: frame, caret path, regions."""
    from PIL import Image, ImageDraw
    req = caretzoom_compile(
        title, events, duration_s, fps, width, height,
        zoom, hold_s, ease_s, captions,
        hide_cursor_typing)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20), "caretzoom %s: %.1fs %d regions "
              "%d bursts max %.2fx caret %.0f%%"
              % (req["title"], st["duration_s"],
                 st["regions"], st["bursts"],
                 st["max_scale"],
                 100 * st["caret_containment"]),
              fill=(240, 240, 245))
    sx = 920.0 / req["width"]
    sy = 360.0 / req["height"]
    draw.rectangle([90, 60, 1010, 420],
                   fill=(38, 44, 66),
                   outline=(90, 100, 130))
    colours = [(95, 209, 201), (232, 179, 75),
               (168, 110, 220), (120, 210, 130)]
    for pos, region in enumerate(req["regions"]):
        colour = colours[pos % len(colours)]
        pts = [(90 + p["x"] * sx, 60 + p["y"] * sy)
               for p in region["points"]]
        if len(pts) > 1:
            draw.line(pts, fill=colour, width=3)
        for x, y in pts:
            draw.ellipse([x - 5, y - 5, x + 5, y + 5],
                         fill=colour)
        if pts:
            draw.text((pts[0][0] + 8, pts[0][1] - 18),
                      "%s %s" % (region["id"],
                                  region["label"]),
                      fill=colour)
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
        "clicks %d typing %d"
        % (100 * st["zoom_coverage"],
           100 * st["caption_coverage"], st["clicks"],
           st["typing_events"]),
        "camera travel %.0fpx peak %.0fpx/s"
        % (st["camera_travel_px"],
           st["peak_speed_px_s"]),
        "caretzoom sha %s" % req["sha256"][:16]]
    y = 500
    for line in lines:
        draw.text((30, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def caretzoom_svg_text(title, events, duration_s,
                       fps=30, width=1920, height=1080,
                       zoom=1.8, hold_s=1.2,
                       ease_s=0.6, captions=None,
                       hide_cursor_typing=True):
    """Caret path + zoom regions as SVG."""
    req = caretzoom_compile(
        title, events, duration_s, fps, width, height,
        zoom, hold_s, ease_s, captions,
        hide_cursor_typing)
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
    for pos, region in enumerate(req["regions"]):
        colour = colours[pos % len(colours)]
        pts = " ".join(
            "%.1f,%.1f" % (40 + p["x"] * sx,
                           40 + p["y"] * sy)
            for p in region["points"])
        parts.append(
            '<polyline points="%s" fill="none" '
            'stroke="%s" stroke-width="3"/>' % (pts,
                                                colour))
        for p in region["points"]:
            parts.append(
                '<circle cx="%.1f" cy="%.1f" r="5" '
                'fill="%s"/>' % (40 + p["x"] * sx,
                                 40 + p["y"] * sy,
                                 colour))
    total = max(st["duration_s"], 1e-9)
    for region in req["regions"]:
        x = 40 + region["start_s"] / total * 880
        w = region["duration_s"] / total * 880
        parts.append(
            '<rect x="%.1f" y="430" width="%.1f" '
            'height="26" fill="#5f8fd1"/>' % (x, w))
    parts.append(
        '<text x="40" y="520" fill="#b4b4c3" '
        'font-size="13">caretzoom %s: %.1fs, %d '
        'regions, %d bursts, max %.2fx, caret '
        'contained %.0f%%, captions %.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["regions"], st["bursts"],
           st["max_scale"],
           100 * st["caret_containment"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "zoom": d.get("zoom", 1.8),
            "hold_s": d.get("hold_s", 1.2),
            "ease_s": d.get("ease_s", 0.6),
            "captions": d.get("captions"),
            "hide_cursor_typing": d.get(
                "hide_cursor_typing", True)}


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
        add("caretzoom-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("caretzoom-licence", "error",
            "licence %r is not MIT" % (d.get("licence"),),
            "declare MIT; the ScreenCraft host stays "
            "outside, no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = caretzoom_compile(
            d.get("title"), d.get("events"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("caretzoom-invalid-input", "error", str(exc),
            "declare events the tracker can hold",
            "regioned")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"regions": st["regions"],
                 "bursts": st["bursts"],
                 "duration_s": st["duration_s"],
                 "frames": st["frames"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["outside_events"],
             "caretzoom-event-outside", "error",
             "event(s) outside the frame: %s"
             % (st["outside_events"],),
             "keep caret/click points in frame",
             "tracked"),
            (st["no_typing"],
             "caretzoom-no-typing", "error",
             "no typing/caret events to track",
             "declare type/caret events", "tracked"),
            (st["caret_frames"]
             and st["caret_containment"] < 0.9,
             "caretzoom-caret-lost", "error",
             "caret inside crop only %.0f%% of "
             "typing frames"
             % (100 * st["caret_containment"]),
             "lower zoom or slow the caret path",
             "tracked"),
            (st["caption_coverage"] < 0.5,
             "caretzoom-caption-coverage", "error",
             "captions cover only %.0f%%"
             % (100 * st["caption_coverage"]),
             "caption at least half the clip",
             "regioned"),
            (st["unlabelled_regions"],
             "caretzoom-unlabelled-region", "warning",
             "region(s) with no label: %s"
             % (st["unlabelled_regions"],),
             "label regions for chapters", "regioned"),
            (st["no_clicks"],
             "caretzoom-no-clicks", "warning",
             "no click anchors",
             "declare clicks or accept typing-only",
             "regioned"),
            (st["max_scale"] > 2.5,
             "caretzoom-excessive-zoom", "warning",
             "max scale %.2fx over 2.5x"
             % st["max_scale"],
             "lower zoom; text turns to mush", "eased"),
            (st["peak_speed_px_s"] > 2400,
             "caretzoom-fast-camera", "warning",
             "camera peak %.0fpx/s"
             % st["peak_speed_px_s"],
             "spread anchors; camera whips", "cursor"),
            (st["fast_captions"],
             "caretzoom-fast-caption", "warning",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "regioned"),
            (st["cursor_shown_typing"],
             "caretzoom-cursor-while-typing", "warning",
             "cursor stays visible while typing",
             "hide the cursor while typing", "cursor"),
            (st["out_of_order"],
             "caretzoom-out-of-order", "warning",
             "%d event(s) out of time order"
             % st["out_of_order"],
             "sort the event log", "regioned"),
        ]
        for hit, code, severity, message, hint, guar \
                in checks:
            if hit:
                add(code, severity, message, hint, guar)
        if complete:
            if rendered != proof:
                add("caretzoom-rendered-mismatch", "error",
                    "rendered regions differ from "
                    "caretzoom_compile output",
                    "ship caretzoom_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CARETZOOM_STATUSES:
        add("caretzoom-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("caretzoom-output-failed", "error",
            "caretzoom marked failed",
            "recompile the regions; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    final = []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason")
                           or "").strip():
            final.append({
                "code": "caretzoom-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "caretzoom-accept-unknown-code",
                "severity": "error",
                "message": "accepted unknown code %r"
                           % (code,),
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
    accepted = accepted if isinstance(accepted, list) \
        else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("caretzoom bundle must be a dict")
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


def caretzoom_plan(d):
    """Plan the caret-tracking zoom gate. ``d`` is
    {"board": {"name"}, "licence": "MIT", "title",
    "events", "duration_s", "fps", "width",
    "height", "zoom", "hold_s", "ease_s",
    "captions", "hide_cursor_typing",
    "rendered": <caretzoom_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("caretzoom", _normalise,
                      _evaluate, d)


def caretzoom_check(plan):
    """Validate a :func:`caretzoom_plan` dict; findings
    are re-derived, never trusted from the plan."""
    return _gate_check("caretzoom", "a", _evaluate,
                       caretzoom_coverage, plan)


def caretzoom_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(caretzoom_check,
                        caretzoom_text, plan)


def caretzoom_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("caretzoom", caretzoom_check,
                      plan)


def caretzoom_coverage():
    """The six caret-tracking guarantees, all
    enforced, plus honest pipeline coverage: this
    module derives zoom regions from clicks/typing,
    tracks the caret, eases scale and compiles
    chapters/manifest itself; the ScreenCraft
    host that inspired the shape and any
    recording or MP4 render stay outside."""
    return {"total": len(CARETZOOM_GUARANTEES),
            "enforced": len(CARETZOOM_GUARANTEES),
            "guarantees": [g[0]
                           for g in CARETZOOM_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "board, MIT licence"},
                {"stage": "regioned", "status": "covered",
                 "note": "click/typing zoom regions"},
                {"stage": "tracked", "status": "covered",
                 "note": "caret containment per frame"},
                {"stage": "eased", "status": "covered",
                 "note": "scale ease, crop clamped"},
                {"stage": "cursor", "status": "covered",
                 "note": "hidden while typing"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, events,
    duration_s} فيُجمَّع التتبع هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "caretzoom needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or not bundle.get("events") \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "caretzoom needs rendered, or "
                "title+events+duration_s")
        bundle["rendered"] = caretzoom_compile(
            bundle["title"], bundle["events"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = caretzoom_report(caretzoom_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة التكبير التلقائي بتتبع مؤشر النص: "
        "النقرات ودفعات الكتابة تتحول تلقائيًا إلى "
        "مناطق تكبير متداخلها يندمج وفجواتها تبقى "
        "واسعة، ومركز الكاميرا يتبع المؤشر بتنعيم "
        "أسي فيُقاس احتواؤه داخل القصّ لكل إطار، "
        "والمقياس يُخفَّف دخولًا وخروجًا والقصّ "
        "محصور داخل المصدر، والمؤشر يُخفى أثناء "
        "الكتابة، وورقة PNG ومسار SVG وفصول وبيان "
        "مناطق قبل الشحن",
        "board{name}, licence, title, events, "
        "duration_s, fps?, width?, height?, zoom?, "
        "hold_s?, ease_s?, captions?, "
        "hide_cursor_typing?, rendered? | "
        "title+events+duration_s, accepted?"),
}
