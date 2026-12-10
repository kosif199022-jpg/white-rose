"""بوابة مناطق تركيز العرض الصامت (film.focuszone).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``focuszone`` في القلم الحي: نصّ ضربات
(beat script) من مناطق تركيز/واسعة يُبلّط خط
المخرجات بدقة الإطار، وضربة التركيز تُبنى لها
كاميرا قصّ متمركزة على مستطيل التركيز عند تكبير
الضربة ومحصورة داخل المصدر مع قياس نسبة
الاحتواء وهوامش التركيز، والضربة الواسعة تعرض
إطار المصدر كاملًا، وانتقال الكاميرا بين الضربات
يُخفَّف smoothstep في افتتاح كل ضربة وسفرها
وسرعتها يُسمّيان، ومعدل الالتقاط يُقاس ضد
المعدل المطلوب ونقصه فشل صلب لا تحذير، وتغطية
التعليقات وسرعة قراءتها تُقاسان والضربات
الصامتة تُسمّى، وورقة PNG وخط SVG زمني وفصول
ffmetadata وبيان كاميرا تُجمَّع حتميًا وتُهشَّم.
فكرة مضيف demo-studio مدروسة منها (الرخصة
contract-only حتى تُتحقّق كما دوّنها القلم؛
المضيف نفسه غير مضمّن ولا أي تسجيل أو رندر
MP4) — عقد فقط، لا مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.openscreen`` تحرير مشروع تسجيل بقصّ مقاطع
ومناطق تكبير وعيّنات مؤشر، و``film.autokast``
أحداث مؤشر خام إلى كاميرا ملساء وبقعة ضوء،
و``film.demoreel`` مقاطع مسجّلة بعلامات وتنبيهات
وتكبير مفتاحي، و``recordly`` تخطيط إطار مشروع
بصورة ويب كام داخل الصورة؛ لا شيء قبلها جمّع
نصّ ضربات تركيز/واسعة بكاميرا محتواة حول
مستطيل تركيز معلن وبوابة معدل التقاط صلبة.

- :func:`focuszone_compile` تجميع الضربات وقياسها.
- :func:`focuszone_at` حالة الكاميرا عند زمن.
- :func:`focuszone_png_bytes` ورقة اتصال PNG.
- :func:`focuszone_svg_text` خط زمني SVG.
- :func:`focuszone_chapters_text` فصول ffmetadata.
- :func:`focuszone_manifest_text` بيان الكاميرا.
- البوابة ``focuszone_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, beats, width, height, source_width,
  source_height, fps, capture_fps, required_fps,
  transition_s, rendered, status, accepted} بست
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف demo-studio وأي تسجيل أو رندر
MP4 يبقون خارجًا؛ البوابة تجمّع الضربات المعلنة
هنا محليًا وتحكم عليها.
"""

import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text

CAPABILITY = "film.focuszone"

FOCUSZONE_GUARANTEES = (
    ("declared", "board declared; licence "
     "contract-only (demo-studio host stays outside, "
     "no code copied, licence to verify)"),
    ("captured", "capture fps measured against the "
     "required fps; capture below required is a "
     "hard fail, never a warning"),
    ("zoned", "beat script of focus/wide zones tiles "
     "the output frame-accurately; wide beats show "
     "the full source frame"),
    ("contained", "focus beats compile a camera crop "
     "centred on the focus rect at the beat zoom, "
     "clamped inside the source; containment % and "
     "focus margins measured, camera travel and "
     "speed between beats named"),
    ("captioned", "caption coverage and reading "
     "speed measured; silent beats named"),
    ("rendered", "contact sheet, SVG timeline, "
     "chapters and camera manifest compiled "
     "deterministically and hashed; tampered blocks"),
)
FOCUSZONE_STATUSES = ("completed", "failed")
FOCUSZONE_MAX_BEATS = 64
FOCUSZONE_MAX_FRAMES = 10800
FOCUSZONE_ZONES = ("focus", "wide")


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


