"""بوابة تحرير مشروع التسجيل الشاشي (film.openscreen).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``openscreen`` في القلم الحي: مقاطع مصدر
تُقصّ وتُسرَّع/تُبطَّأ في خط مخرجات واحد بدقة
الإطار، وقصّ كل مقطع داخل مصدره وحشوة خلفية
ونصف قطر زوايا يُقاسان ضد إطار المخرجات وتشوه
النسبة يُسمّى، ومناطق تكبير تُخفَّف دخولًا
وخروجًا بمقياس ومركز مستوفَين لكل إطار والقصّ
الفعّال يُحصر داخل القصّ الأساسي، وعيّنات مؤشر
تُملَّس ويُقاس سفرها قبل/بعد، وتغطية التعليقات
وسرعة قراءتها تُقاسان، وورقة PNG وخط SVG زمني
وفصول ffmetadata وبيان مونتاج تُجمَّع حتميًا
وتُهشَّم.
فكرة مضيف openscreen مدروسة منها (رخصة MIT كما
دوّنها القلم؛ المضيف نفسه غير مضمّن ولا أي رندر
MP4) — عقد فقط، لا مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.autokast`` أحداث مؤشر خام إلى كاميرا
ملساء وبقعة ضوء، و``film.demoreel`` مقاطع
مسجّلة بعلامات وتنبيهات وتكبير مفتاحي،
و``film.aidemo`` إعادة تشغيل خطوات ستوري بورد؛
لا شيء قبلها جمّع مشروع تحرير كاملًا بقصّ
وحشوة/زوايا خلفية ومناطق تكبير مخففة وعيّنات
مؤشر مملّسة لكل مقطع.

- :func:`openscreen_compile` تجميع المشروع وقياسه.
- :func:`openscreen_at` حالة التحرير عند زمن.
- :func:`openscreen_png_bytes` ورقة اتصال PNG.
- :func:`openscreen_svg_text` خط زمني SVG.
- :func:`openscreen_chapters_text` فصول ffmetadata.
- :func:`openscreen_manifest_text` بيان المونتاج.
- البوابة ``openscreen_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, clips, width, height, fps, padding,
  corner_radius, background, cursor_smoothing,
  rendered, status, accepted} بست ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف openscreen وأي رندر MP4 يبقون
خارجًا؛ البوابة تجمّع المقاطع المعلنة هنا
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

CAPABILITY = "film.openscreen"

OPENSCREEN_GUARANTEES = (
    ("declared", "project declared; licence MIT "
     "(openscreen host stays outside, "
     "no code copied)"),
    ("trimmed", "source clips trim and speed-ramp "
     "into one output timeline frame-accurately; "
     "source span and trimmed time measured"),
    ("framed", "crop inside the source, background "
     "padding and corner radius measured against "
     "the output frame; aspect distortion named"),
    ("zoomed", "zoom regions ease in/out with scale "
     "and centre interpolated per frame; effective "
     "crop clamped inside the base crop"),
    ("cursor", "cursor samples smoothed with travel "
     "before/after measured; outside samples block, "
     "unlabelled zooms named"),
    ("rendered", "contact sheet, SVG timeline, "
     "chapters and edit manifest compiled "
     "deterministically and hashed; tampered blocks"),
)
OPENSCREEN_STATUSES = ("completed", "failed")
OPENSCREEN_MAX_CLIPS = 64
OPENSCREEN_MAX_FRAMES = 10800


def _num(value, what):
    if isinstance(value, bool) \
            or not isinstance(value, (int, float)):
        raise ValueError(
            "%s must be a finite number" % what)
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(
            "%s must be a finite number" % what)
    return number


def _zoom_state(clip, local_t):
    """Interpolated zoom scale/centre/effective crop."""
    crop = clip["crop"]
    base_cx = crop["x"] + crop["w"] / 2.0
    base_cy = crop["y"] + crop["h"] / 2.0
    best = None
    for region in clip["zoom_regions"]:
        if not region["start"] <= local_t < region["end"]:
            continue
        dur = region["end"] - region["start"]
        ease = min(0.4, dur / 2.0)
        if ease <= 0:
            factor = 1.0
        elif local_t < region["start"] + ease:
            u = (local_t - region["start"]) / ease
            factor = u * u * (3.0 - 2.0 * u)
        elif local_t > region["end"] - ease:
            u = (region["end"] - local_t) / ease
            factor = u * u * (3.0 - 2.0 * u)
        else:
            factor = 1.0
        scale = 1.0 + (region["scale"] - 1.0) * factor
        if best is None or scale > best[0]:
            best = (scale, factor, region)
    if best is None:
        scale, factor, region = 1.0, 0.0, None
        cx, cy = base_cx, base_cy
    else:
        scale, factor, region = best
        cx = base_cx + factor * (region["cx"] - base_cx)
        cy = base_cy + factor * (region["cy"] - base_cy)
    ew, eh = crop["w"] / scale, crop["h"] / scale
    ex = min(max(cx - ew / 2.0, crop["x"]),
             crop["x"] + crop["w"] - ew)
    ey = min(max(cy - eh / 2.0, crop["y"]),
             crop["y"] + crop["h"] - eh)
    return {"scale": round(scale, 6),
            "factor": round(factor, 6),
            "cx": round(cx, 6), "cy": round(cy, 6),
            "label": region["label"] if region else "",
            "effective_crop": {
                "x": round(ex, 6), "y": round(ey, 6),
                "w": round(ew, 6), "h": round(eh, 6)}}


def openscreen_compile(title, clips, width=1280,
                       height=720, fps=30, padding=48,
                       corner_radius=24,
                       background="#141824",
                       cursor_smoothing=0.35):
    """Compile a screen-recording project edit.

    ``clips`` is [{id, label, source_start, source_end,
    speed, crop {x,y,w,h}, zoom_regions [{start, end,
    scale, cx, cy, label}], cursor [{t,x,y}], caption}]
    with crop/cursor normalised 0..1 and zoom/cursor
    times in clip-local output seconds. Trims tile the
    output frame-accurately; zoom scale/centre ease
    per frame with the effective crop clamped inside
    the base crop; background padding, corner radius,
    aspect distortion, cursor smoothing travel and
    caption coverage are measured. Structural
    problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("openscreen title required")
    width = _num(width, "width")
    height = _num(height, "height")
    fps = _num(fps, "fps")
    padding = _num(padding, "padding")
    radius = _num(corner_radius, "corner_radius")
    smoothing = _num(cursor_smoothing,
                     "cursor_smoothing")
    if width <= 0 or height <= 0 or fps <= 0:
        raise ValueError("frame/fps invalid")
    if padding < 0 or 2 * padding >= min(width, height):
        raise ValueError("padding invalid")
    content_w = width - 2 * padding
    content_h = height - 2 * padding
    if radius < 0 or radius > min(content_w,
                                  content_h) / 2.0:
        raise ValueError("corner_radius invalid")
    if not 0.0 < smoothing <= 1.0:
        raise ValueError("cursor_smoothing 0..1")
    bg = str(background or "").strip().lower()
    if len(bg) != 7 or bg[0] != "#":
        raise ValueError("background must be #rrggbb")
    try:
        rgb = tuple(int(bg[i:i + 2], 16)
                    for i in (1, 3, 5))
    except ValueError:
        raise ValueError("background must be #rrggbb")
    luminance = round(
        (0.2126 * rgb[0] + 0.7152 * rgb[1]
         + 0.0722 * rgb[2]) / 255.0, 6)
    if not isinstance(clips, (list, tuple)) or not (
            1 <= len(clips) <= OPENSCREEN_MAX_CLIPS):
        raise ValueError(
            "clips 1..%d" % OPENSCREEN_MAX_CLIPS)
    parsed = []
    out_cursor = 0.0
    for pos, raw in enumerate(clips):
        if not isinstance(raw, dict):
            raise ValueError("clip %d must be a dict" % pos)
        start = _num(raw.get("source_start"),
                     "source_start")
        end = _num(raw.get("source_end"), "source_end")
        speed = _num(raw.get("speed", 1.0), "speed")
        if start < 0 or end <= start or speed <= 0:
            raise ValueError("clip %d trim invalid" % pos)
        duration = (end - start) / speed
        crop_raw = raw.get("crop") or {}
        if not isinstance(crop_raw, dict):
            raise ValueError("clip %d crop dict" % pos)
        crop = {k: _num(crop_raw.get(k, d), "crop " + k)
                for k, d in (("x", 0.0), ("y", 0.0),
                             ("w", 1.0), ("h", 1.0))}
        if crop["w"] <= 0 or crop["h"] <= 0:
            raise ValueError("clip %d crop empty" % pos)
        crop_inside = bool(
            crop["x"] >= 0 and crop["y"] >= 0
            and crop["x"] + crop["w"] <= 1.0 + 1e-9
            and crop["y"] + crop["h"] <= 1.0 + 1e-9)
        zooms = []
        for zpos, zraw in enumerate(
                raw.get("zoom_regions") or []):
            if not isinstance(zraw, dict):
                raise ValueError("zoom must be a dict")
            zstart = _num(zraw.get("start"), "zoom start")
            zend = _num(zraw.get("end"), "zoom end")
            zscale = _num(zraw.get("scale", 1.5),
                          "zoom scale")
            zcx = _num(zraw.get("cx", 0.5), "zoom cx")
            zcy = _num(zraw.get("cy", 0.5), "zoom cy")
            if zend <= zstart or zscale < 1.0:
                raise ValueError("zoom %d invalid" % zpos)
            zooms.append({
                "index": zpos,
                "start": round(zstart, 6),
                "end": round(zend, 6),
                "scale": zscale, "cx": zcx, "cy": zcy,
                "label": str(zraw.get("label")
                             or "").strip(),
                "inside": bool(
                    0.0 <= zstart and zend <= duration
                    + 1e-9
                    and crop["x"] <= zcx
                    <= crop["x"] + crop["w"]
                    and crop["y"] <= zcy
                    <= crop["y"] + crop["h"])})
        cursor = []
        sx = sy = None
        for cpos, craw in enumerate(raw.get("cursor")
                                    or []):
            if not isinstance(craw, dict):
                raise ValueError("cursor must be a dict")
            ct = _num(craw.get("t"), "cursor t")
            cx = _num(craw.get("x", 0.5), "cursor x")
            cy = _num(craw.get("y", 0.5), "cursor y")
            if sx is None:
                sx, sy = cx, cy
            else:
                sx += smoothing * (cx - sx)
                sy += smoothing * (cy - sy)
            cursor.append({
                "index": cpos, "t": round(ct, 6),
                "x": cx, "y": cy,
                "smooth_x": round(sx, 6),
                "smooth_y": round(sy, 6),
                "inside": bool(
                    0.0 <= ct <= duration + 1e-9
                    and 0.0 <= cx <= 1.0
                    and 0.0 <= cy <= 1.0)})
        frames = int(round(duration * fps))
        parsed.append({
            "index": pos,
            "id": str(raw.get("id")
                      or "clip-%d" % (pos + 1)).strip(),
            "label": str(raw.get("label")
                         or "").strip(),
            "source_start": round(start, 6),
            "source_end": round(end, 6),
            "speed": speed,
            "duration_s": round(duration, 6),
            "output_start_s": round(out_cursor, 6),
            "output_end_s": round(out_cursor + duration,
                                  6),
            "frames": frames,
            "crop": {k: round(v, 6)
                     for k, v in crop.items()},
            "crop_inside": crop_inside,
            "crop_area_fraction": round(
                crop["w"] * crop["h"], 6),
            "aspect_distortion": round(abs(
                (crop["w"] * width)
                / (crop["h"] * height)
                / (width / height) - 1.0), 6),
            "zoom_regions": zooms,
            "cursor": cursor,
            "caption": str(raw.get("caption")
                           or "").strip()})
        out_cursor += duration
    total = out_cursor
    frames_total = int(round(total * fps))
    if frames_total > OPENSCREEN_MAX_FRAMES:
        raise ValueError("openscreen longer than %d frames"
                         % OPENSCREEN_MAX_FRAMES)
    path = []
    for frame in range(frames_total):
        t = frame / fps
        clip = next(
            (c for c in parsed
             if c["output_start_s"] <= t
             < c["output_end_s"]), parsed[-1])
        local = min(t - clip["output_start_s"],
                    clip["duration_s"] - 1e-9)
        state = _zoom_state(clip, local)
        path.append({
            "frame": frame, "t": round(t, 6),
            "clip": clip["id"],
            "source_t": round(
                clip["source_start"]
                + local * clip["speed"], 6),
            "scale": state["scale"],
            "cx": state["cx"], "cy": state["cy"],
            "label": state["label"],
            "effective_crop": state["effective_crop"]})
    zoom_union = 0.0
    overlaps, unlabelled, zoom_outside = [], [], []
    for clip in parsed:
        spans = sorted(
            (clip["output_start_s"] + z["start"],
             clip["output_start_s"] + z["end"])
            for z in clip["zoom_regions"])
        cur_end = None
        for span_start, span_end in spans:
            if cur_end is None or span_start >= cur_end:
                zoom_union += span_end - span_start
                cur_end = span_end
            elif span_end > cur_end:
                zoom_union += span_end - cur_end
                cur_end = span_end
        regions = clip["zoom_regions"]
        for i in range(len(regions)):
            if not regions[i]["label"]:
                unlabelled.append(
                    "%s#%d" % (clip["id"], i))
            if not regions[i]["inside"]:
                zoom_outside.append(
                    "%s#%d" % (clip["id"], i))
            for j in range(i + 1, len(regions)):
                if (regions[i]["start"] < regions[j]["end"]
                        and regions[j]["start"]
                        < regions[i]["end"]):
                    overlaps.append(
                        "%s#%d/%d" % (clip["id"], i, j))
    raw_travel = smooth_travel = max_jump = 0.0
    cursor_outside = []
    for clip in parsed:
        prev = None
        for point in clip["cursor"]:
            if not point["inside"]:
                cursor_outside.append(
                    "%s#%d" % (clip["id"],
                               point["index"]))
            if prev is not None:
                jump = math.hypot(
                    (point["x"] - prev["x"]) * width,
                    (point["y"] - prev["y"]) * height)
                raw_travel += jump
                max_jump = max(max_jump, jump)
                smooth_travel += math.hypot(
                    (point["smooth_x"]
                     - prev["smooth_x"]) * width,
                    (point["smooth_y"]
                     - prev["smooth_y"]) * height)
            prev = point
    captioned = sum(c["duration_s"] for c in parsed
                    if c["caption"])
    fast_captions = [
        c["id"] for c in parsed if c["caption"]
        and len(c["caption"].split())
        / max(c["duration_s"], 1e-9) > 4.0]
    out = {
        "title": title, "width": width,
        "height": height, "fps": fps,
        "padding": padding, "corner_radius": radius,
        "background": bg,
        "background_luminance": luminance,
        "cursor_smoothing": smoothing,
        "content_rect": {
            "x": padding, "y": padding,
            "w": content_w, "h": content_h,
            "corner_radius": radius},
        "clips": parsed, "zoom_path": path,
        "stats": {
            "clips": len(parsed),
            "zoom_regions": sum(
                len(c["zoom_regions"]) for c in parsed),
            "cursor_samples": sum(
                len(c["cursor"]) for c in parsed),
            "frames": frames_total,
            "duration_s": round(total, 6),
            "source_used_s": round(sum(
                c["source_end"] - c["source_start"]
                for c in parsed), 6),
            "max_scale": max(
                (p["scale"] for p in path), default=1.0),
            "zoom_coverage": round(
                zoom_union / total, 6) if total else 0.0,
            "caption_coverage": round(
                captioned / total, 6) if total else 0.0,
            "padding_area_fraction": round(
                1.0 - content_w * content_h
                / (width * height), 6),
            "aspect_distortion_max": max(
                c["aspect_distortion"] for c in parsed),
            "cursor_raw_travel_px": round(raw_travel, 3),
            "cursor_smooth_travel_px": round(
                smooth_travel, 3),
            "cursor_travel_reduction": round(
                1.0 - smooth_travel / raw_travel, 6)
            if raw_travel else 0.0,
            "max_cursor_jump_px": round(max_jump, 3),
            "crop_outside": [c["id"] for c in parsed
                             if not c["crop_inside"]],
            "zoom_outside": zoom_outside,
            "cursor_outside": cursor_outside,
            "unlabelled_zooms": unlabelled,
            "overlapping_zooms": overlaps,
            "uncaptioned_clips": [
                c["id"] for c in parsed
                if not c["caption"]],
            "fast_captions": fast_captions,
            "heavy_padding": bool(
                padding > 0.12 * min(width, height)),
            "sharp_corners": bool(radius < 8)}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def openscreen_at(title, clips, time_s, width=1280,
                  height=720, fps=30, padding=48,
                  corner_radius=24,
                  background="#141824",
                  cursor_smoothing=0.35):
    """Edit state at output ``time_s``: clip, source
    time, interpolated zoom/effective crop, content
    rect and smoothed cursor. Out-of-range raises."""
    req = openscreen_compile(
        title, clips, width, height, fps, padding,
        corner_radius, background, cursor_smoothing)
    t = _num(time_s, "project time")
    total = req["stats"]["duration_s"]
    if t < 0 or t >= total:
        raise ValueError(
            "time %ss outside project 0..%ss"
            % (t, total))
    clip = next(
        c for c in req["clips"]
        if c["output_start_s"] <= t < c["output_end_s"])
    local = t - clip["output_start_s"]
    state = _zoom_state(clip, local)
    cursor = None
    points = clip["cursor"]
    if points:
        if local <= points[0]["t"]:
            cursor = {"x": points[0]["smooth_x"],
                      "y": points[0]["smooth_y"]}
        elif local >= points[-1]["t"]:
            cursor = {"x": points[-1]["smooth_x"],
                      "y": points[-1]["smooth_y"]}
        else:
            for a, b in zip(points, points[1:]):
                if a["t"] <= local < b["t"]:
                    u = ((local - a["t"])
                         / max(b["t"] - a["t"], 1e-9))
                    cursor = {
                        "x": round(a["smooth_x"] + u * (
                            b["smooth_x"]
                            - a["smooth_x"]), 6),
                        "y": round(a["smooth_y"] + u * (
                            b["smooth_y"]
                            - a["smooth_y"]), 6)}
                    break
    return {
        "time_s": round(t, 6),
        "frame": int(round(t * fps)),
        "clip": clip["id"], "label": clip["label"],
        "local_s": round(local, 6),
        "source_t": round(
            clip["source_start"]
            + local * clip["speed"], 6),
        "scale": state["scale"],
        "cx": state["cx"], "cy": state["cy"],
        "zoom_label": state["label"],
        "effective_crop": state["effective_crop"],
        "content_rect": req["content_rect"],
        "background": req["background"],
        "cursor": cursor,
        "caption": clip["caption"]}


def openscreen_chapters_text(title, clips, width=1280,
                             height=720, fps=30,
                             padding=48, corner_radius=24,
                             background="#141824",
                             cursor_smoothing=0.35):
    """ffmetadata chapters from labelled zooms."""
    req = openscreen_compile(
        title, clips, width, height, fps, padding,
        corner_radius, background, cursor_smoothing)
    lines = [";FFMETADATA1", "title=%s" % req["title"]]
    for clip in req["clips"]:
        for region in clip["zoom_regions"]:
            if not region["label"]:
                continue
            lines += [
                "[CHAPTER]", "TIMEBASE=1/1000",
                "START=%d" % int(round(
                    (clip["output_start_s"]
                     + region["start"]) * 1000)),
                "END=%d" % int(round(
                    (clip["output_start_s"]
                     + region["end"]) * 1000)),
                "title=%s" % region["label"]]
    return "\n".join(lines) + "\n"


def openscreen_manifest_text(title, clips, width=1280,
                             height=720, fps=30,
                             padding=48, corner_radius=24,
                             background="#141824",
                             cursor_smoothing=0.35):
    """Edit manifest: trim/crop/pad per clip, zoom
    regions, and one effective-crop line per second."""
    req = openscreen_compile(
        title, clips, width, height, fps, padding,
        corner_radius, background, cursor_smoothing)
    rect = req["content_rect"]
    lines = ["# openscreen %s %gx%g @%g fps, %.3fs, "
             "pad %g radius %g bg %s sha %s"
             % (req["title"], req["width"], req["height"],
                req["fps"], req["stats"]["duration_s"],
                req["padding"], req["corner_radius"],
                req["background"], req["sha256"][:16])]
    for clip in req["clips"]:
        crop = clip["crop"]
        lines.append(
            "clip %s trim %.3f..%.3f speed %.2f "
            "out %.3f..%.3f crop x=%d y=%d w=%d h=%d "
            "pad x=%g y=%g w=%g h=%g radius %g"
            % (clip["id"], clip["source_start"],
               clip["source_end"], clip["speed"],
               clip["output_start_s"],
               clip["output_end_s"],
               round(crop["x"] * width),
               round(crop["y"] * height),
               round(crop["w"] * width),
               round(crop["h"] * height),
               rect["x"], rect["y"], rect["w"],
               rect["h"], rect["corner_radius"]))
        for region in clip["zoom_regions"]:
            lines.append(
                "zoom %s %.3f..%.3f scale %.2f "
                "centre %.3f,%.3f %s"
                % (clip["id"],
                   clip["output_start_s"]
                   + region["start"],
                   clip["output_start_s"]
                   + region["end"], region["scale"],
                   region["cx"], region["cy"],
                   region["label"] or "-"))
    step = max(1, int(round(fps)))
    for point in req["zoom_path"][::step]:
        crop = point["effective_crop"]
        lines.append(
            "t %.3f clip %s source %.3f crop x=%d y=%d "
            "w=%d h=%d scale %.3f"
            % (point["t"], point["clip"],
               point["source_t"],
               round(crop["x"] * width),
               round(crop["y"] * height),
               round(crop["w"] * width),
               round(crop["h"] * height),
               point["scale"]))
    return "\n".join(lines) + "\n"


def openscreen_png_bytes(title, clips, width=1280,
                         height=720, fps=30, padding=48,
                         corner_radius=24,
                         background="#141824",
                         cursor_smoothing=0.35):
    """Contact sheet: one framed card per clip."""
    from PIL import Image, ImageDraw
    req = openscreen_compile(
        title, clips, width, height, fps, padding,
        corner_radius, background, cursor_smoothing)
    bg_rgb = tuple(int(req["background"][i:i + 2], 16)
                   for i in (1, 3, 5))
    cols = min(3, len(req["clips"]))
    rows = (len(req["clips"]) + cols - 1) // cols
    cell_w, cell_h = 360, 250
    img = Image.new("RGB", (cols * cell_w + 20,
                            rows * cell_h + 130),
                    (24, 24, 32))
    draw = ImageDraw.Draw(img)
    fills = [(95, 143, 209), (232, 95, 95),
             (127, 201, 127), (232, 179, 75),
             (209, 127, 191), (95, 209, 201)]
    for pos, clip in enumerate(req["clips"]):
        ox = 10 + (pos % cols) * cell_w
        oy = 10 + (pos // cols) * cell_h
        colour = fills[pos % len(fills)]
        draw.rectangle([ox, oy, ox + cell_w - 12,
                        oy + cell_h - 42],
                       fill=bg_rgb, outline=colour,
                       width=2)
        draw.text((ox + 12, oy + 10),
                  "%s %.1f..%.1fs %s" % (
                      clip["id"],
                      clip["output_start_s"],
                      clip["output_end_s"],
                      clip["label"] or "-"),
                  fill=(240, 240, 245))
        pad_px = req["padding"] / width * (cell_w - 60)
        inner = [ox + 30 + pad_px, oy + 40 + pad_px,
                 ox + cell_w - 42 - pad_px,
                 oy + 150 - pad_px]
        draw.rounded_rectangle(
            inner, radius=max(
                2, req["corner_radius"] / width
                * (cell_w - 60)),
            fill=(38, 44, 66), outline=colour, width=2)
        iw = inner[2] - inner[0]
        ih = inner[3] - inner[1]
        crop = clip["crop"]
        draw.rectangle(
            [inner[0] + crop["x"] * iw,
             inner[1] + crop["y"] * ih,
             inner[0] + (crop["x"] + crop["w"]) * iw,
             inner[1] + (crop["y"] + crop["h"]) * ih],
            outline=(180, 180, 195), width=1)
        mid = clip["duration_s"] / 2.0
        if clip["zoom_regions"]:
            region = clip["zoom_regions"][0]
            mid = (region["start"] + region["end"]) / 2.0
        state = _zoom_state(clip, mid)
        eff = state["effective_crop"]
        draw.rectangle(
            [inner[0] + eff["x"] * iw,
             inner[1] + eff["y"] * ih,
             inner[0] + (eff["x"] + eff["w"]) * iw,
             inner[1] + (eff["y"] + eff["h"]) * ih],
            outline=(232, 179, 75), width=2)
        pts = [(inner[0] + p["smooth_x"] * iw,
                inner[1] + p["smooth_y"] * ih)
               for p in clip["cursor"]]
        if len(pts) > 1:
            draw.line(pts, fill=colour, width=2)
        for px, py in pts:
            draw.ellipse([px - 4, py - 4, px + 4, py + 4],
                         fill=colour)
        draw.text((ox + 12, oy + 160),
                  "zoom %.2fx %s  crop %.0f%%" % (
                      state["scale"],
                      state["label"] or "-",
                      100 * clip["crop_area_fraction"]),
                  fill=(180, 240, 200))
        draw.text((ox + 12, oy + cell_h - 34),
                  clip["caption"][:48],
                  fill=(180, 180, 195))
    st = req["stats"]
    lines = [
        "openscreen %s: %d clips, %.1fs, %d frames @%g"
        % (req["title"], st["clips"], st["duration_s"],
           st["frames"], req["fps"]),
        "zooms %d  max scale %.2fx  zoom cover %.0f%%  "
        "pad %.0f%% radius %g"
        % (st["zoom_regions"], st["max_scale"],
           100 * st["zoom_coverage"],
           100 * st["padding_area_fraction"],
           req["corner_radius"]),
        "cursor %.0f->%.0fpx (-%.0f%%)  captions %.0f%%"
        % (st["cursor_raw_travel_px"],
           st["cursor_smooth_travel_px"],
           100 * st["cursor_travel_reduction"],
           100 * st["caption_coverage"]),
        "openscreen sha %s" % req["sha256"][:16]]
    y = rows * cell_h + 18
    for line in lines:
        draw.text((30, y), line[:110],
                  fill=(180, 180, 195))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def openscreen_svg_text(title, clips, width=1280,
                        height=720, fps=30, padding=48,
                        corner_radius=24,
                        background="#141824",
                        cursor_smoothing=0.35):
    """Clip/zoom timeline as SVG."""
    req = openscreen_compile(
        title, clips, width, height, fps, padding,
        corner_radius, background, cursor_smoothing)
    total = max(req["stats"]["duration_s"], 1e-9)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="900" height="420">',
             '<rect width="100%%" height="100%%" '
             'fill="#181820"/>']
    fills = ["#5f8fd1", "#e85f5f", "#7fc97f",
             "#e8b34b", "#d17fbf", "#5fd1c9"]
    for pos, clip in enumerate(req["clips"]):
        y = 40 + pos * 64
        x = 20 + clip["output_start_s"] / total * 860
        w = clip["duration_s"] / total * 860
        parts.append(
            '<rect x="%.1f" y="%d" width="%.1f" '
            'height="34" rx="8" fill="#262c42" '
            'stroke="%s" stroke-width="2"/>'
            % (x, y, w, fills[pos % len(fills)]))
        parts.append(
            '<text x="%.1f" y="%d" fill="#f0f0f5" '
            'font-size="13">%s %s</text>'
            % (x + 8, y + 21, clip["id"],
               clip["label"] or ""))
        for region in clip["zoom_regions"]:
            zx = 20 + (clip["output_start_s"]
                       + region["start"]) / total * 860
            zw = (region["end"]
                  - region["start"]) / total * 860
            parts.append(
                '<rect x="%.1f" y="%d" width="%.1f" '
                'height="14" fill="#e8b34b"/>'
                % (zx, y + 40, zw))
            parts.append(
                '<text x="%.1f" y="%d" fill="#e8b34b" '
                'font-size="12">%s %.1fx</text>'
                % (zx, y + 68, region["label"] or "zoom",
                   region["scale"]))
    st = req["stats"]
    parts.append(
        '<text x="10" y="400" fill="#b4b4c3" '
        'font-size="13">openscreen %s: %d clips, %.1fs, '
        '%d zooms, max scale %.2fx, pad %g radius %g'
        '</text>'
        % (req["title"], st["clips"], st["duration_s"],
           st["zoom_regions"], st["max_scale"],
           req["padding"], req["corner_radius"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"width": d.get("width", 1280),
            "height": d.get("height", 720),
            "fps": d.get("fps", 30),
            "padding": d.get("padding", 48),
            "corner_radius": d.get("corner_radius", 24),
            "background": d.get("background", "#141824"),
            "cursor_smoothing": d.get(
                "cursor_smoothing", 0.35)}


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
        add("openscreen-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("openscreen-licence", "error",
            "licence %r is not MIT"
            % (d.get("licence"),),
            "declare MIT; the openscreen host "
            "stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = openscreen_compile(
            d.get("title"), d.get("clips"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("openscreen-invalid-input", "error", str(exc),
            "declare clips the project can hold",
            "trimmed")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"clips": st["clips"],
                 "frames": st["frames"],
                 "duration_s": st["duration_s"],
                 "zoom_regions": st["zoom_regions"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["crop_outside"], "openscreen-crop-outside",
             "error",
             "crop outside source: %s"
             % (st["crop_outside"],),
             "keep crop inside 0..1", "framed"),
            (st["zoom_outside"], "openscreen-zoom-outside",
             "error",
             "zoom region/centre outside: %s"
             % (st["zoom_outside"],),
             "keep zooms inside clip and crop",
             "zoomed"),
            (st["cursor_outside"],
             "openscreen-cursor-outside", "error",
             "cursor sample(s) outside: %s"
             % (st["cursor_outside"],),
             "keep cursor inside clip and frame",
             "cursor"),
            (st["zoom_regions"] == 0,
             "openscreen-no-zooms", "error",
             "project has no zoom regions",
             "zoom what the viewer must see", "zoomed"),
            (st["caption_coverage"] < 0.5,
             "openscreen-caption-coverage", "error",
             "captions cover only %.0f%% of the edit"
             % (100 * st["caption_coverage"],),
             "caption at least half the edit", "cursor"),
            (st["unlabelled_zooms"],
             "openscreen-unlabelled-zoom", "warning",
             "zoom(s) with no label: %s"
             % (st["unlabelled_zooms"],),
             "label every zoom for chapters", "zoomed"),
            (st["overlapping_zooms"],
             "openscreen-overlapping-zooms", "warning",
             "overlapping zoom(s): %s"
             % (st["overlapping_zooms"],),
             "sequence zooms; do not stack them",
             "zoomed"),
            (st["cursor_samples"] == 0,
             "openscreen-no-cursor", "warning",
             "no cursor samples to smooth",
             "record the cursor path", "cursor"),
            (st["heavy_padding"],
             "openscreen-heavy-padding", "warning",
             "padding eats %.0f%% of the frame"
             % (100 * st["padding_area_fraction"],),
             "shrink padding; show the screen", "framed"),
            (st["sharp_corners"],
             "openscreen-sharp-corners", "warning",
             "corner radius under 8px",
             "round the framed screen", "framed"),
            (st["aspect_distortion_max"] > 0.10,
             "openscreen-aspect-distortion", "warning",
             "crop aspect distorts by %.0f%%"
             % (100 * st["aspect_distortion_max"],),
             "match crop aspect to the frame", "framed"),
            (st["fast_captions"],
             "openscreen-fast-caption", "warning",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed", "cursor"),
        ]
        for hit, code, severity, message, hint, guar \
                in checks:
            if hit:
                add(code, severity, message, hint, guar)
        if complete:
            if rendered != proof:
                add("openscreen-rendered-mismatch",
                    "error",
                    "rendered edit differs from "
                    "openscreen_compile output",
                    "ship openscreen_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in OPENSCREEN_STATUSES:
        add("openscreen-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("openscreen-output-failed", "error",
            "openscreen marked failed",
            "recompile the edit; do not ship",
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
                "code": "openscreen-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "openscreen-accept-unknown-code",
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
        raise ValueError("openscreen bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "clips": d.get("clips")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def openscreen_plan(d):
    """Plan the project-edit gate. ``d`` is
    {"board": {"name"}, "licence": "MIT", "title",
    "clips", "width", "height", "fps", "padding",
    "corner_radius", "background", "cursor_smoothing",
    "rendered": <openscreen_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("openscreen", _normalise,
                      _evaluate, d)


def openscreen_check(plan):
    """Validate an :func:`openscreen_plan` dict; findings
    are re-derived, never trusted from the plan."""
    return _gate_check("openscreen", "an", _evaluate,
                       openscreen_coverage, plan)


def openscreen_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(openscreen_check,
                        openscreen_text, plan)


def openscreen_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("openscreen", openscreen_check,
                      plan)


def openscreen_coverage():
    """The six project-edit guarantees, all enforced,
    plus honest pipeline coverage: the Pen compiles
    trims, crops, eased zooms, padding/radius, cursor
    smoothing, chapters and the edit manifest itself;
    the openscreen host that inspired the shape and
    any MP4 render stay outside."""
    return {"total": len(OPENSCREEN_GUARANTEES),
            "enforced": len(OPENSCREEN_GUARANTEES),
            "guarantees": [g[0]
                           for g in OPENSCREEN_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "board, MIT licence"},
                {"stage": "trimmed", "status": "covered",
                 "note": "trims tile output"},
                {"stage": "framed", "status": "covered",
                 "note": "crop/pad/radius measured"},
                {"stage": "zoomed", "status": "covered",
                 "note": "eased zoom interpolation"},
                {"stage": "cursor", "status": "covered",
                 "note": "smoothing travel measured"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, clips}
    فيُجمَّع المشروع هنا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "openscreen needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or not bundle.get("clips"):
            raise ValueError(
                "openscreen needs rendered, or "
                "title+clips")
        bundle["rendered"] = openscreen_compile(
            bundle["title"], bundle["clips"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = openscreen_report(openscreen_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تحرير مشروع التسجيل الشاشي: مقاطع "
        "مصدر تُقصّ وتُسرَّع في خط مخرجات بدقة "
        "الإطار، وقصّ داخل المصدر وحشوة خلفية "
        "ونصف قطر زوايا يُقاسان وتشوه النسبة "
        "يُسمّى، ومناطق تكبير مخففة بمقياس ومركز "
        "مستوفَين لكل إطار وقصّها الفعّال يُحصر "
        "داخل القصّ الأساسي، وعيّنات مؤشر مملّسة "
        "سفرها يُقاس قبل/بعد، وتغطية التعليقات "
        "وسرعة قراءتها تُقاسان، وورقة PNG وخط "
        "SVG زمني وفصول ffmetadata وبيان مونتاج "
        "قبل الشحن",
        "board{name}, licence, title, clips, width?, "
        "height?, fps?, padding?, corner_radius?, "
        "background?, cursor_smoothing?, rendered? | "
        "title+clips, accepted?"),
}
