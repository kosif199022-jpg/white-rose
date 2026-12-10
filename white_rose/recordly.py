"""بوابة إطار مشروع التسجيل (film.recordly).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``recordly`` في القلم الحي: مشاهد تُبلَّط في
خط مخرجات واحد بدقة الإطار داخل لوحة بحشوة خلفية
ونصف قطر زوايا ومستطيل محتوى مقيس، وكاميرا ويب
صورة-داخل-صورة بزاوية أو موضع وحجم وشكل تُجمَّع
إلى مستطيلات بكسل وسفرها بين المشاهد يُقاس
وحركتها تُخفَّف عبر انتقال، ومستطيل تركيز لكل
مشهد يُقاس ضد تراكب الكاميرا فتُحسب نسبة حجب
التركيز ومنطقة أمان التعليق (الشريط السفلي من
المحتوى)، وتغطية التعليقات وسرعة قراءتها
وتشوه نسبة التصدير تُقاس، وورقة PNG وخط SVG
زمني وفصول ffmetadata وبيان إطارات تُجمَّع
حتميًا وتُهشَّم.
فكرة مضيف Recordly مدروسة منها (عقد فقط كما
دوّنها القلم؛ المضيف نفسه غير مضمّن ورخصته
للتحقق، ولا أي تسجيل أو رندر MP4) — عقد فقط،
لا مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.autokast`` أحداث مؤشر خام إلى كاميرا
ملساء وبقعة ضوء، و``film.demoreel`` مقاطع
مسجّلة بعلامات وتنبيهات وتكبير مفتاحي،
و``film.aidemo`` إعادة تشغيل خطوات ستوري بورد،
و``film.openscreen`` تحرير مقاطع بقصّ وحشوة/زوايا
ومناطق تكبير مخففة وعيّنات مؤشر؛ لا شيء قبلها
جمّع إطار مشروع بمشاهد وكاميرا ويب PiP تتنقل
وتُخفَّف بين المشاهد وحجبها للتركيز ومنطقة
أمان التعليق مقيسًا لكل مشهد وإطار.

- :func:`recordly_compile` تجميع إطار المشروع وقياسه.
- :func:`recordly_at` حالة الإطار عند زمن.
- :func:`recordly_png_bytes` ورقة اتصال PNG.
- :func:`recordly_svg_text` خط زمني SVG.
- :func:`recordly_chapters_text` فصول ffmetadata.
- :func:`recordly_manifest_text` بيان الإطارات.
- البوابة ``recordly_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, scenes, width, height, fps, padding,
  corner_radius, background, webcam_margin,
  transition_s, rendered, status, accepted} بست
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف Recordly وأي تسجيل أو رندر MP4
يبقون خارجًا؛ البوابة تجمّع المشاهد المعلنة هنا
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

CAPABILITY = "film.recordly"

RECORDLY_GUARANTEES = (
    ("declared", "project declared; licence "
     "contract-only (Recordly host stays outside, "
     "no code copied, licence to verify)"),
    ("framed", "canvas, background padding, corner "
     "radius and content rect measured; export "
     "aspect distortion named per scene"),
    ("webcam", "webcam PiP corner/position, size and "
     "shape compiled to pixel rects; travel between "
     "scenes measured, moves ease over a transition"),
    ("focus", "focus rect per scene measured against "
     "the webcam overlay; occlusion of the focus "
     "rect and of the caption safe-zone computed"),
    ("captioned", "caption coverage and reading "
     "speed measured; caption safe-zone blockage "
     "named"),
    ("rendered", "contact sheet, SVG timeline, "
     "chapters and frame manifest compiled "
     "deterministically and hashed; tampered blocks"),
)
RECORDLY_STATUSES = ("completed", "failed")
RECORDLY_MAX_SCENES = 64
RECORDLY_MAX_FRAMES = 10800
RECORDLY_SHAPES = ("circle", "rounded", "rect")
RECORDLY_CORNERS = ("top-left", "top-right",
                    "bottom-left", "bottom-right")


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


def _overlap(a, b):
    """Shared area of two {x,y,w,h} pixel rects."""
    span_x = min(a["x"] + a["w"], b["x"] + b["w"]) \
        - max(a["x"], b["x"])
    span_y = min(a["y"] + a["h"], b["y"] + b["h"]) \
        - max(a["y"], b["y"])
    return max(0.0, span_x) * max(0.0, span_y)


def _webcam_state(scenes, index, local_t):
    """PiP rect part-way through a scene: at the
    opening it eases from the previous scene's rect
    across the scene transition; returns (rect,
    eased factor), or (None, 0) with no visible PiP."""
    scene = scenes[index]
    rect = scene["webcam_rect"]
    if rect is None:
        return None, 0.0
    transition = scene["transition_s"]
    if index == 0 or transition <= 0 \
            or local_t >= transition:
        return dict(rect), 1.0
    prev = scenes[index - 1]["webcam_rect"]
    if prev is None:
        return dict(rect), 1.0
    u = local_t / transition
    factor = u * u * (3.0 - 2.0 * u)
    eased = {k: round(prev[k] + factor * (rect[k] - prev[k]), 3)
             for k in ("x", "y", "w", "h")}
    return eased, round(factor, 6)


def recordly_compile(title, scenes, width=1920,
                     height=1080, fps=30, padding=64,
                     corner_radius=32,
                     background="#10141f",
                     webcam_margin=24,
                     transition_s=0.6):
    """Compile one project-frame layout from scenes.

    Each scene is {id, label, duration_s, focus
    {x,y,w,h} normalised inside the content rect,
    webcam {corner or x/y, size_frac, shape, visible},
    caption, source_aspect, transition_s}. Scenes tile
    the output frame-accurately; the content rect sits
    inside the background padding, webcam PiPs become
    pixel rects, and webcam occlusion of every focus
    rect and of the caption safe-zone (the content's
    bottom band), PiP travel between scenes, caption
    coverage and export aspect distortion are all
    measured. Structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("recordly title required")
    width = _num(width, "width")
    height = _num(height, "height")
    fps = _num(fps, "fps")
    padding = _num(padding, "padding")
    radius = _num(corner_radius, "corner_radius")
    margin = _num(webcam_margin, "webcam_margin")
    transition = _num(transition_s, "transition_s")
    if width <= 0 or height <= 0 or fps <= 0:
        raise ValueError("frame/fps invalid")
    if padding < 0 or 2 * padding >= min(width, height):
        raise ValueError("padding invalid")
    content_w = width - 2 * padding
    content_h = height - 2 * padding
    if radius < 0 or radius > min(content_w,
                                  content_h) / 2.0:
        raise ValueError("corner_radius invalid")
    if margin < 0 or margin >= min(content_w,
                                   content_h) / 2.0:
        raise ValueError("webcam_margin invalid")
    if not 0.0 <= transition <= 2.0:
        raise ValueError("transition_s 0..2")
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
    if not isinstance(scenes, (list, tuple)) or not (
            1 <= len(scenes) <= RECORDLY_MAX_SCENES):
        raise ValueError(
            "scenes 1..%d" % RECORDLY_MAX_SCENES)
    caption_zone = {
        "x": padding,
        "y": round(padding + 0.88 * content_h, 3),
        "w": content_w,
        "h": round(0.12 * content_h, 3)}
    parsed = []
    out_cursor = 0.0
    for pos, raw in enumerate(scenes):
        if not isinstance(raw, dict):
            raise ValueError("scene %d must be a dict" % pos)
        duration = _num(raw.get("duration_s"),
                        "duration_s")
        if duration <= 0:
            raise ValueError("scene %d duration invalid"
                             % pos)
        focus_raw = raw.get("focus") or {}
        if not isinstance(focus_raw, dict):
            raise ValueError("scene %d focus dict" % pos)
        focus = {k: _num(focus_raw.get(k, d), "focus " + k)
                 for k, d in (("x", 0.0), ("y", 0.0),
                              ("w", 1.0), ("h", 1.0))}
        if focus["w"] <= 0 or focus["h"] <= 0:
            raise ValueError("scene %d focus empty" % pos)
        focus_inside = bool(
            focus["x"] >= 0 and focus["y"] >= 0
            and focus["x"] + focus["w"] <= 1.0 + 1e-9
            and focus["y"] + focus["h"] <= 1.0 + 1e-9)
        focus_px = {
            "x": round(padding + focus["x"] * content_w, 3),
            "y": round(padding + focus["y"] * content_h, 3),
            "w": round(focus["w"] * content_w, 3),
            "h": round(focus["h"] * content_h, 3)}
        cam_raw = raw.get("webcam")
        cam_rect = None
        cam = None
        if cam_raw is not None:
            if not isinstance(cam_raw, dict):
                raise ValueError(
                    "scene %d webcam dict" % pos)
            shape = str(cam_raw.get("shape")
                        or "rounded").strip().lower()
            if shape not in RECORDLY_SHAPES:
                raise ValueError(
                    "scene %d webcam shape %r unknown"
                    % (pos, shape))
            size_frac = _num(
                cam_raw.get("size_frac", 0.2),
                "webcam size_frac")
            if not 0.05 <= size_frac <= 0.6:
                raise ValueError(
                    "scene %d webcam size_frac 0.05..0.6"
                    % pos)
            visible = bool(cam_raw.get("visible", True))
            cam_w = size_frac * content_w
            cam_h = cam_w if shape == "circle" \
                else cam_w * 9.0 / 16.0
            corner = str(cam_raw.get("corner")
                         or "").strip().lower()
            if corner:
                if corner not in RECORDLY_CORNERS:
                    raise ValueError(
                        "scene %d webcam corner %r unknown"
                        % (pos, corner))
                cam_x = padding + margin \
                    if corner.endswith("left") else \
                    padding + content_w - margin - cam_w
                cam_y = padding + margin \
                    if corner.startswith("top") else \
                    padding + content_h - margin - cam_h
            else:
                cam_x = padding + _num(
                    cam_raw.get("x", 0.0), "webcam x") \
                    * content_w
                cam_y = padding + _num(
                    cam_raw.get("y", 0.0), "webcam y") \
                    * content_h
            cam = {"corner": corner, "shape": shape,
                   "size_frac": size_frac,
                   "visible": visible}
            if visible:
                cam_rect = {
                    "x": round(cam_x, 3),
                    "y": round(cam_y, 3),
                    "w": round(cam_w, 3),
                    "h": round(cam_h, 3)}
        cam_inside = bool(
            cam_rect is None or (
                cam_rect["x"] >= padding - 1e-9
                and cam_rect["y"] >= padding - 1e-9
                and cam_rect["x"] + cam_rect["w"]
                <= padding + content_w + 1e-9
                and cam_rect["y"] + cam_rect["h"]
                <= padding + content_h + 1e-9))
        focus_area = max(focus_px["w"] * focus_px["h"],
                         1e-9)
        zone_area = max(caption_zone["w"]
                        * caption_zone["h"], 1e-9)
        focus_occ = _overlap(cam_rect, focus_px) \
            / focus_area if cam_rect else 0.0
        caption_occ = _overlap(
            cam_rect, caption_zone) / zone_area \
            if cam_rect else 0.0
        source_aspect = raw.get("source_aspect")
        if source_aspect is not None:
            source_aspect = _num(
                source_aspect, "source_aspect")
            if source_aspect <= 0:
                raise ValueError(
                    "scene %d source_aspect invalid" % pos)
            distortion = abs(
                (content_w / content_h) / source_aspect
                - 1.0)
        else:
            distortion = 0.0
        scene_transition = _num(
            raw.get("transition_s", transition),
            "scene transition_s")
        if not 0.0 <= scene_transition <= 2.0:
            raise ValueError(
                "scene %d transition_s 0..2" % pos)
        parsed.append({
            "index": pos,
            "id": str(raw.get("id")
                      or "scene-%d" % (pos + 1)).strip(),
            "label": str(raw.get("label")
                         or "").strip(),
            "duration_s": round(duration, 6),
            "output_start_s": round(out_cursor, 6),
            "output_end_s": round(out_cursor + duration,
                                  6),
            "frames": int(round(duration * fps)),
            "focus": {k: round(v, 6)
                      for k, v in focus.items()},
            "focus_px": focus_px,
            "focus_inside": focus_inside,
            "webcam": cam,
            "webcam_rect": cam_rect,
            "webcam_inside": cam_inside,
            "focus_occlusion": round(focus_occ, 6),
            "caption_occlusion": round(caption_occ, 6),
            "source_aspect": source_aspect,
            "aspect_distortion": round(distortion, 6),
            "transition_s": scene_transition,
            "caption": str(raw.get("caption")
                           or "").strip()})
        out_cursor += duration
    total = out_cursor
    frames_total = int(round(total * fps))
    if frames_total > RECORDLY_MAX_FRAMES:
        raise ValueError("recordly longer than %d frames"
                         % RECORDLY_MAX_FRAMES)
    travel = 0.0
    jumps = []
    for prev, scene in zip(parsed, parsed[1:]):
        a, b = prev["webcam_rect"], scene["webcam_rect"]
        if a is None or b is None:
            continue
        dist = math.hypot(
            (b["x"] + b["w"] / 2.0)
            - (a["x"] + a["w"] / 2.0),
            (b["y"] + b["h"] / 2.0)
            - (a["y"] + a["h"] / 2.0))
        scene["webcam_travel_px"] = round(dist, 3)
        travel += dist
        if dist > 0.4 * content_w \
                and scene["transition_s"] < 0.25:
            jumps.append(scene["id"])
    for scene in parsed:
        scene.setdefault("webcam_travel_px", 0.0)
    path = []
    for frame in range(frames_total):
        t = frame / fps
        index = next(
            (i for i, s in enumerate(parsed)
             if s["output_start_s"] <= t
             < s["output_end_s"]), len(parsed) - 1)
        scene = parsed[index]
        local = min(t - scene["output_start_s"],
                    scene["duration_s"] - 1e-9)
        rect, factor = _webcam_state(
            parsed, index, local)
        occ = _overlap(rect, scene["focus_px"]) \
            / max(scene["focus_px"]["w"]
                  * scene["focus_px"]["h"], 1e-9) \
            if rect else 0.0
        path.append({
            "frame": frame, "t": round(t, 6),
            "scene": scene["id"],
            "webcam_rect": rect,
            "transition_factor": factor,
            "focus_occlusion": round(occ, 6)})
    captioned = sum(s["duration_s"] for s in parsed
                    if s["caption"])
    fast_captions = [
        s["id"] for s in parsed if s["caption"]
        and len(s["caption"].split())
        / max(s["duration_s"], 1e-9) > 4.0]
    webcam_scenes = [s for s in parsed
                     if s["webcam_rect"] is not None]
    out = {
        "title": title, "width": width,
        "height": height, "fps": fps,
        "padding": padding, "corner_radius": radius,
        "background": bg,
        "background_luminance": luminance,
        "webcam_margin": margin,
        "transition_s": transition,
        "content_rect": {
            "x": padding, "y": padding,
            "w": content_w, "h": content_h,
            "corner_radius": radius},
        "caption_zone": caption_zone,
        "scenes": parsed, "layout_path": path,
        "stats": {
            "scenes": len(parsed),
            "webcam_scenes": len(webcam_scenes),
            "frames": frames_total,
            "duration_s": round(total, 6),
            "caption_coverage": round(
                captioned / total, 6) if total else 0.0,
            "padding_area_fraction": round(
                1.0 - content_w * content_h
                / (width * height), 6),
            "aspect_distortion_max": max(
                s["aspect_distortion"] for s in parsed),
            "max_focus_occlusion": max(
                s["focus_occlusion"] for s in parsed),
            "max_caption_occlusion": max(
                s["caption_occlusion"] for s in parsed),
            "webcam_travel_px": round(travel, 3),
            "focus_outside": [
                s["id"] for s in parsed
                if not s["focus_inside"]],
            "webcam_outside": [
                s["id"] for s in parsed
                if not s["webcam_inside"]],
            "webcam_occludes_focus": [
                s["id"] for s in parsed
                if s["focus_occlusion"] > 0.25],
            "webcam_occludes_some": [
                s["id"] for s in parsed
                if 0.05 < s["focus_occlusion"] <= 0.25],
            "caption_zone_blocked": [
                s["id"] for s in parsed
                if s["caption_occlusion"] > 0.5],
            "unlabelled_scenes": [
                s["id"] for s in parsed if not s["label"]],
            "fast_captions": fast_captions,
            "webcam_jumps": jumps,
            "no_webcam": not webcam_scenes,
            "heavy_padding": bool(
                padding > 0.12 * min(width, height)),
            "sharp_corners": bool(radius < 8)}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def recordly_at(title, scenes, time_s, width=1920,
                height=1080, fps=30, padding=64,
                corner_radius=32,
                background="#10141f",
                webcam_margin=24, transition_s=0.6):
    """Layout at output ``time_s``: scene, focus rect,
    the PiP rect eased from the previous scene during
    the opening transition, and occlusion at that
    instant. Out-of-range raises."""
    req = recordly_compile(
        title, scenes, width, height, fps, padding,
        corner_radius, background, webcam_margin,
        transition_s)
    t = _num(time_s, "project time")
    total = req["stats"]["duration_s"]
    if t < 0 or t >= total:
        raise ValueError(
            "time %ss outside project 0..%ss"
            % (t, total))
    index = next(
        i for i, s in enumerate(req["scenes"])
        if s["output_start_s"] <= t < s["output_end_s"])
    scene = req["scenes"][index]
    local = t - scene["output_start_s"]
    rect, factor = _webcam_state(
        req["scenes"], index, local)
    focus_area = max(scene["focus_px"]["w"]
                     * scene["focus_px"]["h"], 1e-9)
    zone = req["caption_zone"]
    zone_area = max(zone["w"] * zone["h"], 1e-9)
    return {
        "time_s": round(t, 6),
        "frame": int(round(t * fps)),
        "scene": scene["id"], "label": scene["label"],
        "local_s": round(local, 6),
        "content_rect": req["content_rect"],
        "caption_zone": zone,
        "focus_rect": scene["focus_px"],
        "webcam_rect": rect,
        "webcam_shape": scene["webcam"]["shape"]
        if scene["webcam"] else None,
        "transition_factor": factor,
        "focus_occlusion": round(
            _overlap(rect, scene["focus_px"])
            / focus_area, 6) if rect else 0.0,
        "caption_occlusion": round(
            _overlap(rect, zone) / zone_area, 6)
        if rect else 0.0,
        "background": req["background"],
        "caption": scene["caption"]}


def recordly_chapters_text(title, scenes, width=1920,
                           height=1080, fps=30,
                           padding=64, corner_radius=32,
                           background="#10141f",
                           webcam_margin=24,
                           transition_s=0.6):
    """ffmetadata chapters from labelled scenes."""
    req = recordly_compile(
        title, scenes, width, height, fps, padding,
        corner_radius, background, webcam_margin,
        transition_s)
    lines = [";FFMETADATA1", "title=%s" % req["title"]]
    for scene in req["scenes"]:
        if not scene["label"]:
            continue
        lines += [
            "[CHAPTER]", "TIMEBASE=1/1000",
            "START=%d" % int(round(
                scene["output_start_s"] * 1000)),
            "END=%d" % int(round(
                scene["output_end_s"] * 1000)),
            "title=%s" % scene["label"]]
    return "\n".join(lines) + "\n"


def recordly_manifest_text(title, scenes, width=1920,
                           height=1080, fps=30,
                           padding=64, corner_radius=32,
                           background="#10141f",
                           webcam_margin=24,
                           transition_s=0.6):
    """Frame manifest: content/caption rects, per
    scene focus/webcam rects and occlusion, and one
    webcam line per second."""
    req = recordly_compile(
        title, scenes, width, height, fps, padding,
        corner_radius, background, webcam_margin,
        transition_s)
    rect = req["content_rect"]
    zone = req["caption_zone"]
    lines = ["# recordly %s %gx%g @%g fps, %.3fs, "
             "pad %g radius %g bg %s sha %s"
             % (req["title"], req["width"], req["height"],
                req["fps"], req["stats"]["duration_s"],
                req["padding"], req["corner_radius"],
                req["background"], req["sha256"][:16]),
             "content x=%g y=%g w=%g h=%g radius %g"
             % (rect["x"], rect["y"], rect["w"],
                rect["h"], rect["corner_radius"]),
             "caption-zone x=%g y=%g w=%g h=%g"
             % (zone["x"], zone["y"], zone["w"],
                zone["h"])]
    for scene in req["scenes"]:
        focus = scene["focus_px"]
        cam = scene["webcam_rect"]
        cam_text = "webcam none" if cam is None else (
            "webcam %s x=%g y=%g w=%g h=%g"
            % (scene["webcam"]["shape"], cam["x"],
               cam["y"], cam["w"], cam["h"]))
        lines.append(
            "scene %s %.3f..%.3f focus x=%g y=%g "
            "w=%g h=%g %s occl %.1f%% caption %.1f%%"
            % (scene["id"], scene["output_start_s"],
               scene["output_end_s"], focus["x"],
               focus["y"], focus["w"], focus["h"],
               cam_text,
               100 * scene["focus_occlusion"],
               100 * scene["caption_occlusion"]))
    step = max(1, int(round(fps)))
    for point in req["layout_path"][::step]:
        cam = point["webcam_rect"]
        cam_text = "webcam none" if cam is None else (
            "webcam x=%g y=%g" % (cam["x"], cam["y"]))
        lines.append(
            "t %.3f scene %s %s occl %.1f%%"
            % (point["t"], point["scene"], cam_text,
               100 * point["focus_occlusion"]))
    return "\n".join(lines) + "\n"


def recordly_png_bytes(title, scenes, width=1920,
                       height=1080, fps=30, padding=64,
                       corner_radius=32,
                       background="#10141f",
                       webcam_margin=24,
                       transition_s=0.6):
    """Contact sheet: one framed card per scene, with
    content/caption/focus rects and the PiP shape."""
    from PIL import Image, ImageDraw
    req = recordly_compile(
        title, scenes, width, height, fps, padding,
        corner_radius, background, webcam_margin,
        transition_s)
    bg_rgb = tuple(int(req["background"][i:i + 2], 16)
                   for i in (1, 3, 5))
    cols = min(3, len(req["scenes"]))
    rows = (len(req["scenes"]) + cols - 1) // cols
    cell_w, cell_h = 360, 250
    img = Image.new("RGB", (cols * cell_w + 20,
                            rows * cell_h + 130),
                    (24, 24, 32))
    draw = ImageDraw.Draw(img)
    fills = [(95, 143, 209), (232, 95, 95),
             (127, 201, 127), (232, 179, 75),
             (209, 127, 191), (95, 209, 201)]
    sx = (cell_w - 60) / width
    sy = 110.0 / height
    for pos, scene in enumerate(req["scenes"]):
        ox = 10 + (pos % cols) * cell_w
        oy = 10 + (pos // cols) * cell_h
        colour = fills[pos % len(fills)]
        draw.rectangle([ox, oy, ox + cell_w - 12,
                        oy + cell_h - 42],
                       fill=bg_rgb, outline=colour,
                       width=2)
        draw.text((ox + 12, oy + 10),
                  "%s %.1f..%.1fs %s" % (
                      scene["id"],
                      scene["output_start_s"],
                      scene["output_end_s"],
                      scene["label"] or "-"),
                  fill=(240, 240, 245))
        base_x, base_y = ox + 30, oy + 40

        def px(rect):
            return [base_x + rect["x"] * sx,
                    base_y + rect["y"] * sy,
                    base_x + (rect["x"] + rect["w"]) * sx,
                    base_y + (rect["y"] + rect["h"]) * sy]

        draw.rounded_rectangle(
            px(req["content_rect"]), radius=max(
                2, req["corner_radius"] * sx),
            fill=(38, 44, 66), outline=colour, width=2)
        draw.rectangle(px(req["caption_zone"]),
                       fill=(52, 58, 40))
        draw.rectangle(px(scene["focus_px"]),
                       outline=(232, 179, 75), width=2)
        cam = scene["webcam_rect"]
        if cam is not None:
            shape = scene["webcam"]["shape"]
            if shape == "circle":
                draw.ellipse(px(cam), fill=colour,
                             outline=(240, 240, 245),
                             width=2)
            elif shape == "rounded":
                draw.rounded_rectangle(
                    px(cam), radius=8, fill=colour,
                    outline=(240, 240, 245), width=2)
            else:
                draw.rectangle(px(cam), fill=colour,
                               outline=(240, 240, 245),
                               width=2)
        draw.text((ox + 12, oy + 160),
                  "focus occl %.0f%%  caption occl %.0f%%"
                  % (100 * scene["focus_occlusion"],
                     100 * scene["caption_occlusion"]),
                  fill=(180, 240, 200))
        draw.text((ox + 12, oy + cell_h - 34),
                  scene["caption"][:48],
                  fill=(180, 180, 195))
    st = req["stats"]
    lines = [
        "recordly %s: %d scenes, %.1fs, %d frames @%g"
        % (req["title"], st["scenes"], st["duration_s"],
           st["frames"], req["fps"]),
        "webcam %d scenes  travel %.0fpx  max focus "
        "occl %.0f%%  pad %.0f%% radius %g"
        % (st["webcam_scenes"], st["webcam_travel_px"],
           100 * st["max_focus_occlusion"],
           100 * st["padding_area_fraction"],
           req["corner_radius"]),
        "caption zone occl %.0f%%  captions %.0f%%"
        % (100 * st["max_caption_occlusion"],
           100 * st["caption_coverage"]),
        "recordly sha %s" % req["sha256"][:16]]
    y = rows * cell_h + 18
    for line in lines:
        draw.text((30, y), line[:110],
                  fill=(180, 180, 195))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def recordly_svg_text(title, scenes, width=1920,
                      height=1080, fps=30, padding=64,
                      corner_radius=32,
                      background="#10141f",
                      webcam_margin=24,
                      transition_s=0.6):
    """Scene/webcam timeline as SVG."""
    req = recordly_compile(
        title, scenes, width, height, fps, padding,
        corner_radius, background, webcam_margin,
        transition_s)
    total = max(req["stats"]["duration_s"], 1e-9)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="900" height="420">',
             '<rect width="100%%" height="100%%" '
             'fill="#181820"/>']
    fills = ["#5f8fd1", "#e85f5f", "#7fc97f",
             "#e8b34b", "#d17fbf", "#5fd1c9"]
    for pos, scene in enumerate(req["scenes"]):
        y = 40 + pos * 64
        x = 20 + scene["output_start_s"] / total * 860
        w = scene["duration_s"] / total * 860
        parts.append(
            '<rect x="%.1f" y="%d" width="%.1f" '
            'height="34" rx="8" fill="#262c42" '
            'stroke="%s" stroke-width="2"/>'
            % (x, y, w, fills[pos % len(fills)]))
        parts.append(
            '<text x="%.1f" y="%d" fill="#f0f0f5" '
            'font-size="13">%s %s</text>'
            % (x + 8, y + 21, scene["id"],
               scene["label"] or ""))
        cam = scene["webcam_rect"]
        cam_text = "no webcam" if cam is None else (
            "webcam %s %s occl %.0f%%"
            % (scene["webcam"]["shape"],
               scene["webcam"]["corner"] or "placed",
               100 * scene["focus_occlusion"]))
        parts.append(
            '<text x="%.1f" y="%d" fill="#e8b34b" '
            'font-size="12">%s</text>'
            % (x, y + 54, cam_text))
    st = req["stats"]
    parts.append(
        '<text x="10" y="400" fill="#b4b4c3" '
        'font-size="13">recordly %s: %d scenes, %.1fs, '
        'webcam travel %.0fpx, max focus occl %.0f%%, '
        'pad %g radius %g</text>'
        % (req["title"], st["scenes"], st["duration_s"],
           st["webcam_travel_px"],
           100 * st["max_focus_occlusion"],
           req["padding"], req["corner_radius"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "fps": d.get("fps", 30),
            "padding": d.get("padding", 64),
            "corner_radius": d.get("corner_radius", 32),
            "background": d.get("background", "#10141f"),
            "webcam_margin": d.get("webcam_margin", 24),
            "transition_s": d.get("transition_s", 0.6)}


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
        add("recordly-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("recordly-licence", "error",
            "licence %r is not contract-only"
            % (d.get("licence"),),
            "declare contract-only; the Recordly host "
            "stays outside until its licence is verified")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = recordly_compile(
            d.get("title"), d.get("scenes"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("recordly-invalid-input", "error", str(exc),
            "declare scenes the frame can hold",
            "framed")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"scenes": st["scenes"],
                 "frames": st["frames"],
                 "duration_s": st["duration_s"],
                 "webcam_scenes": st["webcam_scenes"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["focus_outside"],
             "recordly-focus-outside", "error",
             "focus rect outside content: %s"
             % (st["focus_outside"],),
             "keep focus inside 0..1", "focus"),
            (st["webcam_outside"],
             "recordly-webcam-outside", "error",
             "webcam rect outside content: %s"
             % (st["webcam_outside"],),
             "keep the PiP inside the content rect",
             "webcam"),
            (st["webcam_occludes_focus"],
             "recordly-webcam-occludes-focus", "error",
             "webcam covers over 25%% of the focus "
             "rect: %s"
             % (st["webcam_occludes_focus"],),
             "move or shrink the webcam PiP", "focus"),
            (st["caption_zone_blocked"],
             "recordly-caption-zone-blocked", "error",
             "webcam covers over 50%% of the caption "
             "safe-zone: %s"
             % (st["caption_zone_blocked"],),
             "lift the webcam out of the caption band",
             "captioned"),
            (st["caption_coverage"] < 0.5,
             "recordly-caption-coverage", "error",
             "captions cover only %.0f%% of the project"
             % (100 * st["caption_coverage"],),
             "caption at least half the project",
             "captioned"),
            (st["unlabelled_scenes"],
             "recordly-unlabelled-scene", "warning",
             "scene(s) with no label: %s"
             % (st["unlabelled_scenes"],),
             "label every scene for chapters",
             "framed"),
            (st["webcam_occludes_some"],
             "recordly-webcam-occludes-some", "warning",
             "webcam covers over 5%% of the focus "
             "rect: %s"
             % (st["webcam_occludes_some"],),
             "nudge the PiP off the focus rect",
             "focus"),
            (st["no_webcam"],
             "recordly-no-webcam", "warning",
             "no visible webcam in any scene",
             "show the presenter or drop the PiP",
             "webcam"),
            (st["heavy_padding"],
             "recordly-heavy-padding", "warning",
             "padding eats %.0f%% of the frame"
             % (100 * st["padding_area_fraction"],),
             "shrink padding; show the content",
             "framed"),
            (st["sharp_corners"],
             "recordly-sharp-corners", "warning",
             "corner radius under 8px",
             "round the framed content", "framed"),
            (st["aspect_distortion_max"] > 0.10,
             "recordly-aspect-distortion", "warning",
             "export aspect distorts by %.0f%%"
             % (100 * st["aspect_distortion_max"],),
             "match the canvas to the source aspect",
             "framed"),
            (st["fast_captions"],
             "recordly-fast-caption", "warning",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "captioned"),
            (st["webcam_jumps"],
             "recordly-webcam-jump", "warning",
             "webcam jumps far with no transition: %s"
             % (st["webcam_jumps"],),
             "ease the PiP move over a transition",
             "webcam"),
        ]
        for hit, code, severity, message, hint, guar \
                in checks:
            if hit:
                add(code, severity, message, hint, guar)
        if complete:
            if rendered != proof:
                add("recordly-rendered-mismatch",
                    "error",
                    "rendered layout differs from "
                    "recordly_compile output",
                    "ship recordly_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in RECORDLY_STATUSES:
        add("recordly-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("recordly-output-failed", "error",
            "recordly marked failed",
            "recompile the layout; do not ship",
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
                "code": "recordly-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "recordly-accept-unknown-code",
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
        raise ValueError("recordly bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "scenes": d.get("scenes")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def recordly_plan(d):
    """Plan the project-frame gate. ``d`` is
    {"board": {"name"}, "licence": "contract-only",
    "title", "scenes", "width", "height", "fps",
    "padding", "corner_radius", "background",
    "webcam_margin", "transition_s",
    "rendered": <recordly_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("recordly", _normalise,
                      _evaluate, d)


def recordly_check(plan):
    """Validate a :func:`recordly_plan` dict; findings
    are re-derived, never trusted from the plan."""
    return _gate_check("recordly", "a", _evaluate,
                       recordly_coverage, plan)


def recordly_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(recordly_check,
                        recordly_text, plan)


def recordly_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("recordly", recordly_check,
                      plan)


def recordly_coverage():
    """The six project-frame guarantees, all enforced,
    plus honest pipeline coverage: this module compiles
    canvas/padding/content rect, webcam PiP rects and
    travel, focus and caption-zone occlusion,
    chapters and the frame manifest itself; the
    Recordly host that inspired the shape and any
    recording or MP4 render stay outside."""
    return {"total": len(RECORDLY_GUARANTEES),
            "enforced": len(RECORDLY_GUARANTEES),
            "guarantees": [g[0]
                           for g in RECORDLY_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "board, contract-only licence"},
                {"stage": "framed", "status": "covered",
                 "note": "canvas/pad/content measured"},
                {"stage": "webcam", "status": "covered",
                 "note": "PiP rects, travel, easing"},
                {"stage": "focus", "status": "covered",
                 "note": "focus occlusion measured"},
                {"stage": "captioned", "status": "covered",
                 "note": "safe-zone blockage measured"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, scenes}
    فيُجمَّع الإطار هنا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "recordly needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or not bundle.get("scenes"):
            raise ValueError(
                "recordly needs rendered, or "
                "title+scenes")
        bundle["rendered"] = recordly_compile(
            bundle["title"], bundle["scenes"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = recordly_report(recordly_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة إطار مشروع التسجيل: مشاهد تُبلَّط "
        "بدقة الإطار داخل لوحة بحشوة خلفية ونصف "
        "قطر زوايا ومستطيل محتوى مقيس، وكاميرا "
        "ويب صورة-داخل-صورة بزاوية وحجم وشكل "
        "تُجمَّع إلى مستطيلات بكسل وسفرها بين "
        "المشاهد يُقاس وحركتها تُخفَّف عبر انتقال، "
        "وحجبها لمستطيل التركيز ومنطقة أمان "
        "التعليق يُحسب، وتغطية التعليقات وسرعة "
        "قراءتها وتشوه نسبة التصدير تُقاس، وورقة "
        "PNG وخط SVG زمني وفصول ffmetadata وبيان "
        "إطارات قبل الشحن",
        "board{name}, licence, title, scenes, width?, "
        "height?, fps?, padding?, corner_radius?, "
        "background?, webcam_margin?, transition_s?, "
        "rendered? | title+scenes, accepted?"),
}