def _overlap(a, b):
    """Shared area of two {x, y, w, h} rectangles."""
    wide = min(a["x"] + a["w"], b["x"] + b["w"]) \
        - max(a["x"], b["x"])
    tall = min(a["y"] + a["h"], b["y"] + b["h"]) \
        - max(a["y"], b["y"])
    return max(0.0, wide) * max(0.0, tall)


def _crop(centre, scale, source_w, source_h):
    """Source-clamped camera window for a centre."""
    w = source_w / scale
    h = source_h / scale
    x = min(max(centre[0] - w / 2.0, 0.0),
            max(source_w - w, 0.0))
    y = min(max(centre[1] - h / 2.0, 0.0),
            max(source_h - h, 0.0))
    return {"x": round(x, 3), "y": round(y, 3),
            "w": round(w, 3), "h": round(h, 3)}


def _contained(crop, focus):
    """Fraction of ``focus`` visible inside ``crop``."""
    if focus is None:
        return 1.0
    return _overlap(crop, focus) / max(
        focus["w"] * focus["h"], 1e-9)


def _camera_state(beats, index, local_t,
                  source_w, source_h):
    """Centre/scale/crop/factor at a beat-local time.

    The opening transition eases (smoothstep) from
    the previous beat's centre and zoom; the first
    beat and any settled moment sit at factor 1."""
    beat = beats[index]
    centre, scale = beat["camera_centre"], beat["zoom"]
    span = beat["transition_s"]
    if index == 0 or span <= 0 or local_t >= span:
        return (list(centre), scale,
                _crop(centre, scale, source_w, source_h),
                1.0)
    prev = beats[index - 1]
    u = local_t / span
    factor = u * u * (3.0 - 2.0 * u)
    centre = [round(prev["camera_centre"][k]
                    + factor * (centre[k]
                                - prev["camera_centre"][k]),
                    3) for k in (0, 1)]
    scale = round(prev["zoom"]
                  + factor * (scale - prev["zoom"]), 6)
    return (centre, scale,
            _crop(centre, scale, source_w, source_h),
            round(factor, 6))


