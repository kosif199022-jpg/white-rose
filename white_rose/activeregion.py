"""بوابة قصّ المنطقة النشطة (film.activeregion).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``activeregion`` في القلم الحي (run 101):
القصّ يُشتق من مستطيلات نشاط مؤقّتة نفسها — لكل
إطار تتّحد المستطيلات النشطة في نافذة النظر،
وتتوسّع بالحشو، وتأخذ نسبة أبعاد الإطار، وتحترم
أقصى تكبير وتُحصر داخل الإطار؛ ومركز القصّ
ولوغاريتم عرضه يخفّان أسيًّا نحو الهدف (الخروج
أسرع من الدخول لالتقاط النشاط الجديد)، ويثبت
القصّ عبر الخمول القصير ثم يعود للإطار الكامل.
العينات خفيفة الوزن تُسمّى وتُستبعد من الاتحاد،
واحتواء مساحة المستطيلات النشطة ونسبة مساحة
القصّ ومسافة الكاميرا وذروة سرعتها تُقاس،
وتغطية التعليقات وسرعة قراءتها تُقاسان، وورقة
PNG وخريطة SVG وفصول وبيان تُجمَّع حتميًا
وتُهشَّم. نموذج GabutSkuy/ai-screen-recorder
مدروس منها (MIT كما دوّنه القلم؛ المضيف المسجّل
نفسه غير مضمّن ولا أي رندر MP4) — عقد فقط، لا
مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.elemzoom`` كل نقرة تُحلّ إلى أصغر عنصر
مكتشف حاوٍ، و``film.focuszone`` مناطق تركيز من
نص الإيقاع، و``film.clickblock`` كتل تكبير قابلة
للتحرير من النقرات واليدوي، و``film.springseg``
مقاطع إطارات نقر بنابض لكلٍّ منها؛ لا شيء قبلها
اشتُق قصّه من مستطيلات نشاط مؤقّتة باتحاد نافذة
نظر وحشو ونسبة أبعاد وتخفيف أسي غير متماثل
وثبات عبر الخمول القصير.

- :func:`activeregion_compile` اتحاد المستطيلات
  وتخفيف القصّ وقياس الاحتواء.
- :func:`activeregion_at` القصّ عند زمن.
- :func:`activeregion_png_bytes` ورقة اتصال PNG.
- :func:`activeregion_svg_text` خريطة المستطيلات
  ومسار القصّ SVG.
- :func:`activeregion_chapters_text` فصول الحلقات.
- :func:`activeregion_manifest_text` بيان النشاط
  والقصّ والكاميرا.
- البوابة ``activeregion_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, samples, duration_s, fps, width, height,
  padding, window_s, max_zoom, min_weight,
  smoothing_tau_s, hold_s, captions, rendered,
  status, accepted} بست ضمانات. الإعفاءات بكود
  دقيق + سبب.

حد صريح: مضيف ai-screen-recorder المسجّل وأي
رندر MP4 يبقون خارجًا؛ البوابة تبني مسار القصّ
على مستطيلات النشاط المعلنة هنا محليًا وتحكم
عليها.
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

CAPABILITY = "film.activeregion"

ACTIVEREGION_GUARANTEES = (
    ("declared", "board named and licence MIT "
     "(GabutSkuy/ai-screen-recorder MIT per post)"),
    ("sampled", "timestamped activity rects parsed "
     "with label and weight; outside, low-weight, "
     "unlabelled and out-of-order named"),
    ("unioned", "per frame the active rects in the "
     "look window union, expand by padding, take "
     "the frame aspect and clamp in frame; "
     "excessive zoom named"),
    ("smoothed", "crop centre and log-size ease "
     "exponentially toward the target (faster "
     "zooming out than in), hold through brief "
     "inactivity, then ease to the full frame; "
     "area containment, crop ratio, travel and "
     "peak speed measured"),
    ("captioned", "caption coverage and reading "
     "speed measured; long idle gaps named"),
    ("rendered", "contact sheet, SVG map, "
     "chapters and manifest compiled "
     "deterministically and hashed; tampered "
     "blocks"),
)
ACTIVEREGION_STATUSES = ("completed", "failed")
ACTIVEREGION_MAX_SAMPLES = 8192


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


def _parse_samples(samples, duration, width, height,
                   min_weight):
    """Declared rects -> parsed rows + disorder count."""
    if not isinstance(samples, list):
        raise ValueError("samples must be a list")
    if len(samples) > ACTIVEREGION_MAX_SAMPLES:
        raise ValueError("too many samples")
    parsed, out_of_order, prev_start = [], 0, None
    for index, raw in enumerate(samples):
        if not isinstance(raw, dict):
            raise ValueError("sample must be a dict")
        if raw.get("start_s") is not None:
            start = _num(raw.get("start_s"),
                         "sample start_s")
            end = _num(raw.get("end_s", start + 0.5),
                       "sample end_s")
        else:
            start = _num(raw.get("t_s", raw.get("t")),
                         "sample t_s")
            end = start + 0.5
        x = _num(raw.get("x"), "sample x")
        y = _num(raw.get("y"), "sample y")
        w = _num(raw.get("w"), "sample w")
        h = _num(raw.get("h"), "sample h")
        weight = _num(raw.get("weight", 1.0),
                      "sample weight")
        if start < 0 or end <= start \
                or end > duration:
            raise ValueError("sample span invalid")
        if w <= 0 or h <= 0 or weight < 0:
            raise ValueError(
                "sample rect/weight invalid")
        if prev_start is not None \
                and start < prev_start:
            out_of_order += 1
        prev_start = start
        parsed.append({
            "id": "act-%d" % (index + 1),
            "index": index,
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "rect": [round(x, 3), round(y, 3),
                     round(w, 3), round(h, 3)],
            "weight": round(weight, 6),
            "label": str(raw.get("label")
                         or "").strip(),
            "inside": (0 <= x and 0 <= y
                       and x + w <= width
                       and y + h <= height),
            "low_weight": weight < min_weight})
    return parsed, out_of_order


def _episodes(ordered, hold_s):
    """Activity episodes: kept samples whose starts
    fall within ``hold_s`` of the running end join
    one episode, keeping every label and member."""
    episodes = []
    for sample in ordered:
        if sample["low_weight"]:
            continue
        if episodes and sample["start_s"] \
                - episodes[-1]["end_s"] <= hold_s:
            ep = episodes[-1]
            ep["end_s"] = max(ep["end_s"],
                              sample["end_s"])
            if sample["label"] and sample["label"] \
                    not in ep["labels"]:
                ep["labels"].append(sample["label"])
            ep["members"].append(sample["index"])
        else:
            episodes.append({
                "id": "ep-%d" % (len(episodes) + 1),
                "start_s": sample["start_s"],
                "end_s": sample["end_s"],
                "labels": [sample["label"]]
                if sample["label"] else [],
                "members": [sample["index"]]})
    for ep in episodes:
        ep["duration_s"] = round(
            ep["end_s"] - ep["start_s"], 6)
        ep["label"] = ep["labels"][0] \
            if ep["labels"] else ""
    return episodes


def _target(active, width, height, padding,
            max_zoom):
    """Union rect of the window's activity, padded,
    aspect-fitted, zoom-capped and clamped; also
    reports whether the zoom cap bit."""
    aspect = width / height
    x0 = min(s["rect"][0] for s in active) - padding
    y0 = min(s["rect"][1] for s in active) - padding
    x1 = max(s["rect"][0] + s["rect"][2]
             for s in active) + padding
    y1 = max(s["rect"][1] + s["rect"][3]
             for s in active) + padding
    tw, th = x1 - x0, y1 - y0
    if tw / th < aspect:
        tw = th * aspect
    else:
        th = tw / aspect
    clamped = tw < width / max_zoom
    if clamped:
        tw = width / max_zoom
        th = tw / aspect
    tw = min(tw, width)
    th = tw / aspect
    tcx = min(max((x0 + x1) / 2.0, tw / 2.0),
              width - tw / 2.0)
    tcy = min(max((y0 + y1) / 2.0, th / 2.0),
              height - th / 2.0)
    return (tcx, tcy, tw), clamped


def _track(ordered, frames, fps, width, height,
           padding, window_s, max_zoom,
           smoothing_tau_s, hold_s):
    """Per-frame crop rows plus the measured totals:
    the centre and log-width ease exponentially
    toward each frame's target, faster zooming out
    than in; brief inactivity holds the last
    target, longer idleness eases to full frame."""
    aspect = width / height
    dt = 1.0 / fps
    cx, cy = width / 2.0, height / 2.0
    log_w = math.log(width)
    last_target = last_active_t = None
    rows, ratios = [], []
    travel = peak_speed = 0.0
    prev = None
    contained = active_area = 0.0
    counts = {"active": 0, "hold": 0, "idle": 0}
    zoom_clamped = 0
    longest_idle = idle_run = 0.0
    for frame in range(frames + 1):
        t = frame * dt
        lo_t = t - window_s / 2.0
        hi_t = t + window_s / 2.0
        kept = [s for s in ordered
                if not s["low_weight"]]
        windowed = [s for s in kept
                    if s["start_s"] <= hi_t
                    and s["end_s"] >= lo_t]
        now = [s for s in kept
               if s["start_s"] <= t < s["end_s"]]
        if windowed:
            target, clamped = _target(
                windowed, width, height, padding,
                max_zoom)
            zoom_clamped += 1 if clamped else 0
            last_target = target
            if now:
                last_active_t = t
            state = "active" if now else "window"
        elif last_target is not None \
                and last_active_t is not None \
                and t - last_active_t <= hold_s:
            target, state = last_target, "hold"
            counts["hold"] += 1
        else:
            target = (width / 2.0, height / 2.0,
                      width)
            state = "idle"
            counts["idle"] += 1
        if now:
            counts["active"] += 1
            idle_run = 0.0
        else:
            idle_run += dt
            longest_idle = max(longest_idle, idle_run)
        if frame:
            tau = smoothing_tau_s * (
                0.45 if math.log(target[2]) > log_w
                else 1.0)
            alpha = 1.0 - math.exp(-dt / tau)
            cx += (target[0] - cx) * alpha
            cy += (target[1] - cy) * alpha
            log_w += (math.log(target[2]) - log_w) \
                * alpha
        crop_w = min(math.exp(log_w), width)
        crop_h = crop_w / aspect
        left = min(max(cx - crop_w / 2.0, 0.0),
                   width - crop_w)
        top = min(max(cy - crop_h / 2.0, 0.0),
                  height - crop_h)
        for sample in now:
            rx, ry, rw, rh = sample["rect"]
            ix = max(0.0, min(rx + rw, left + crop_w)
                     - max(rx, left))
            iy = max(0.0, min(ry + rh, top + crop_h)
                     - max(ry, top))
            contained += ix * iy * sample["weight"]
            active_area += rw * rh * sample["weight"]
        ratios.append(crop_w * crop_h
                      / (width * height))
        if prev is not None:
            step = math.hypot(cx - prev[0],
                              cy - prev[1])
            travel += step
            peak_speed = max(peak_speed, step * fps)
        prev = (cx, cy)
        rows.append({
            "frame": frame, "t": round(t, 6),
            "state": state,
            "zoom": round(width / crop_w, 6),
            "centre": [round(cx, 3), round(cy, 3)],
            "crop": [round(left, 3), round(top, 3),
                     round(crop_w, 3),
                     round(crop_h, 3)],
            "target_crop_w": round(target[2], 3),
            "active": [s["id"] for s in now],
            "labels": sorted({s["label"] for s in now
                              if s["label"]})})
    totals = {
        "active_frames": counts["active"],
        "hold_frames": counts["hold"],
        "idle_frames": counts["idle"],
        "zoom_clamped_frames": zoom_clamped,
        "containment": round(
            contained / active_area, 6)
        if active_area else 0.0,
        "crop_area_ratio": round(
            sum(ratios) / len(ratios), 6)
        if ratios else 1.0,
        "min_crop_area_ratio": round(
            min(ratios), 6) if ratios else 1.0,
        "camera_travel_px": round(travel, 3),
        "peak_speed_px_s": round(peak_speed, 3),
        "longest_idle_s": round(longest_idle, 6)}
    return rows, totals


def _captions(captions, duration):
    """Caption spans, union coverage, fast list."""
    spans = []
    for raw in captions or []:
        if not isinstance(raw, dict):
            raise ValueError("caption must be a dict")
        start = _num(raw.get("start_s"),
                     "caption start_s")
        end = _num(raw.get("end_s"), "caption end_s")
        if start < 0 or end <= start \
                or end > duration:
            raise ValueError("caption span invalid")
        spans.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "text": str(raw.get("text")
                        or "").strip()})
    cursor = covered = 0.0
    for span in sorted(spans,
                       key=lambda s: s["start_s"]):
        if span["end_s"] > cursor:
            covered += span["end_s"] - max(
                cursor, span["start_s"])
            cursor = span["end_s"]
    fast = [s["text"][:24] for s in spans
            if s["text"] and len(s["text"].split())
            / (s["end_s"] - s["start_s"]) > 4.0]
    return spans, round(covered / duration, 6), fast


def activeregion_compile(title, samples, duration_s,
                         fps=30, width=1920,
                         height=1080, padding=110,
                         window_s=0.6, max_zoom=2.6,
                         min_weight=0.15,
                         smoothing_tau_s=0.45,
                         hold_s=0.8, captions=None):
    """Compile a smoothed active-region crop track
    from timestamped activity rects; structural
    problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("activeregion title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    padding = _num(padding, "padding")
    window_s = _num(window_s, "window_s")
    max_zoom = _num(max_zoom, "max_zoom")
    min_weight = _num(min_weight, "min_weight")
    smoothing_tau_s = _num(smoothing_tau_s,
                           "smoothing_tau_s")
    hold_s = _num(hold_s, "hold_s")
    if duration <= 0 or fps <= 0 or width <= 0 \
            or height <= 0:
        raise ValueError("duration/fps/width/height > 0")
    if padding < 0 or window_s < 0 or hold_s < 0:
        raise ValueError("padding/window_s/hold_s >= 0")
    if max_zoom < 1.0 or min_weight < 0:
        raise ValueError(
            "max_zoom >= 1, min_weight >= 0")
    if smoothing_tau_s <= 0:
        raise ValueError("smoothing_tau_s > 0")
    parsed, out_of_order = _parse_samples(
        samples, duration, width, height, min_weight)
    ordered = sorted(parsed, key=lambda s: (
        s["start_s"], s["end_s"], s["index"]))
    episodes = _episodes(ordered, hold_s)
    frames = int(round(duration * fps))
    rows, totals = _track(
        ordered, frames, fps, width, height, padding,
        window_s, max_zoom, smoothing_tau_s, hold_s)
    spans, caption_coverage, fast = _captions(
        captions, duration)
    stats = {
        "samples": len(parsed),
        "episodes": len(episodes),
        "duration_s": round(duration, 6),
        "frames": frames,
        "active_frames": totals["active_frames"],
        "hold_frames": totals["hold_frames"],
        "idle_frames": totals["idle_frames"],
        "active_coverage": round(
            totals["active_frames"]
            / max(frames, 1), 6),
        "containment": totals["containment"],
        "crop_area_ratio": totals["crop_area_ratio"],
        "min_crop_area_ratio":
            totals["min_crop_area_ratio"],
        "max_zoom": round(max(
            (s["zoom"] for s in rows), default=1.0), 6),
        "mean_zoom": round(sum(
            s["zoom"] for s in rows) / len(rows), 6)
        if rows else 1.0,
        "zoom_clamped_frames":
            totals["zoom_clamped_frames"],
        "camera_travel_px": totals["camera_travel_px"],
        "peak_speed_px_s": totals["peak_speed_px_s"],
        "longest_idle_s": totals["longest_idle_s"],
        "caption_coverage": caption_coverage,
        "fast_captions": fast,
        "outside_samples": [s["id"] for s in parsed
                            if not s["inside"]],
        "unlabelled_samples": [s["id"] for s in parsed
                               if not s["label"]],
        "low_weight_samples": [s["id"] for s in parsed
                               if s["low_weight"]],
        "out_of_order": out_of_order,
        "no_samples": not parsed}
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "padding": padding, "window_s": window_s,
        "max_zoom": max_zoom, "min_weight": min_weight,
        "smoothing_tau_s": smoothing_tau_s,
        "hold_s": hold_s,
        "frames": frames,
        "declared_samples": parsed,
        "samples": rows, "episodes": episodes,
        "captions": spans, "stats": stats}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def _compile_args(title, samples, duration_s, fps,
                  width, height, padding, window_s,
                  max_zoom, min_weight,
                  smoothing_tau_s, hold_s, captions):
    return (title, samples, duration_s), {
        "fps": fps, "width": width, "height": height,
        "padding": padding, "window_s": window_s,
        "max_zoom": max_zoom, "min_weight": min_weight,
        "smoothing_tau_s": smoothing_tau_s,
        "hold_s": hold_s, "captions": captions}


