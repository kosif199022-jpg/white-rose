"""بوابة متابعة النافذة النشطة
(film.winfollow).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``winfollow`` في القلم الحي (run 110):
الوحدة هنا هي النافذة النشطة نفسها — نوافذ معلنة
بمعرّف وتطبيق وعنوان وامتداد نشاط ومستطيل وترتيب
عمق (z-order) — والنافذة الأعلى غير المصغّرة
تقود الكاميرا، والمتداخلات النشطة تُظلَّل بترتيب
العمق وتُعدّ، والمصغّرة لا تُتابَع أبدًا، وملء
الشاشة يمسك الإطار الكامل، والفجوات تنعّم عائدة
إلى الإطار الكامل. كل نافذة متابَعة تُؤطَّر بهامش
حشوة معلن داخل قصّ بنسبة المصدر، وتكبير الملاءمة
محصور بـ max_zoom والقصّ محصور داخل الإطار،
واحتواء النافذة بعد الاستقرار يُقاس. المركز
والتكبير اللوغاريتمي ينعمان (smoothstep) عبر كل
تبديل تركيز خلال الانتقال، والتبديلات والمكوث
والمسار وذروة السرعة والحصر وتغطية التعليقات
وسرعتها تُقاس، وورقة PNG وخريطة SVG وفصول وبيان
تُجمَّع حتميًا وتُهشَّم. نموذج
TheAndreyZakharov/Screen-Motion-Lab مدروس منها
(Apache-2.0 per listing كما دوّنه القلم؛ المضيف
نفسه غير مضمّن ولا أي رندر MP4) — عقد فقط، لا
مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.activeregion`` يقصّ من مستطيلات نشاط،
و``film.elemzoom`` يحلّ النقرة إلى عنصر،
و``film.suggestzoom`` مقترحات تنتظر قرارًا؛ لا
شيء قبلها تابع النافذة النشطة الأعلى بترتيب
العمق مع إسقاط المصغّرة ومسك ملء الشاشة
للإطار الكامل.

- :func:`winfollow_compile` متابعة النوافذ
  وتأطيرها وقياس الكاميرا.
- :func:`winfollow_at` الكاميرا والنافذة عند زمن.
- :func:`winfollow_png_bytes` ورقة اتصال PNG.
- :func:`winfollow_svg_text` خريطة النوافذ
  والمقاطع SVG.
- :func:`winfollow_chapters_text` فصول المقاطع
  المتابَعة.
- :func:`winfollow_manifest_text` بيان النوافذ
  والمقاطع والكاميرا.
- البوابة ``winfollow_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, windows, duration_s, fps, width, height,
  max_zoom, padding_px, transition_s, captions,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف TheAndreyZakharov/Screen-Motion-Lab
وأي رندر MP4 يبقون خارجًا؛ البوابة تتابع النافذة
النشطة وتؤطّرها وتنعّم الكاميرا هنا محليًا
وتحكم عليها.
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
from .gate_report import \
    gate_coverage as _gate_coverage

CAPABILITY = "film.winfollow"

WINFOLLOW_GUARANTEES = (
    ("declared", "board named and licence Apache-2.0 "
     "(TheAndreyZakharov/Screen-Motion-Lab Apache-2.0 per "
     "listing; recorder host stays outside, no code copied)"),
    ("tracked", "windows carry id, app, label, active span, "
     "rect and z-order; unlabelled, outside, duplicate-id, "
     "out-of-order and duplicate-start windows named"),
    ("followed", "the topmost non-minimized active window "
     "drives the camera; overlapping actives are shadowed "
     "by z-order and counted, minimized windows never "
     "follow, fullscreen windows hold the full frame, "
     "gaps ease back out to the full frame"),
    ("framed", "each followed window is framed with a "
     "declared padding margin inside a source-aspect crop; "
     "fit zoom is capped by max_zoom and the crop is "
     "clamped in frame; settled containment measured"),
    ("eased", "centre and log-zoom ease (smoothstep) across "
     "each focus switch over the transition; switches, "
     "dwell, travel, peak speed and clamp measured"),
    ("captioned", "caption coverage and reading speed "
     "measured"),
    ("rendered", "contact sheet, SVG map, chapters and "
     "manifest compiled deterministically and hashed; "
     "tampered blocks"),
)
WINFOLLOW_STATUSES = ("completed", "failed")
WINFOLLOW_MAX_WINDOWS = 65536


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


def _parse_windows(windows, duration, width, height,
                   max_zoom, padding):
    if not isinstance(windows, (list, tuple)):
        raise ValueError("windows must be a list")
    if len(windows) > WINFOLLOW_MAX_WINDOWS:
        raise ValueError("too many windows")
    parsed, seen_ids, duplicate_ids = [], set(), []
    starts, duplicate_starts, out_of_order = set(), 0, 0
    prev_start = None
    aspect = width / height
    for index, raw in enumerate(windows):
        if not isinstance(raw, dict):
            raise ValueError("window must be a dict")
        wid = str(raw.get("id")
                  or "win-%d" % (index + 1)).strip()
        if wid in seen_ids:
            duplicate_ids.append(wid)
        seen_ids.add(wid)
        start = _num(raw.get("start_s"), "start_s")
        end = _num(raw.get("end_s"), "end_s")
        if start < 0 or end <= start or end > duration:
            raise ValueError("window span invalid")
        if prev_start is not None and start < prev_start:
            out_of_order += 1
        prev_start = start
        if round(start, 6) in starts:
            duplicate_starts += 1
        starts.add(round(start, 6))
        rect = raw.get("rect")
        if not isinstance(rect, (list, tuple)) \
                or len(rect) != 4:
            raise ValueError(
                "window rect [x,y,w,h] required")
        x, y, w, h = (_num(v, "rect") for v in rect)
        if w <= 0 or h <= 0:
            raise ValueError("window rect size > 0")
        fullscreen = bool(raw.get("fullscreen"))
        if fullscreen:
            centre = [width / 2.0, height / 2.0]
            fit_zoom = 1.0
        else:
            centre = [x + w / 2.0, y + h / 2.0]
            crop_w_needed = max(
                w + 2 * padding,
                (h + 2 * padding) * aspect)
            fit_zoom = min(max_zoom, max(
                1.0, width / crop_w_needed))
        parsed.append({
            "id": wid,
            "app": str(raw.get("app") or "").strip(),
            "label": str(raw.get("label") or "").strip(),
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "rect": [round(x, 3), round(y, 3),
                     round(w, 3), round(h, 3)],
            "z": _num(raw.get("z", 0), "z"),
            "minimized": bool(raw.get("minimized")),
            "fullscreen": fullscreen,
            "inside": x >= 0 and y >= 0
            and x + w <= width and y + h <= height,
            "centre": [round(centre[0], 3),
                       round(centre[1], 3)],
            "fit_zoom": round(fit_zoom, 6)})
    return parsed, duplicate_ids, duplicate_starts, \
        out_of_order


def _segments(parsed, frames, fps, duration, width,
              height):
    """Runs of the same per-frame winner (topmost
    non-minimized active window) or gap."""
    segments, overlap_frames, shadowed = [], 0, set()
    for frame in range(frames + 1):
        t = frame / fps
        active = [p for p in parsed
                  if not p["minimized"]
                  and p["start_s"] <= t < p["end_s"]]
        if len(active) > 1:
            overlap_frames += 1
            top = max(active, key=lambda p: (
                p["z"], p["start_s"]))
            shadowed.update(p["id"] for p in active
                            if p is not top)
        else:
            top = active[0] if active else None
        wid = top["id"] if top else None
        if segments and segments[-1]["window_id"] == wid:
            segments[-1]["end_frame"] = frame
            continue
        segments.append({
            "id": "seg-%d" % (len(segments) + 1),
            "window_id": wid,
            "label": top["label"] if top else "",
            "app": top["app"] if top else "",
            "start_frame": frame, "end_frame": frame,
            "start_s": round(frame / fps, 6),
            "centre": top["centre"] if top else
            [round(width / 2.0, 3),
             round(height / 2.0, 3)],
            "zoom": top["fit_zoom"] if top else 1.0,
            "fullscreen": bool(top and top["fullscreen"])})
    for seg in segments:
        seg["end_s"] = round(min(
            duration, (seg["end_frame"] + 1) / fps), 6)
        seg["dwell_s"] = round(
            seg["end_s"] - seg["start_s"], 6)
    return segments, overlap_frames, shadowed


def _captions(captions, duration):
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
    cursor_t = covered = 0.0
    for span in sorted(spans,
                       key=lambda s: s["start_s"]):
        if span["end_s"] > cursor_t:
            covered += span["end_s"] - max(
                cursor_t, span["start_s"])
            cursor_t = span["end_s"]
    fast = [s["text"][:24] for s in spans
            if s["text"] and len(s["text"].split())
            / (s["end_s"] - s["start_s"]) > 4.0]
    return spans, round(covered / duration, 6), fast


class _Camera:
    """Smoothstep centre + log-zoom across each focus
    switch; the crop stays in frame and settled
    containment of the followed window is measured."""

    def __init__(self, parsed, segments, width, height,
                 transition):
        self.by_id = {p["id"]: p for p in parsed}
        self.segments = segments
        self.width = width
        self.height = height
        self.transition = transition

    def _pose(self, seg_index, t):
        seg = self.segments[seg_index]
        centre, zoom = list(seg["centre"]), seg["zoom"]
        if self.transition <= 0 \
                or t - seg["start_s"] >= self.transition:
            return centre, zoom
        if seg_index == 0:
            prev_c = [self.width / 2.0,
                      self.height / 2.0]
            prev_z = 1.0
        else:
            prev = self.segments[seg_index - 1]
            prev_c, prev_z = list(prev["centre"]), \
                prev["zoom"]
        u = min(1.0, max(0.0, (t - seg["start_s"])
                         / self.transition))
        ease = u * u * (3 - 2 * u)
        centre = [prev_c[i]
                  + (centre[i] - prev_c[i]) * ease
                  for i in (0, 1)]
        zoom = math.exp(math.log(prev_z)
                        + (math.log(zoom)
                           - math.log(prev_z)) * ease)
        return centre, zoom

    def sample(self, frames, fps):
        width, height = self.width, self.height
        track, crop_ratios = [], []
        travel = peak_speed = 0.0
        prev_centre = None
        clamped = contained = settled = 0
        seg_index = 0
        for frame in range(frames + 1):
            t = frame / fps
            while frame > self.segments[seg_index][
                    "end_frame"]:
                seg_index += 1
            seg = self.segments[seg_index]
            centre, zoom = self._pose(seg_index, t)
            crop_w, crop_h = width / zoom, height / zoom
            left = min(max(centre[0] - crop_w / 2.0, 0.0),
                       width - crop_w)
            top = min(max(centre[1] - crop_h / 2.0, 0.0),
                      height - crop_h)
            if abs(left - (centre[0] - crop_w / 2.0)) \
                    > 0.001 \
                    or abs(top - (centre[1]
                                  - crop_h / 2.0)) \
                    > 0.001:
                clamped += 1
            crop_ratios.append(
                (crop_w * crop_h) / (width * height))
            is_settled = self.transition == 0 \
                or t - seg["start_s"] >= self.transition \
                or seg_index == 0 and frame == frames
            win = self.by_id.get(seg["window_id"]) \
                if seg["window_id"] else None
            if win is not None and is_settled:
                settled += 1
                wx, wy, ww, wh = win["rect"]
                if left <= wx + 0.5 and top <= wy + 0.5 \
                        and left + crop_w >= wx + ww - 0.5 \
                        and top + crop_h >= wy + wh - 0.5:
                    contained += 1
            if prev_centre is not None:
                step = math.hypot(
                    centre[0] - prev_centre[0],
                    centre[1] - prev_centre[1])
                travel += step
                peak_speed = max(peak_speed, step * fps)
            prev_centre = tuple(centre)
            track.append({
                "frame": frame, "t": round(t, 6),
                "zoom": round(zoom, 6),
                "centre": [round(centre[0], 3),
                           round(centre[1], 3)],
                "crop": [round(left, 3), round(top, 3),
                         round(crop_w, 3),
                         round(crop_h, 3)],
                "window_id": seg["window_id"],
                "segment_id": seg["id"]})
        return {"track": track,
                "crop_ratios": crop_ratios,
                "travel": travel,
                "peak_speed": peak_speed,
                "clamped_frames": clamped,
                "contained_frames": contained,
                "settled_frames": settled}


def winfollow_compile(title, windows, duration_s, fps=30,
                      width=1920, height=1080,
                      max_zoom=2.2, padding_px=48,
                      transition_s=0.45, captions=None):
    """Compile an active-window follow/framing track;
    structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("winfollow title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    max_zoom = _num(max_zoom, "max_zoom")
    padding = _num(padding_px, "padding_px")
    transition = _num(transition_s, "transition_s")
    if duration <= 0 or fps <= 0 or width <= 0 \
            or height <= 0:
        raise ValueError("duration/fps/width/height > 0")
    if max_zoom < 1.0 or padding < 0 or transition < 0:
        raise ValueError(
            "max_zoom >= 1, padding/transition >= 0")
    parsed, duplicate_ids, duplicate_starts, \
        out_of_order = _parse_windows(
            windows, duration, width, height,
            max_zoom, padding)
    frames = int(round(duration * fps))
    segments, overlap_frames, shadowed = _segments(
        parsed, frames, fps, duration, width, height)
    followed = [s for s in segments if s["window_id"]]
    sampled = _Camera(parsed, segments, width, height,
                      transition).sample(frames, fps)
    track = sampled["track"]
    spans, caption_coverage, fast = _captions(
        captions, duration)
    follow_time = sum(s["dwell_s"] for s in followed)
    gaps = [s["dwell_s"] for s in segments
            if not s["window_id"]]
    dwells = [s["dwell_s"] for s in followed]
    settled = sampled["settled_frames"]
    contained = sampled["contained_frames"]
    stats = {
        "windows": len(parsed),
        "segments": len(followed),
        "switches": max(0, len(followed) - 1)
        if followed else 0,
        "apps": sorted({p["app"] for p in parsed
                        if p["app"]}),
        "follow_coverage": round(
            follow_time / duration, 6),
        "gap_s": round(sum(gaps), 6),
        "longest_gap_s": round(max(gaps), 6)
        if gaps else 0.0,
        "overlap_s": round(overlap_frames / fps, 6),
        "shadowed": sorted(shadowed),
        "minimized": [p["id"] for p in parsed
                      if p["minimized"]],
        "fullscreen": [p["id"] for p in parsed
                       if p["fullscreen"]],
        "unlabelled": [p["id"] for p in parsed
                       if not p["label"]],
        "outside_windows": [p["id"] for p in parsed
                            if not p["inside"]],
        "duplicate_ids": duplicate_ids,
        "small_windows": [p["id"] for p in parsed
                          if p["rect"][2] < 320
                          or p["rect"][3] < 200],
        "rapid_switches": [s["id"] for s in followed
                           if s["dwell_s"] < 1.2],
        "duplicate_starts": duplicate_starts,
        "out_of_order": out_of_order,
        "duration_s": round(duration, 6),
        "frames": frames,
        "containment": round(contained / settled, 6)
        if settled else 1.0,
        "contained_frames": contained,
        "settled_frames": settled,
        "clamped_frames": sampled["clamped_frames"],
        "crop_area_ratio": round(
            sum(sampled["crop_ratios"])
            / len(sampled["crop_ratios"]), 6)
        if sampled["crop_ratios"] else 1.0,
        "max_zoom_used": round(max(
            (s["zoom"] for s in track), default=1.0), 6),
        "mean_zoom": round(sum(
            s["zoom"] for s in track) / len(track), 6)
        if track else 1.0,
        "mean_dwell_s": round(
            sum(dwells) / len(dwells), 6)
        if dwells else 0.0,
        "min_dwell_s": round(min(dwells), 6)
        if dwells else 0.0,
        "path_length_px": round(sampled["travel"], 3),
        "peak_speed_px_s": round(
            sampled["peak_speed"], 3),
        "caption_coverage": caption_coverage,
        "fast_captions": fast,
        "no_windows": not parsed,
        "no_followed": not followed}
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "max_zoom": max_zoom, "padding_px": padding,
        "transition_s": transition, "frames": frames,
        "windows": parsed, "segments": segments,
        "samples": track, "captions": spans,
        "stats": stats}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def winfollow_at(title, windows, duration_s, time_s,
                 **kwargs):
    """Camera/window state at ``time_s``."""
    req = winfollow_compile(title, windows,
                            duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError(
            "time %ss outside 0..%ss"
            % (t, req["duration_s"]))
    frame = int(round(t * req["fps"]))
    sample = req["samples"][min(frame, req["frames"])]
    return {"time_s": round(t, 6), "frame": frame,
            "zoom": sample["zoom"],
            "centre": sample["centre"],
            "crop": sample["crop"],
            "window_id": sample["window_id"],
            "segment_id": sample["segment_id"]}


def winfollow_chapters_text(title, windows, duration_s,
                            **kwargs):
    """One chapter line per followed segment."""
    req = winfollow_compile(title, windows,
                            duration_s, **kwargs)
    lines = [
        "%s %.3f..%.3f %s %s zoom %.2fx dwell %.2fs"
        % (s["id"], s["start_s"], s["end_s"],
           s["window_id"], s["label"] or "unlabelled",
           s["zoom"], s["dwell_s"])
        for s in req["segments"] if s["window_id"]]
    return "\n".join(lines) + ("\n" if lines else "")


def winfollow_manifest_text(title, windows, duration_s,
                            **kwargs):
    """Active-window follow manifest."""
    req = winfollow_compile(title, windows,
                            duration_s, **kwargs)
    st = req["stats"]
    lines = ["# winfollow %s %.3fs %d frames %d windows "
             "%d segments %d switches follow %.0f%% "
             "contained %.0f%% max %.2fx captions %.0f%% "
             "sha %s"
             % (req["title"], st["duration_s"],
                st["frames"], st["windows"],
                st["segments"], st["switches"],
                100 * st["follow_coverage"],
                100 * st["containment"],
                st["max_zoom_used"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for win in req["windows"]:
        lines.append(
            "window %s %.3f..%.3f %s %s rect %g,%g "
            "%gx%g z %g fit %.2fx%s%s"
            % (win["id"], win["start_s"], win["end_s"],
               win["app"] or "-",
               win["label"] or "unlabelled",
               win["rect"][0], win["rect"][1],
               win["rect"][2], win["rect"][3],
               win["z"], win["fit_zoom"],
               " minimized" if win["minimized"] else "",
               " fullscreen" if win["fullscreen"]
               else ""))
    for seg in req["segments"]:
        lines.append(
            "segment %s %.3f..%.3f %s zoom %.2fx "
            "dwell %.2fs"
            % (seg["id"], seg["start_s"], seg["end_s"],
               seg["window_id"] or "gap", seg["zoom"],
               seg["dwell_s"]))
    lines.append(
        "camera path %.0fpx peak %.0fpx/s clamped %df "
        "overlap %.2fs shadowed %s gap %.2fs"
        % (st["path_length_px"], st["peak_speed_px_s"],
           st["clamped_frames"], st["overlap_s"],
           ",".join(st["shadowed"]) or "-", st["gap_s"]))
    return "\n".join(lines) + "\n"


_PALETTE_RGB = [(95, 209, 201), (232, 179, 75),
                (150, 190, 255), (232, 140, 200),
                (160, 230, 140), (255, 160, 120)]
_PALETTE_HEX = ["#5fd1c9", "#e8b34b", "#96beff",
                "#e88cc8", "#a0e68c", "#ffa078"]


def winfollow_png_bytes(title, windows, duration_s,
                        **kwargs):
    """Contact sheet: windows, follow segments, camera."""
    from PIL import Image, ImageDraw
    req = winfollow_compile(title, windows,
                            duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "winfollow %s: %.1fs %d windows %d "
              "segments %d switches follow %.0f%%"
              % (req["title"], st["duration_s"],
                 st["windows"], st["segments"],
                 st["switches"],
                 100 * st["follow_coverage"]),
              fill=(240, 240, 245))
    sx, sy = 920.0 / req["width"], 360.0 / req["height"]
    draw.rectangle([90, 60, 1010, 420],
                   fill=(38, 44, 66),
                   outline=(90, 100, 130))
    colours = {}
    for i, win in enumerate(req["windows"]):
        colour = _PALETTE_RGB[i % len(_PALETTE_RGB)]
        colours[win["id"]] = colour
        x, y, w, h = win["rect"]
        draw.rectangle([90 + x * sx, 60 + y * sy,
                        90 + (x + w) * sx,
                        60 + (y + h) * sy],
                       outline=colour, width=2)
        draw.text((90 + x * sx + 6, 60 + y * sy + 5),
                  "%s %s" % (win["id"], win["label"]),
                  fill=colour)
    path = [(90 + s["centre"][0] * sx,
             60 + s["centre"][1] * sy)
            for s in req["samples"][::5]]
    if len(path) > 1:
        draw.line(path, fill=(240, 240, 245), width=2)
    for sample in req["samples"][::30]:
        left, top, w, h = sample["crop"]
        draw.rectangle([90 + left * sx, 60 + top * sy,
                        90 + (left + w) * sx,
                        60 + (top + h) * sy],
                       outline=(120, 130, 160), width=1)
    total = max(st["duration_s"], 1e-9)
    for seg in req["segments"]:
        x0 = 90 + seg["start_s"] / total * 920
        x1 = 90 + seg["end_s"] / total * 920
        colour = colours.get(seg["window_id"],
                             (90, 90, 105))
        draw.rectangle([x0, 440, x1, 472], fill=colour)
        if seg["window_id"]:
            draw.text((x0 + 4, 447), seg["window_id"],
                      fill=(20, 20, 28))
    lines = [
        "contained %.0f%% captions %.0f%% max %.2fx "
        "mean %.2fx dwell mean %.2fs min %.2fs"
        % (100 * st["containment"],
           100 * st["caption_coverage"],
           st["max_zoom_used"], st["mean_zoom"],
           st["mean_dwell_s"], st["min_dwell_s"]),
        "overlap %.2fs shadowed %s minimized %s gap "
        "%.2fs clamped %df"
        % (st["overlap_s"],
           ",".join(st["shadowed"]) or "-",
           ",".join(st["minimized"]) or "-",
           st["gap_s"], st["clamped_frames"]),
        "coloured rects = windows, white = camera "
        "centre, strip = followed segments",
        "winfollow sha %s" % req["sha256"][:16]]
    y = 500
    for line in lines:
        draw.text((90, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def winfollow_svg_text(title, windows, duration_s,
                       **kwargs):
    """Windows/segments/camera as SVG."""
    req = winfollow_compile(title, windows,
                            duration_s, **kwargs)
    st = req["stats"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="560">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>',
             '<rect x="40" y="40" width="880" '
             'height="360" fill="#262c42"/>']
    sx, sy = 880.0 / req["width"], 360.0 / req["height"]
    colours = {}
    for i, win in enumerate(req["windows"]):
        colour = _PALETTE_HEX[i % len(_PALETTE_HEX)]
        colours[win["id"]] = colour
        x, y, w, h = win["rect"]
        parts.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" '
            'height="%.1f" fill="none" stroke="%s" '
            'stroke-width="2"/>'
            % (40 + x * sx, 40 + y * sy, w * sx, h * sy,
               colour))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="%s" '
            'font-size="12">%s %s</text>'
            % (40 + x * sx + 6, 40 + y * sy + 16,
               colour, win["id"], win["label"]))
    points = " ".join(
        "%.1f,%.1f" % (40 + s["centre"][0] * sx,
                       40 + s["centre"][1] * sy)
        for s in req["samples"][::5])
    parts.append(
        '<polyline points="%s" fill="none" '
        'stroke="#f0f0f5" stroke-width="2"/>' % points)
    total = max(st["duration_s"], 1e-9)
    for seg in req["segments"]:
        x = 40 + seg["start_s"] / total * 880
        w = (seg["end_s"] - seg["start_s"]) / total * 880
        parts.append(
            '<rect x="%.1f" y="430" width="%.1f" '
            'height="26" fill="%s"/>'
            % (x, w, colours.get(seg["window_id"],
                                 "#5a5a69")))
    parts.append(
        '<text x="40" y="520" fill="#b4b4c3" '
        'font-size="13">winfollow %s: %.1fs, %d '
        'windows, %d segments, %d switches, follow '
        '%.0f%%, contained %.0f%%, captions %.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["windows"], st["segments"],
           st["switches"], 100 * st["follow_coverage"],
           100 * st["containment"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "max_zoom": d.get("max_zoom", 2.2),
            "padding_px": d.get("padding_px", 48),
            "transition_s": d.get("transition_s", 0.45),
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
        add("winfollow-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "apache-2.0":
        add("winfollow-licence", "error",
            "licence %r is not Apache-2.0"
            % (d.get("licence"),),
            "declare Apache-2.0 (Screen-Motion-Lab per "
            "listing); host stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = winfollow_compile(
            d.get("title"), d.get("windows"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("winfollow-invalid-input", "error", str(exc),
            "declare windows the compiler can hold",
            "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"windows": st["windows"],
                 "segments": st["segments"],
                 "switches": st["switches"],
                 "follow_coverage":
                     st["follow_coverage"],
                 "duration_s": st["duration_s"],
                 "frames": st["frames"],
                 "sha256": proof["sha256"]}
        if st["no_windows"]:
            add("winfollow-no-windows", "error",
                "no windows declared",
                "declare the active-window log",
                "tracked")
        elif st["no_followed"]:
            add("winfollow-no-followed", "error",
                "no window ever followed "
                "(all minimized?)",
                "declare a non-minimized active window",
                "followed")
        if st["duplicate_ids"]:
            add("winfollow-duplicate-id", "error",
                "duplicate window id(s) %s"
                % (st["duplicate_ids"],),
                "one id per window", "tracked")
        if st["outside_windows"]:
            add("winfollow-window-outside", "error",
                "window(s) %s outside the frame"
                % (st["outside_windows"],),
                "keep window rects in frame", "tracked")
        if st["settled_frames"] \
                and st["containment"] < 0.9:
            add("winfollow-containment", "error",
                "active window inside crop only %.0f%% "
                "of settled frames"
                % (100 * st["containment"]),
                "raise max_zoom or shrink padding",
                "framed")
        if st["caption_coverage"] < 0.5:
            add("winfollow-caption-coverage", "error",
                "captions cover only %.0f%%"
                % (100 * st["caption_coverage"]),
                "caption at least half the clip",
                "captioned")
        if st["unlabelled"]:
            add("winfollow-unlabelled", "warning",
                "unlabelled window(s) %s"
                % (st["unlabelled"],),
                "label every window", "tracked")
        if st["overlap_s"] > 0:
            add("winfollow-overlap", "warning",
                "active windows overlap %.2fs; "
                "shadowed %s"
                % (st["overlap_s"], st["shadowed"]),
                "one active window at a time",
                "followed")
        if st["minimized"]:
            add("winfollow-minimized", "warning",
                "minimized window(s) %s never follow"
                % (st["minimized"],),
                "drop minimized spans or restore them",
                "followed")
        if st["rapid_switches"]:
            add("winfollow-rapid-switch", "warning",
                "segment(s) %s dwell under 1.2s"
                % (st["rapid_switches"],),
                "hold each window long enough to read",
                "eased")
        if st["small_windows"]:
            add("winfollow-small-window", "warning",
                "small window(s) %s under 320x200"
                % (st["small_windows"],),
                "frame small windows tighter or enlarge",
                "framed")
        if proof["max_zoom"] > 2.8:
            add("winfollow-excessive-zoom", "warning",
                "declared max_zoom reaches %.2fx"
                % proof["max_zoom"],
                "crop is very tight; pull back",
                "framed")
        if st["peak_speed_px_s"] > 2400:
            add("winfollow-fast-camera", "warning",
                "camera peak %.0fpx/s"
                % st["peak_speed_px_s"],
                "lengthen the transition", "eased")
        if st["clamped_frames"]:
            add("winfollow-clamped-centre", "warning",
                "crop clamped off window centre on %d "
                "frame(s)" % st["clamped_frames"],
                "keep windows in from the edges",
                "framed")
        if st["fast_captions"]:
            add("winfollow-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["longest_gap_s"] > 4.0:
            add("winfollow-idle-gap", "warning",
                "longest no-window gap %.2fs"
                % st["longest_gap_s"],
                "declare the active window or trim",
                "captioned")
        if st["out_of_order"]:
            add("winfollow-out-of-order", "warning",
                "%d window(s) out of start order"
                % st["out_of_order"],
                "sort the window list", "tracked")
        if st["duplicate_starts"]:
            add("winfollow-duplicate-start", "warning",
                "%d duplicate window start(s)"
                % st["duplicate_starts"],
                "one focus switch per time", "tracked")
        if complete:
            if rendered != proof:
                add("winfollow-rendered-mismatch",
                    "error",
                    "rendered track differs from "
                    "winfollow_compile output",
                    "ship winfollow_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in WINFOLLOW_STATUSES:
        add("winfollow-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("winfollow-output-failed", "error",
            "winfollow marked failed",
            "recompile the track; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "winfollow", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError(
            "winfollow bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "windows": d.get("windows"),
           "duration_s": d.get("duration_s")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def winfollow_plan(d):
    """Plan the active-window follow gate. ``d`` is
    {"board": {"name"}, "licence": "Apache-2.0",
    "title", "windows", "duration_s", "fps", "width",
    "height", "max_zoom", "padding_px",
    "transition_s", "captions",
    "rendered": <winfollow_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("winfollow", _normalise,
                      _evaluate, d)


def winfollow_check(plan):
    """Validate a :func:`winfollow_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("winfollow", "a", _evaluate,
                       winfollow_coverage, plan)


def winfollow_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(winfollow_check,
                        winfollow_text, plan)


def winfollow_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("winfollow",
                      winfollow_check, plan)


def winfollow_coverage():
    """The seven active-window follow guarantees, all
    enforced, plus honest pipeline coverage: this
    module follows the topmost active window, frames
    it with padding, eases focus switches, clamps
    the crop and compiles chapters/manifest itself;
    the Screen-Motion-Lab recorder host that
    inspired the shape and any MP4 render stay
    outside."""
    return _gate_coverage(WINFOLLOW_GUARANTEES, [
        ("declared", "covered",
         "board, Apache-2.0 licence"),
        ("tracked", "covered", "window log declared"),
        ("followed", "covered",
         "topmost active, minimized skipped"),
        ("framed", "covered",
         "padding margin, fit zoom, clamped crop"),
        ("eased", "covered",
         "smoothstep focus switches"),
        ("captioned", "covered",
         "coverage, reading speed"),
        ("rendered", "covered",
         "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    windows, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما
    هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "winfollow needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("windows") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "winfollow needs rendered, or "
                "title+windows+duration_s")
        bundle["rendered"] = winfollow_compile(
            bundle["title"], bundle["windows"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = winfollow_report(
        winfollow_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة متابعة النافذة النشطة: النوافذ "
        "معلنة بمعرّف وتطبيق وعنوان وامتداد نشاط "
        "ومستطيل وترتيب عمق، والأعلى غير المصغّرة "
        "تقود الكاميرا والمتداخلات تُظلَّل "
        "والمصغّرة لا تُتابَع وملء الشاشة يمسك "
        "الإطار الكامل والفجوات تعود إليه، وكل "
        "نافذة مؤطَّرة بحشوة داخل قصّ بنسبة "
        "المصدر وتكبير ملاءمة محصور والمركز "
        "والتكبير ينعمان عبر تبديلات التركيز، "
        "والمقاطع والمكوث والاحتواء وتغطية "
        "التعليقات تُقاس، وورقة PNG وخريطة SVG "
        "وفصول وبيان قبل الشحن",
        "board{name}, licence, title, windows, "
        "duration_s, fps?, width?, height?, "
        "max_zoom?, padding_px?, transition_s?, "
        "captions?, rendered? | "
        "title+windows+duration_s, accepted?"),
}