def focuszone_compile(title, beats, width=1920,
                      height=1080, source_width=None,
                      source_height=None, fps=30,
                      capture_fps=30, required_fps=30,
                      transition_s=0.6):
    """Compile a beat-script silent demo recording.

    ``beats`` is [{id, label, duration_s or
    start_s/end_s, zone "focus"|"wide", focus_rect
    {x,y,w,h} in source pixels for focus beats, zoom,
    caption, transition_s}] tiling the output
    frame-accurately. Focus beats get a camera crop
    centred on the focus rect at the beat zoom,
    clamped inside the source, with containment %
    and focus margins measured; wide beats crop the
    full frame. Camera travel/speed between beats,
    caption coverage, silent beats and the capture
    fps against the required fps are measured.
    Structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("focuszone title required")
    width = _num(width, "width")
    height = _num(height, "height")
    source_w = _num(
        width if source_width is None else source_width,
        "source_width")
    source_h = _num(
        height if source_height is None
        else source_height, "source_height")
    fps = _num(fps, "fps")
    capture = _num(capture_fps, "capture_fps")
    required = _num(required_fps, "required_fps")
    transition = _num(transition_s, "transition_s")
    if width <= 0 or height <= 0 or source_w <= 0 \
            or source_h <= 0 or fps <= 0:
        raise ValueError("canvas/source/fps invalid")
    if capture <= 0 or required <= 0:
        raise ValueError("capture/required fps invalid")
    if not 0.0 <= transition <= 2.0:
        raise ValueError("transition_s 0..2")
    if not isinstance(beats, (list, tuple)) or not (
            1 <= len(beats) <= FOCUSZONE_MAX_BEATS):
        raise ValueError(
            "beats 1..%d" % FOCUSZONE_MAX_BEATS)
    parsed = []
    cursor = 0.0
    for pos, raw in enumerate(beats):
        if not isinstance(raw, dict):
            raise ValueError("beat %d must be a dict" % pos)
        if raw.get("start_s") is not None \
                or raw.get("end_s") is not None:
            start = _num(raw.get("start_s"), "start_s")
            end = _num(raw.get("end_s"), "end_s")
            duration = end - start
            if abs(start - cursor) > 1e-6:
                raise ValueError(
                    "beat %d start %g does not tile "
                    "output at %g" % (pos, start, cursor))
        else:
            duration = _num(
                raw.get("duration_s", raw.get("duration")),
                "duration_s")
            start, end = cursor, cursor + duration
        if duration <= 0:
            raise ValueError("beat %d duration invalid"
                             % pos)
        zone = str(raw.get("zone") or "wide") \
            .strip().lower()
        if zone not in FOCUSZONE_ZONES:
            raise ValueError("beat %d zone %r unknown"
                             % (pos, zone))
        beat_transition = _num(
            raw.get("transition_s", transition),
            "beat transition_s")
        if not 0.0 <= beat_transition <= 2.0:
            raise ValueError(
                "beat %d transition_s 0..2" % pos)
        focus, focus_inside = None, True
        if zone == "focus":
            focus_raw = raw.get("focus_rect") \
                or raw.get("focus")
            if not isinstance(focus_raw, dict):
                raise ValueError(
                    "beat %d focus_rect required" % pos)
            focus = {k: round(_num(focus_raw.get(k),
                                   "focus_rect " + k), 3)
                     for k in ("x", "y", "w", "h")}
            if focus["w"] <= 0 or focus["h"] <= 0:
                raise ValueError(
                    "beat %d focus_rect empty" % pos)
            focus_inside = bool(
                focus["x"] >= 0 and focus["y"] >= 0
                and focus["x"] + focus["w"]
                <= source_w + 1e-9
                and focus["y"] + focus["h"]
                <= source_h + 1e-9)
            zoom = _num(
                raw.get("zoom", raw.get("scale", 2.0)),
                "zoom")
            if zoom < 1.0:
                raise ValueError(
                    "beat %d zoom below 1" % pos)
            centre = [round(focus["x"] + focus["w"] / 2.0,
                            3),
                      round(focus["y"] + focus["h"] / 2.0,
                            3)]
        else:
            zoom = 1.0
            centre = [round(source_w / 2.0, 3),
                      round(source_h / 2.0, 3)]
        crop = _crop(centre, zoom, source_w, source_h)
        if focus is not None:
            containment = _contained(crop, focus)
            margins = {
                "left": round(focus["x"] - crop["x"], 3),
                "right": round(
                    crop["x"] + crop["w"]
                    - focus["x"] - focus["w"], 3),
                "top": round(focus["y"] - crop["y"], 3),
                "bottom": round(
                    crop["y"] + crop["h"]
                    - focus["y"] - focus["h"], 3)}
            fully = bool(containment >= 1.0 - 1e-9)
            tiny = bool(focus["w"] * focus["h"]
                        < 0.005 * source_w * source_h)
        else:
            containment, margins = 1.0, None
            fully, tiny = True, False
        caption = str(raw.get("caption") or "").strip()
        parsed.append({
            "index": pos,
            "id": str(raw.get("id")
                      or "beat-%d" % (pos + 1)).strip(),
            "label": str(raw.get("label")
                         or "").strip(),
            "zone": zone,
            "duration_s": round(duration, 6),
            "output_start_s": round(start, 6),
            "output_end_s": round(end, 6),
            "frames": int(round(duration * fps)),
            "focus_rect": focus,
            "focus_inside": focus_inside,
            "zoom": round(zoom, 6),
            "camera_centre": centre,
            "crop_rect": crop,
            "containment": round(containment, 6),
            "fully_contained": fully,
            "focus_margins": margins,
            "tiny_focus": tiny,
            "transition_s": beat_transition,
            "caption": caption,
            "caption_words_per_s": round(
                len(caption.split()) / duration, 6)
            if caption else 0.0,
            "camera_travel_px": 0.0,
            "scale_change": 0.0,
            "camera_speed_px_s": 0.0})
        cursor = end
    total = cursor
    frames_total = int(round(total * fps))
    if frames_total > FOCUSZONE_MAX_FRAMES:
        raise ValueError("focuszone longer than %d frames"
                         % FOCUSZONE_MAX_FRAMES)
    travel = 0.0
    fast_camera = []
    for prev, beat in zip(parsed, parsed[1:]):
        dist = math.hypot(
            beat["camera_centre"][0]
            - prev["camera_centre"][0],
            beat["camera_centre"][1]
            - prev["camera_centre"][1])
        beat["camera_travel_px"] = round(dist, 3)
        beat["scale_change"] = round(
            beat["zoom"] - prev["zoom"], 6)
        window = beat["transition_s"] \
            if beat["transition_s"] > 0 else 1.0 / fps
        speed = dist / window
        beat["camera_speed_px_s"] = round(speed, 3)
        travel += dist
        if speed > 2500.0:
            fast_camera.append(beat["id"])
    path = []
    for frame in range(frames_total):
        t = frame / fps
        index = next(
            (i for i, b in enumerate(parsed)
             if b["output_start_s"] <= t
             < b["output_end_s"]), len(parsed) - 1)
        beat = parsed[index]
        local = min(t - beat["output_start_s"],
                    beat["duration_s"] - 1e-9)
        centre, scale, crop, factor = _camera_state(
            parsed, index, local, source_w, source_h)
        path.append({
            "frame": frame, "t": round(t, 6),
            "beat": beat["id"], "zone": beat["zone"],
            "camera_centre": centre, "scale": scale,
            "crop_rect": crop,
            "transition_factor": factor,
            "containment": round(
                _contained(crop, beat["focus_rect"]), 6)})
    captioned = sum(b["duration_s"] for b in parsed
                    if b["caption"])
    focus_beats = [b for b in parsed
                   if b["zone"] == "focus"]
    out = {
        "title": title, "width": width,
        "height": height, "source_width": source_w,
        "source_height": source_h, "fps": fps,
        "capture_fps": capture,
        "required_fps": required,
        "transition_s": transition,
        "beats": parsed, "camera_path": path,
        "stats": {
            "beats": len(parsed),
            "focus_beats": len(focus_beats),
            "wide_beats": len(parsed) - len(focus_beats),
            "frames": frames_total,
            "duration_s": round(total, 6),
            "capture_fps": capture,
            "required_fps": required,
            "capture_fps_ok": bool(capture >= required),
            "capture_fps_deficit": round(
                max(required - capture, 0.0), 6),
            "caption_coverage": round(
                captioned / total, 6) if total else 0.0,
            "min_containment": min(
                (b["containment"] for b in focus_beats),
                default=1.0),
            "zoom_max": max(b["zoom"] for b in parsed),
            "camera_travel_px": round(travel, 3),
            "camera_speed_max_px_s": max(
                b["camera_speed_px_s"] for b in parsed),
            "focus_outside": [
                b["id"] for b in parsed
                if not b["focus_inside"]],
            "not_contained": [
                b["id"] for b in focus_beats
                if not b["fully_contained"]],
            "unlabelled_beats": [
                b["id"] for b in parsed if not b["label"]],
            "silent_beats": [
                b["id"] for b in parsed
                if not b["caption"]],
            "tiny_focus": [
                b["id"] for b in parsed
                if b["tiny_focus"]],
            "excessive_zoom": [
                b["id"] for b in parsed
                if b["zoom"] > 3.0],
            "fast_camera": fast_camera,
            "fast_captions": [
                b["id"] for b in parsed
                if b["caption_words_per_s"] > 4.0],
            "no_focus_beats": not focus_beats}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def focuszone_at(title, beats, time_s, width=1920,
                 height=1080, source_width=None,
                 source_height=None, fps=30,
                 capture_fps=30, required_fps=30,
                 transition_s=0.6):
    """Camera state at output ``time_s``: beat, frame,
    centre/scale/crop eased from the previous beat
    during the opening transition, and containment at
    that instant. Out-of-range raises."""
    req = focuszone_compile(
        title, beats, width, height, source_width,
        source_height, fps, capture_fps, required_fps,
        transition_s)
    t = _num(time_s, "demo time")
    total = req["stats"]["duration_s"]
    if t < 0 or t >= total:
        raise ValueError(
            "time %ss outside demo 0..%ss" % (t, total))
    index = next(
        i for i, b in enumerate(req["beats"])
        if b["output_start_s"] <= t < b["output_end_s"])
    beat = req["beats"][index]
    local = t - beat["output_start_s"]
    centre, scale, crop, factor = _camera_state(
        req["beats"], index, local,
        req["source_width"], req["source_height"])
    return {
        "time_s": round(t, 6),
        "frame": int(round(t * fps)),
        "beat": beat["id"], "label": beat["label"],
        "zone": beat["zone"],
        "local_s": round(local, 6),
        "camera_centre": centre, "scale": scale,
        "crop_rect": crop,
        "focus_rect": beat["focus_rect"],
        "transition_factor": factor,
        "containment": round(
            _contained(crop, beat["focus_rect"]), 6),
        "caption": beat["caption"]}


def focuszone_chapters_text(title, beats, width=1920,
                            height=1080,
                            source_width=None,
                            source_height=None, fps=30,
                            capture_fps=30,
                            required_fps=30,
                            transition_s=0.6):
    """ffmetadata chapters from labelled beats."""
    req = focuszone_compile(
        title, beats, width, height, source_width,
        source_height, fps, capture_fps, required_fps,
        transition_s)
    lines = [";FFMETADATA1", "title=%s" % req["title"]]
    for beat in req["beats"]:
        if not beat["label"]:
            continue
        lines += [
            "[CHAPTER]", "TIMEBASE=1/1000",
            "START=%d" % int(round(
                beat["output_start_s"] * 1000)),
            "END=%d" % int(round(
                beat["output_end_s"] * 1000)),
            "title=%s" % beat["label"]]
    return "\n".join(lines) + "\n"


def focuszone_manifest_text(title, beats, width=1920,
                            height=1080,
                            source_width=None,
                            source_height=None, fps=30,
                            capture_fps=30,
                            required_fps=30,
                            transition_s=0.6):
    """Camera manifest: per-beat zone/crop/containment
    plus one camera line per second."""
    req = focuszone_compile(
        title, beats, width, height, source_width,
        source_height, fps, capture_fps, required_fps,
        transition_s)
    st = req["stats"]
    lines = ["# focuszone %s %gx%g source %gx%g @%g "
             "fps capture %g required %g, %.3fs, sha %s"
             % (req["title"], req["width"], req["height"],
                req["source_width"], req["source_height"],
                req["fps"], req["capture_fps"],
                req["required_fps"], st["duration_s"],
                req["sha256"][:16])]
    for beat in req["beats"]:
        crop, focus = beat["crop_rect"], beat["focus_rect"]
        focus_text = "focus none" if focus is None else (
            "focus x=%g y=%g w=%g h=%g"
            % (focus["x"], focus["y"], focus["w"],
               focus["h"]))
        lines.append(
            "beat %s %s %.3f..%.3f zoom %.2fx crop "
            "x=%g y=%g w=%g h=%g %s contained %.1f%% "
            "travel %.0fpx speed %.0fpx/s"
            % (beat["id"], beat["zone"],
               beat["output_start_s"],
               beat["output_end_s"], beat["zoom"],
               crop["x"], crop["y"], crop["w"],
               crop["h"], focus_text,
               100 * beat["containment"],
               beat["camera_travel_px"],
               beat["camera_speed_px_s"]))
    step = max(1, int(round(fps)))
    for point in req["camera_path"][::step]:
        crop = point["crop_rect"]
        lines.append(
            "t %.3f beat %s %s scale %.2fx crop x=%g "
            "y=%g contained %.1f%%"
            % (point["t"], point["beat"], point["zone"],
               point["scale"], crop["x"], crop["y"],
               100 * point["containment"]))
    return "\n".join(lines) + "\n"


def focuszone_png_bytes(title, beats, width=1920,
                        height=1080, source_width=None,
                        source_height=None, fps=30,
                        capture_fps=30, required_fps=30,
                        transition_s=0.6):
    """Contact sheet: one source/crop card per beat."""
    from PIL import Image, ImageDraw
    req = focuszone_compile(
        title, beats, width, height, source_width,
        source_height, fps, capture_fps, required_fps,
        transition_s)
    cols = min(3, len(req["beats"]))
    rows = (len(req["beats"]) + cols - 1) // cols
    cell_w, cell_h = 360, 250
    img = Image.new("RGB", (cols * cell_w + 20,
                            rows * cell_h + 130),
                    (24, 24, 32))
    draw = ImageDraw.Draw(img)
    fills = [(95, 143, 209), (232, 95, 95),
             (127, 201, 127), (232, 179, 75),
             (209, 127, 191), (95, 209, 201)]
    sx = (cell_w - 60) / req["source_width"]
    sy = 110.0 / req["source_height"]
    for pos, beat in enumerate(req["beats"]):
        ox = 10 + (pos % cols) * cell_w
        oy = 10 + (pos // cols) * cell_h
        colour = fills[pos % len(fills)]
        draw.rectangle([ox, oy, ox + cell_w - 12,
                        oy + cell_h - 42],
                       fill=(16, 20, 31), outline=colour,
                       width=2)
        draw.text((ox + 12, oy + 10),
                  "%s %s %.1f..%.1fs %s" % (
                      beat["id"], beat["zone"],
                      beat["output_start_s"],
                      beat["output_end_s"],
                      beat["label"] or "-"),
                  fill=(240, 240, 245))
        base_x, base_y = ox + 30, oy + 40

        def px(rect, bx=base_x, by=base_y):
            return [bx + rect["x"] * sx,
                    by + rect["y"] * sy,
                    bx + (rect["x"] + rect["w"]) * sx,
                    by + (rect["y"] + rect["h"]) * sy]

        draw.rectangle(
            px({"x": 0, "y": 0,
                "w": req["source_width"],
                "h": req["source_height"]}),
            fill=(38, 44, 66), outline=colour, width=2)
        draw.rectangle(px(beat["crop_rect"]),
                       outline=(95, 209, 201), width=2)
        if beat["focus_rect"] is not None:
            draw.rectangle(px(beat["focus_rect"]),
                           fill=(232, 179, 75),
                           outline=(240, 240, 245),
                           width=1)
        draw.text((ox + 12, oy + 160),
                  "zoom %.2fx  contained %.0f%%  "
                  "travel %.0fpx"
                  % (beat["zoom"],
                     100 * beat["containment"],
                     beat["camera_travel_px"]),
                  fill=(180, 240, 200))
        draw.text((ox + 12, oy + cell_h - 34),
                  beat["caption"][:48],
                  fill=(180, 180, 195))
    st = req["stats"]
    lines = [
        "focuszone %s: %d beats, %.1fs, %d frames @%g"
        % (req["title"], st["beats"], st["duration_s"],
           st["frames"], req["fps"]),
        "focus %d wide %d  zoom max %.2fx  travel "
        "%.0fpx  contained %.0f%%"
        % (st["focus_beats"], st["wide_beats"],
           st["zoom_max"], st["camera_travel_px"],
           100 * st["min_containment"]),
        "capture %g fps required %g  captions %.0f%%"
        % (st["capture_fps"], st["required_fps"],
           100 * st["caption_coverage"]),
        "focuszone sha %s" % req["sha256"][:16]]
    y = rows * cell_h + 18
    for line in lines:
        draw.text((30, y), line[:110],
                  fill=(180, 180, 195))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def focuszone_svg_text(title, beats, width=1920,
                       height=1080, source_width=None,
                       source_height=None, fps=30,
                       capture_fps=30, required_fps=30,
                       transition_s=0.6):
    """Beat/camera timeline as SVG."""
    req = focuszone_compile(
        title, beats, width, height, source_width,
        source_height, fps, capture_fps, required_fps,
        transition_s)
    total = max(req["stats"]["duration_s"], 1e-9)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="900" height="420">',
             '<rect width="100%%" height="100%%" '
             'fill="#181820"/>']
    fills = ["#5f8fd1", "#e85f5f", "#7fc97f",
             "#e8b34b", "#d17fbf", "#5fd1c9"]
    for pos, beat in enumerate(req["beats"]):
        y = 40 + pos * 64
        x = 20 + beat["output_start_s"] / total * 860
        w = beat["duration_s"] / total * 860
        parts.append(
            '<rect x="%.1f" y="%d" width="%.1f" '
            'height="34" rx="8" fill="#262c42" '
            'stroke="%s" stroke-width="2"/>'
            % (x, y, w, fills[pos % len(fills)]))
        parts.append(
            '<text x="%.1f" y="%d" fill="#f0f0f5" '
            'font-size="13">%s %s %s</text>'
            % (x + 8, y + 21, beat["id"], beat["zone"],
               beat["label"] or ""))
        parts.append(
            '<text x="%.1f" y="%d" fill="#e8b34b" '
            'font-size="12">zoom %.2fx contained '
            '%.0f%% travel %.0fpx</text>'
            % (x, y + 54, beat["zoom"],
               100 * beat["containment"],
               beat["camera_travel_px"]))
    st = req["stats"]
    parts.append(
        '<text x="10" y="400" fill="#b4b4c3" '
        'font-size="13">focuszone %s: %d beats, %.1fs, '
        'travel %.0fpx, contained %.0f%%, capture '
        '%g/%g fps</text>'
        % (req["title"], st["beats"], st["duration_s"],
           st["camera_travel_px"],
           100 * st["min_containment"],
           st["capture_fps"], st["required_fps"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "source_width": d.get("source_width"),
            "source_height": d.get("source_height"),
            "fps": d.get("fps", 30),
            "capture_fps": d.get("capture_fps", 30),
            "required_fps": d.get("required_fps", 30),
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
        add("focuszone-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("focuszone-licence", "error",
            "licence %r is not contract-only"
            % (d.get("licence"),),
            "declare contract-only; the demo-studio "
            "host stays outside until its licence is "
            "verified")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = focuszone_compile(
            d.get("title"), d.get("beats"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("focuszone-invalid-input", "error", str(exc),
            "declare beats the camera can hold",
            "zoned")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"beats": st["beats"],
                 "frames": st["frames"],
                 "duration_s": st["duration_s"],
                 "focus_beats": st["focus_beats"],
                 "sha256": proof["sha256"]}
        checks = [
            (not st["capture_fps_ok"],
             "focuszone-capture-fps", "error",
             "capture %g fps below required %g fps "
             "(deficit %g)"
             % (st["capture_fps"], st["required_fps"],
                st["capture_fps_deficit"]),
             "recapture at or above the required "
             "fps; this is a hard fail", "captured"),
            (st["focus_outside"],
             "focuszone-focus-outside", "error",
             "focus rect outside source: %s"
             % (st["focus_outside"],),
             "keep focus_rect inside the source",
             "contained"),
            (st["not_contained"],
             "focuszone-containment", "error",
             "focus rect not fully contained in "
             "the camera crop (min %.1f%%): %s"
             % (100 * st["min_containment"],
                st["not_contained"]),
             "lower the zoom or shrink the focus "
             "rect until containment is 100%",
             "contained"),
            (st["caption_coverage"] < 0.5,
             "focuszone-caption-coverage", "error",
             "captions cover only %.0f%% of the demo"
             % (100 * st["caption_coverage"],),
             "caption at least half the demo",
             "captioned"),
            (st["unlabelled_beats"],
             "focuszone-unlabelled-beat", "warning",
             "beat(s) with no label: %s"
             % (st["unlabelled_beats"],),
             "label every beat for chapters", "zoned"),
            (st["silent_beats"],
             "focuszone-silent-beat", "warning",
             "silent beat(s) with no caption: %s"
             % (st["silent_beats"],),
             "caption silent beats or accept them",
             "captioned"),
            (st["tiny_focus"],
             "focuszone-tiny-focus", "warning",
             "focus rect under 0.5%% of source: %s"
             % (st["tiny_focus"],),
             "enlarge the focus rect; tiny targets "
             "read as noise", "contained"),
            (st["excessive_zoom"],
             "focuszone-excessive-zoom", "warning",
             "zoom over 3x: %s" % (st["excessive_zoom"],),
             "lower the zoom; pixels will show",
             "contained"),
            (st["fast_camera"],
             "focuszone-fast-camera", "warning",
             "camera travel over 2500px/s: %s"
             % (st["fast_camera"],),
             "lengthen the transition or move the "
             "focus nearer", "contained"),
            (st["no_focus_beats"],
             "focuszone-no-focus-beats", "warning",
             "no focus beats; every beat is wide",
             "add a focus beat or drop the zooms",
             "zoned"),
            (st["fast_captions"],
             "focuszone-fast-caption", "warning",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "captioned"),
        ]
        for hit, code, severity, message, hint, guar \
                in checks:
            if hit:
                add(code, severity, message, hint, guar)
        if complete:
            if rendered != proof:
                add("focuszone-rendered-mismatch",
                    "error",
                    "rendered camera plan differs from "
                    "focuszone_compile output",
                    "ship focuszone_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in FOCUSZONE_STATUSES:
        add("focuszone-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("focuszone-output-failed", "error",
            "focuszone marked failed",
            "recompile the camera plan; do not ship",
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
                "code": "focuszone-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "focuszone-accept-unknown-code",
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
        raise ValueError("focuszone bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "beats": d.get("beats")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def focuszone_plan(d):
    """Plan the beat-script focus-zone gate. ``d`` is
    {"board": {"name"}, "licence": "contract-only",
    "title", "beats", "width", "height",
    "source_width", "source_height", "fps",
    "capture_fps", "required_fps", "transition_s",
    "rendered": <focuszone_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("focuszone", _normalise,
                      _evaluate, d)


def focuszone_check(plan):
    """Validate a :func:`focuszone_plan` dict; findings
    are re-derived, never trusted from the plan."""
    return _gate_check("focuszone", "a", _evaluate,
                       focuszone_coverage, plan)


def focuszone_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(focuszone_check,
                        focuszone_text, plan)


def focuszone_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("focuszone", focuszone_check,
                      plan)


def focuszone_coverage():
    """The six beat-script focus-zone guarantees, all
    enforced, plus honest pipeline coverage: the Pen
    compiles the beat script, focus/wide camera crops
    with containment and margins, camera travel,
    capture-fps hard fail, chapters and the camera
    manifest itself; the demo-studio host that
    inspired the shape and any recording or MP4
    render stay outside."""
    return {"total": len(FOCUSZONE_GUARANTEES),
            "enforced": len(FOCUSZONE_GUARANTEES),
            "guarantees": [g[0]
                           for g in FOCUSZONE_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "board, contract-only licence"},
                {"stage": "captured", "status": "covered",
                 "note": "capture fps hard fail"},
                {"stage": "zoned", "status": "covered",
                 "note": "focus/wide beats tile output"},
                {"stage": "contained", "status": "covered",
                 "note": "crop containment + margins"},
                {"stage": "captioned", "status": "covered",
                 "note": "coverage, silent beats named"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, beats}
    فيُجمَّع نصّ الضربات هنا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "focuszone needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or not bundle.get("beats"):
            raise ValueError(
                "focuszone needs rendered, or "
                "title+beats")
        bundle["rendered"] = focuszone_compile(
            bundle["title"], bundle["beats"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = focuszone_report(focuszone_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة مناطق تركيز العرض الصامت: نصّ ضربات "
        "تركيز/واسعة يُبلّط خط المخرجات بدقة "
        "الإطار، وكاميرا قصّ متمركزة على مستطيل "
        "التركيز عند تكبير الضربة ومحصورة داخل "
        "المصدر مع قياس الاحتواء والهوامش، وانتقال "
        "كاميرا مخفف smoothstep سفره وسرعته "
        "يُسمّيان، ومعدل التقاط يُقاس ضد المطلوب "
        "ونقصه فشل صلب، وتغطية تعليقات وسرعة "
        "قراءتها تُقاسان والضربات الصامتة تُسمّى، "
        "وورقة PNG وخط SVG زمني وفصول ffmetadata "
        "وبيان كاميرا قبل الشحن",
        "board{name}, licence, title, beats, width?, "
        "height?, source_width?, source_height?, "
        "fps?, capture_fps?, required_fps?, "
        "transition_s?, rendered? | title+beats, "
        "accepted?"),
}