def activeregion_at(title, samples, duration_s,
                    time_s, **kwargs):
    """Active-region crop state at ``time_s``."""
    req = activeregion_compile(title, samples,
                               duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError(
            "time %ss outside 0..%ss"
            % (t, req["duration_s"]))
    frame = int(round(t * req["fps"]))
    sample = req["samples"][min(frame, req["frames"])]
    return {"time_s": round(t, 6), "frame": frame,
            "state": sample["state"],
            "zoom": sample["zoom"],
            "centre": sample["centre"],
            "crop": sample["crop"],
            "active": sample["active"],
            "labels": sample["labels"]}


def activeregion_chapters_text(title, samples,
                               duration_s, **kwargs):
    """One chapter line per activity episode."""
    req = activeregion_compile(title, samples,
                               duration_s, **kwargs)
    lines = [
        "%s %.3f..%.3f %s (members %d)"
        % (e["id"], e["start_s"], e["end_s"],
           ",".join(e["labels"]) or "unlabelled",
           len(e["members"]))
        for e in req["episodes"]]
    return "\n".join(lines) + ("\n" if lines else "")


def activeregion_manifest_text(title, samples,
                               duration_s, **kwargs):
    """Activity/crop/camera manifest."""
    req = activeregion_compile(title, samples,
                               duration_s, **kwargs)
    st = req["stats"]
    lines = ["# activeregion %s %.3fs %d frames "
             "%d samples %d episodes active %.0f%% "
             "contained %.0f%% crop-area %.0f%% "
             "max %.2fx captions %.0f%% sha %s"
             % (req["title"], st["duration_s"],
                st["frames"], st["samples"],
                st["episodes"],
                100 * st["active_coverage"],
                100 * st["containment"],
                100 * st["crop_area_ratio"],
                st["max_zoom"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for ep in req["episodes"]:
        lines.append(
            "episode %s %.3f..%.3f %s members %s"
            % (ep["id"], ep["start_s"], ep["end_s"],
               ",".join(ep["labels"]), ep["members"]))
    lines.append(
        "camera travel %.0fpx peak %.0fpx/s "
        "active frames %d hold %d idle %d "
        "longest idle %.2fs"
        % (st["camera_travel_px"],
           st["peak_speed_px_s"],
           st["active_frames"], st["hold_frames"],
           st["idle_frames"], st["longest_idle_s"]))
    return "\n".join(lines) + "\n"


_COLOURS = [(95, 209, 201), (232, 179, 75),
            (168, 110, 220), (120, 210, 130)]
_COLOURS_HEX = ["#5fd1c9", "#e8b34b",
                "#a86edc", "#78d282"]


def activeregion_png_bytes(title, samples,
                           duration_s, **kwargs):
    """Contact sheet: activity rects, crop track."""
    from PIL import Image, ImageDraw
    req = activeregion_compile(title, samples,
                               duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "activeregion %s: %.1fs %d samples %d "
              "episodes contained %.0f%% "
              "crop-area %.0f%%"
              % (req["title"], st["duration_s"],
                 st["samples"], st["episodes"],
                 100 * st["containment"],
                 100 * st["crop_area_ratio"]),
              fill=(240, 240, 245))
    sx, sy = 920.0 / req["width"], 360.0 / req["height"]
    draw.rectangle([90, 60, 1010, 420],
                   fill=(38, 44, 66),
                   outline=(90, 100, 130))
    for pos, sample in enumerate(
            req["declared_samples"]):
        colour = _COLOURS[pos % len(_COLOURS)]
        x, y, w, h = sample["rect"]
        draw.rectangle([90 + x * sx, 60 + y * sy,
                        90 + (x + w) * sx,
                        60 + (y + h) * sy],
                       outline=colour, width=3)
        draw.text((90 + x * sx, 60 + y * sy - 18),
                  "%s %s" % (sample["id"],
                             sample["label"]),
                  fill=colour)
    for sample in req["samples"][::15]:
        left, top, w, h = sample["crop"]
        draw.rectangle([90 + left * sx, 60 + top * sy,
                        90 + (left + w) * sx,
                        60 + (top + h) * sy],
                       outline=(240, 240, 245), width=1)
    path = [(90 + s["centre"][0] * sx,
             60 + s["centre"][1] * sy)
            for s in req["samples"][::6]]
    if len(path) > 1:
        draw.line(path, fill=(240, 240, 245), width=2)
    total = max(st["duration_s"], 1e-9)
    for pos, ep in enumerate(req["episodes"]):
        x0 = 90 + ep["start_s"] / total * 920
        x1 = 90 + ep["end_s"] / total * 920
        draw.rectangle([x0, 440, x1, 472],
                       fill=_COLOURS[pos % len(_COLOURS)])
        draw.text((x0 + 4, 448), ep["id"],
                  fill=(20, 20, 28))
    lines = [
        "active %.0f%% captions %.0f%% max %.2fx "
        "mean %.2fx"
        % (100 * st["active_coverage"],
           100 * st["caption_coverage"],
           st["max_zoom"], st["mean_zoom"]),
        "hold %d idle %d longest idle %.2fs "
        "zoom-clamped %d"
        % (st["hold_frames"], st["idle_frames"],
           st["longest_idle_s"],
           st["zoom_clamped_frames"]),
        "camera travel %.0fpx peak %.0fpx/s"
        % (st["camera_travel_px"],
           st["peak_speed_px_s"]),
        "activeregion sha %s" % req["sha256"][:16]]
    y = 500
    for line in lines:
        draw.text((30, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def activeregion_svg_text(title, samples,
                          duration_s, **kwargs):
    """Activity rects + crop path as SVG."""
    req = activeregion_compile(title, samples,
                               duration_s, **kwargs)
    st = req["stats"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="560">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>',
             '<rect x="40" y="40" width="880" '
             'height="360" fill="#262c42"/>']
    sx, sy = 880.0 / req["width"], 360.0 / req["height"]
    points = " ".join(
        "%.1f,%.1f" % (40 + s["centre"][0] * sx,
                       40 + s["centre"][1] * sy)
        for s in req["samples"][::6])
    parts.append(
        '<polyline points="%s" fill="none" '
        'stroke="#f0f0f5" stroke-width="2"/>' % points)
    for pos, sample in enumerate(
            req["declared_samples"]):
        colour = _COLOURS_HEX[pos % len(_COLOURS_HEX)]
        x, y, w, h = sample["rect"]
        parts.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" '
            'height="%.1f" fill="none" stroke="%s" '
            'stroke-width="3"/>'
            % (40 + x * sx, 40 + y * sy, w * sx,
               h * sy, colour))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="%s" '
            'font-size="12">%s %s</text>'
            % (40 + x * sx, 40 + y * sy - 6, colour,
               sample["id"], sample["label"]))
    total = max(st["duration_s"], 1e-9)
    for pos, ep in enumerate(req["episodes"]):
        x = 40 + ep["start_s"] / total * 880
        w = (ep["end_s"] - ep["start_s"]) / total * 880
        parts.append(
            '<rect x="%.1f" y="430" width="%.1f" '
            'height="26" fill="%s"/>'
            % (x, w,
               _COLOURS_HEX[pos % len(_COLOURS_HEX)]))
    parts.append(
        '<text x="40" y="520" fill="#b4b4c3" '
        'font-size="13">activeregion %s: %.1fs, %d '
        'samples, %d episodes, contained %.0f%%, '
        'crop-area %.0f%%, captions %.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["samples"], st["episodes"],
           100 * st["containment"],
           100 * st["crop_area_ratio"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "padding": d.get("padding", 110),
            "window_s": d.get("window_s", 0.6),
            "max_zoom": d.get("max_zoom", 2.6),
            "min_weight": d.get("min_weight", 0.15),
            "smoothing_tau_s":
                d.get("smoothing_tau_s", 0.45),
            "hold_s": d.get("hold_s", 0.8),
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

    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("activeregion-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("activeregion-licence", "error",
            "licence %r is not MIT" % (d.get("licence"),),
            "declare MIT; the ai-screen-recorder host "
            "stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = activeregion_compile(
            d.get("title"), d.get("samples"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("activeregion-invalid-input", "error",
            str(exc),
            "declare samples the compiler can hold",
            "sampled")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"samples": st["samples"],
                 "episodes": st["episodes"],
                 "duration_s": st["duration_s"],
                 "frames": st["frames"],
                 "sha256": proof["sha256"]}
        if st["no_samples"]:
            add("activeregion-no-samples", "error",
                "no activity samples declared",
                "declare timestamped activity rects",
                "sampled")
        if st["outside_samples"]:
            add("activeregion-sample-outside", "error",
                "activity rect(s) outside the frame: %s"
                % (st["outside_samples"],),
                "keep activity rects in frame",
                "sampled")
        if st["active_frames"] \
                and st["containment"] < 0.9:
            add("activeregion-containment", "error",
                "active rect area inside crop only "
                "%.0f%%" % (100 * st["containment"]),
                "raise padding/window or lower max_zoom",
                "smoothed")
        if st["caption_coverage"] < 0.5:
            add("activeregion-caption-coverage",
                "error",
                "captions cover only %.0f%%"
                % (100 * st["caption_coverage"]),
                "caption at least half the clip",
                "captioned")
        if st["unlabelled_samples"]:
            add("activeregion-unlabelled", "warning",
                "unlabelled sample(s): %s"
                % (st["unlabelled_samples"],),
                "label samples for chapters", "sampled")
        if st["low_weight_samples"]:
            add("activeregion-low-weight", "warning",
                "low-weight sample(s) excluded: %s"
                % (st["low_weight_samples"],),
                "raise weight or lower min_weight",
                "sampled")
        if st["zoom_clamped_frames"]:
            add("activeregion-excessive-zoom", "warning",
                "crop clamped at max zoom for %d "
                "frame(s)" % st["zoom_clamped_frames"],
                "raise max_zoom or accept softer zoom",
                "unioned")
        if st["peak_speed_px_s"] > 2400:
            add("activeregion-fast-camera", "warning",
                "camera peak %.0fpx/s"
                % st["peak_speed_px_s"],
                "spread activity; camera whips",
                "smoothed")
        if st["fast_captions"]:
            add("activeregion-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["longest_idle_s"] > 3.0:
            add("activeregion-idle-gap", "warning",
                "longest no-activity gap %.2fs"
                % st["longest_idle_s"],
                "trim the idle stretch or add activity",
                "captioned")
        if st["out_of_order"]:
            add("activeregion-out-of-order", "warning",
                "%d sample(s) out of time order"
                % st["out_of_order"],
                "sort the sample list", "sampled")
        if complete:
            if rendered != proof:
                add("activeregion-rendered-mismatch",
                    "error",
                    "rendered crop differs from "
                    "activeregion_compile output",
                    "ship activeregion_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in ACTIVEREGION_STATUSES:
        add("activeregion-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("activeregion-output-failed", "error",
            "activeregion marked failed",
            "recompile the crop; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "activeregion", raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError(
            "activeregion bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "samples": d.get("samples"),
           "duration_s": d.get("duration_s")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def activeregion_plan(d):
    """Plan the active-region crop gate. ``d`` is
    {"board": {"name"}, "licence": "MIT", "title",
    "samples", "duration_s", "fps", "width",
    "height", "padding", "window_s", "max_zoom",
    "min_weight", "smoothing_tau_s", "hold_s",
    "captions", "rendered": <activeregion_compile
    output>, "status", "accepted": [...]}. Ready
    needs zero errors AND completeness AND
    verification."""
    return _gate_plan("activeregion", _normalise,
                      _evaluate, d)


def activeregion_check(plan):
    """Validate an :func:`activeregion_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("activeregion", "a",
                       _evaluate,
                       activeregion_coverage, plan)


def activeregion_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(activeregion_check,
                        activeregion_text, plan)


def activeregion_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("activeregion",
                      activeregion_check, plan)


def activeregion_coverage():
    """The six active-region guarantees, all
    enforced, plus honest pipeline coverage: this
    module unions timestamped activity rects, pads
    and aspects the crop, smooths/holds it,
    measures containment and compiles chapters/
    manifest itself; the ai-screen-recorder host
    that inspired the shape and any MP4 render
    stay outside."""
    return {"total": len(ACTIVEREGION_GUARANTEES),
            "enforced": len(ACTIVEREGION_GUARANTEES),
            "guarantees": [g[0] for g in
                           ACTIVEREGION_GUARANTEES],
            "pipeline": [
                {"stage": "declared",
                 "status": "covered",
                 "note": "board, MIT licence"},
                {"stage": "sampled",
                 "status": "covered",
                 "note": "timestamped activity rects"},
                {"stage": "unioned",
                 "status": "covered",
                 "note": "window union, padding, "
                         "aspect"},
                {"stage": "smoothed",
                 "status": "covered",
                 "note": "exponential ease, hold, "
                         "idle"},
                {"stage": "captioned",
                 "status": "covered",
                 "note": "coverage, reading speed"},
                {"stage": "rendered",
                 "status": "covered",
                 "note": "sheet, SVG, chapters, "
                         "manifest"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    samples, duration_s} فيُجمَّع البناء هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "activeregion needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("samples") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "activeregion needs rendered, or "
                "title+samples+duration_s")
        bundle["rendered"] = activeregion_compile(
            bundle["title"], bundle["samples"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = activeregion_report(
        activeregion_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة قصّ المنطقة النشطة: مستطيلات نشاط "
        "مؤقّتة تتّحد في نافذة النظر لكل إطار "
        "وتتوسّع بالحشو وتأخذ نسبة أبعاد الإطار "
        "وتحترم أقصى تكبير وتُحصر داخل الإطار، "
        "ومركز القصّ ولوغاريتم عرضه يخفّان أسيًّا "
        "نحو الهدف (الخروج أسرع من الدخول) ويثبت "
        "عبر الخمول القصير ثم يعود للإطار الكامل، "
        "واحتواء مساحة النشاط ونسبة مساحة القصّ "
        "ومسافة الكاميرا وذروة سرعتها وتغطية "
        "التعليقات وسرعة قراءتها تُقاس، وورقة PNG "
        "وخريطة SVG وفصول وبيان قبل الشحن",
        "board{name}, licence, title, samples, "
        "duration_s, fps?, width?, height?, "
        "padding?, window_s?, max_zoom?, "
        "min_weight?, smoothing_tau_s?, hold_s?, "
        "captions?, rendered? | "
        "title+samples+duration_s, accepted?"),
}
