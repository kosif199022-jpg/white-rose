"""بوابة كاميرا النابض وتسريع الخمول (film.springcam).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``springcam`` في القلم الحي: سجل أحداث خام
(نقرات ومفاتيح وحركات) فوق مدة مصدر يُعاد توقيته
بتسريع فائض فترات الخمول الأطول من عتبة، والنقرات
تُجمَّع بالزمن والمسافة إلى أهداف كاميرا، ومركز
الكاميرا ومقياسها يطاردان الأهداف بنابض من الدرجة
الثانية يُكامَل لكل إطار مخرجات فيُقاس التجاوز
والاستقرار والسفر وذروة السرعة، وأحداث المفاتيح
تصبح رقائق مفاتيح، وتغطية التعليقات وسرعة قراءتها
تُقاس على المخرجات المعاد توقيتها، وورقة PNG وخط
SVG زمني وفصول ffmetadata وبيان كاميرا تُجمَّع
حتميًا وتُهشَّم.
فكرة مضيف بديل ScreenStudio مدروسة منها (عقد فقط
كما دوّنها القلم؛ المضيف نفسه غير مضمّن ورخصته
MIT كما أُعلنت، ولا أي تسجيل أو رندر MP4) — عقد
فقط، لا مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.autokast`` أحداث مؤشر خام إلى كاميرا ملساء
وبقعة ضوء بسرعة المصدر، و``film.demoreel`` مقاطع
مسجّلة بعلامات وتنبيهات وتكبير مفتاحي،
و``film.openscreen`` تحرير مقاطع بقصّ وحشوة/زوايا
ومناطق تكبير مخففة وعيّنات مؤشر، و``film.focuszone``
نص إيقاعات بمناطق تركيز/واسعة، و``film.recordly``
إطار مشروع بمشاهد وكاميرا ويب PiP؛ لا شيء قبلها
أعاد توقيت سجل أحداث بتسريع الخمول وجمّع النقرات
أهدافًا تطاردها كاميرا نابض حقيقية مقيسة التجاوز.

- :func:`springcam_compile` إعادة التوقيت والتجميع
  والنابض وقياسها.
- :func:`springcam_at` الكاميرا عند زمن مخرجات.
- :func:`springcam_png_bytes` ورقة اتصال PNG.
- :func:`springcam_svg_text` خط زمني SVG.
- :func:`springcam_chapters_text` فصول ffmetadata.
- :func:`springcam_manifest_text` بيان الكاميرا.
- البوابة ``springcam_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, events, duration_s, width, height,
  source_width, source_height, fps,
  idle_threshold_s, idle_speed, stiffness,
  damping_ratio, zoom, rendered, status, accepted}
  بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف بديل ScreenStudio وأي تسجيل أو رندر
MP4 يبقون خارجًا؛ البوابة تعيد توقيت الأحداث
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

CAPABILITY = "film.springcam"

SPRINGCAM_GUARANTEES = (
    ("declared", "board declared; licence MIT "
     "(screenstudio-alternative host stays outside, "
     "no code copied)"),
    ("retimed", "idle spans over the threshold are "
     "sped up frame-accurately; source->output time "
     "mapping and seconds saved measured"),
    ("clustered", "clicks cluster by time and "
     "distance into camera targets; keystrokes "
     "become chips; unlabelled clicks named"),
    ("sprung", "camera centre and scale follow "
     "targets through a real second-order spring "
     "integrated per frame; overshoot, settle "
     "time, travel and peak speed measured"),
    ("captioned", "caption coverage and reading "
     "speed measured on the retimed output"),
    ("rendered", "contact sheet, SVG timeline, "
     "chapters and camera manifest compiled "
     "deterministically and hashed; tampered blocks"),
)
SPRINGCAM_STATUSES = ("completed", "failed")
SPRINGCAM_MAX_EVENTS = 256
SPRINGCAM_MAX_FRAMES = 10800
SPRINGCAM_KINDS = ("click", "key", "move")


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


def _parse_events(events, duration, source_w, source_h):
    if not isinstance(events, (list, tuple)) or not (
            1 <= len(events) <= SPRINGCAM_MAX_EVENTS):
        raise ValueError(
            "events 1..%d" % SPRINGCAM_MAX_EVENTS)
    parsed = []
    prev_t = -1.0
    for pos, raw in enumerate(events):
        if not isinstance(raw, dict):
            raise ValueError("event %d must be a dict" % pos)
        t = _num(raw.get("t_s", raw.get("t")), "t_s")
        if t < 0 or t > duration:
            raise ValueError(
                "event %d t %g outside 0..%g"
                % (pos, t, duration))
        if t < prev_t:
            raise ValueError("event %d out of order" % pos)
        prev_t = t
        kind = str(raw.get("kind") or "click") \
            .strip().lower()
        if kind not in SPRINGCAM_KINDS:
            raise ValueError(
                "event %d kind %r unknown" % (pos, kind))
        x = _num(raw.get("x", source_w / 2.0), "x")
        y = _num(raw.get("y", source_h / 2.0), "y")
        parsed.append({
            "index": pos,
            "id": str(raw.get("id")
                      or "event-%d" % (pos + 1)).strip(),
            "t_s": round(t, 6), "kind": kind,
            "x": round(x, 3), "y": round(y, 3),
            "inside": bool(0 <= x <= source_w
                           and 0 <= y <= source_h),
            "label": str(raw.get("label") or "").strip(),
            "key": str(raw.get("key") or "").strip(),
            "caption": str(raw.get("caption")
                           or "").strip()})
    return parsed


def _retime(parsed, duration, threshold, speed):
    """Idle excess over the threshold plays at speed;
    returns (segments, idle_spans, total_out,
    to_output, to_source)."""
    marks = sorted({0.0, duration}
                   | {e["t_s"] for e in parsed})
    segments, idle_spans = [], []
    out_cursor = 0.0
    for start, end in zip(marks, marks[1:]):
        gap = end - start
        if gap <= 0:
            continue
        idle = max(gap - threshold, 0.0)
        out_dur = gap - idle + idle / speed
        segments.append({
            "source_start_s": round(start, 6),
            "source_end_s": round(end, 6),
            "output_start_s": round(out_cursor, 6),
            "output_end_s": round(out_cursor + out_dur, 6),
            "idle_s": round(idle, 6),
            "saved_s": round(idle - idle / speed, 6)})
        if idle > 0:
            idle_spans.append({
                "source_start_s": round(start + threshold, 6),
                "source_end_s": round(end, 6),
                "idle_s": round(idle, 6),
                "output_s": round(idle / speed, 6)})
        out_cursor += out_dur
    total_out = out_cursor

    def to_output(t):
        for seg in segments:
            if seg["source_start_s"] <= t \
                    <= seg["source_end_s"]:
                local = t - seg["source_start_s"]
                if local <= threshold:
                    return seg["output_start_s"] + local
                return (seg["output_start_s"] + threshold
                        + (local - threshold) / speed)
        return total_out

    def to_source(t_out):
        for seg in segments:
            if seg["output_start_s"] <= t_out \
                    <= seg["output_end_s"]:
                local = t_out - seg["output_start_s"]
                gap = (seg["source_end_s"]
                       - seg["source_start_s"])
                if local <= min(threshold, gap):
                    return seg["source_start_s"] + local
                return (seg["source_start_s"] + threshold
                        + (local - threshold) * speed)
        return duration

    return segments, idle_spans, total_out, \
        to_output, to_source


def _targets(clicks, zoom):
    """Clicks <=1.5s and <=400px from the previous
    cluster member join it; each cluster is a target."""
    clusters = []
    for click in clicks:
        if clusters:
            anchor = clusters[-1][-1]
            if (click["output_t_s"]
                    - anchor["output_t_s"] <= 1.5
                    and math.hypot(
                        click["x"] - anchor["x"],
                        click["y"] - anchor["y"]) <= 400.0):
                clusters[-1].append(click)
                continue
        clusters.append([click])
    return [{
        "id": "target-%d" % (pos + 1),
        "output_t_s": members[0]["output_t_s"],
        "x": round(sum(m["x"] for m in members)
                   / len(members), 3),
        "y": round(sum(m["y"] for m in members)
                   / len(members), 3),
        "scale": round(zoom, 6),
        "clicks": [m["id"] for m in members],
        "label": next((m["label"] for m in members
                       if m["label"]), "")}
        for pos, members in enumerate(clusters)]


def _spring_path(targets, frames_total, fps, source_w,
                 source_h, stiff, zeta, to_source):
    """Second-order spring chasing targets per output
    frame; returns (path, travel, peak, overshoot,
    settle)."""
    centre = [source_w / 2.0, source_h / 2.0]
    velocity = [0.0, 0.0]
    scale, scale_vel = 1.0, 0.0
    damp = 2.0 * zeta * math.sqrt(stiff)
    dt = 1.0 / fps
    path = []
    travel = peak_speed = overshoot = settle_s = 0.0
    active = None
    step_from, step_len, settled_at = None, 0.0, None
    for frame in range(frames_total):
        t_out = frame / fps
        due = [tg for tg in targets
               if tg["output_t_s"] <= t_out]
        target = due[-1] if due else None
        if target is not None and target is not active:
            step_from = list(centre)
            step_len = math.hypot(
                target["x"] - centre[0],
                target["y"] - centre[1])
            settled_at = None
            active = target
        goal = ([target["x"], target["y"]]
                if target else [source_w / 2.0,
                                source_h / 2.0])
        goal_scale = target["scale"] if target else 1.0
        for axis in (0, 1):
            accel = (stiff * (goal[axis] - centre[axis])
                     - damp * velocity[axis])
            velocity[axis] += accel * dt
            centre[axis] += velocity[axis] * dt
        accel = stiff * (goal_scale - scale) \
            - damp * scale_vel
        scale_vel += accel * dt
        scale += scale_vel * dt
        speed_now = math.hypot(velocity[0], velocity[1])
        travel += speed_now * dt
        peak_speed = max(peak_speed, speed_now)
        if active is not None and step_len > 1.0:
            beyond = ((centre[0] - active["x"])
                      * (active["x"] - step_from[0])
                      + (centre[1] - active["y"])
                      * (active["y"] - step_from[1])) \
                / step_len
            overshoot = max(overshoot, beyond / step_len)
            dist = math.hypot(active["x"] - centre[0],
                              active["y"] - centre[1])
            if settled_at is None \
                    and dist <= 0.02 * step_len \
                    and speed_now <= 20.0:
                settled_at = t_out - active["output_t_s"]
                settle_s = max(settle_s, settled_at)
        crop_w = source_w / max(scale, 1e-9)
        crop_h = source_h / max(scale, 1e-9)
        crop_x = min(max(centre[0] - crop_w / 2.0, 0.0),
                     max(source_w - crop_w, 0.0))
        crop_y = min(max(centre[1] - crop_h / 2.0, 0.0),
                     max(source_h - crop_h, 0.0))
        path.append({
            "frame": frame, "t": round(t_out, 6),
            "source_t": round(to_source(t_out), 6),
            "target": active["id"] if active else None,
            "camera_centre": [round(centre[0], 3),
                              round(centre[1], 3)],
            "scale": round(scale, 6),
            "speed_px_s": round(speed_now, 3),
            "crop_rect": {"x": round(crop_x, 3),
                          "y": round(crop_y, 3),
                          "w": round(crop_w, 3),
                          "h": round(crop_h, 3)}})
    return path, travel, peak_speed, overshoot, settle_s


def springcam_compile(title, events, duration_s,
                      width=1920, height=1080,
                      source_width=None,
                      source_height=None, fps=30,
                      idle_threshold_s=1.2,
                      idle_speed=4.0, stiffness=90.0,
                      damping_ratio=0.9, zoom=1.8):
    """Compile one idle-speedup + spring-camera edit.

    ``events`` is [{t_s, kind click|key|move, x, y,
    label, key, caption}] over ``duration_s`` of
    source. Gaps longer than ``idle_threshold_s`` play
    the excess at ``idle_speed``; clicks cluster
    (<=1.5s and <=400px apart) into camera targets at
    ``zoom``; centre/scale chase targets through a
    second-order spring (``stiffness``,
    ``damping_ratio``) integrated per output frame,
    with overshoot/settle/travel measured. Key events
    become keystroke chips. Structural problems raise
    ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("springcam title required")
    width = _num(width, "width")
    height = _num(height, "height")
    source_w = _num(
        width if source_width is None else source_width,
        "source_width")
    source_h = _num(
        height if source_height is None
        else source_height, "source_height")
    fps = _num(fps, "fps")
    duration = _num(duration_s, "duration_s")
    threshold = _num(idle_threshold_s, "idle_threshold_s")
    speed = _num(idle_speed, "idle_speed")
    stiff = _num(stiffness, "stiffness")
    zeta = _num(damping_ratio, "damping_ratio")
    zoom = _num(zoom, "zoom")
    if min(width, height, source_w, source_h, fps,
           duration) <= 0:
        raise ValueError("canvas/source/fps/duration invalid")
    if threshold < 0 or speed < 1.0:
        raise ValueError("idle threshold/speed invalid")
    if stiff <= 0 or zeta <= 0:
        raise ValueError("spring stiffness/damping invalid")
    if zoom < 1.0:
        raise ValueError("zoom below 1")
    parsed = _parse_events(events, duration,
                           source_w, source_h)
    segments, idle_spans, total_out, to_output, \
        to_source = _retime(parsed, duration,
                            threshold, speed)
    frames_total = int(round(total_out * fps))
    if frames_total > SPRINGCAM_MAX_FRAMES:
        raise ValueError("springcam longer than %d frames"
                         % SPRINGCAM_MAX_FRAMES)
    for event in parsed:
        event["output_t_s"] = round(
            to_output(event["t_s"]), 6)
    clicks = [e for e in parsed if e["kind"] == "click"]
    keys = [e for e in parsed if e["kind"] == "key"]
    targets = _targets(clicks, zoom)
    path, travel, peak_speed, overshoot, settle_s = \
        _spring_path(targets, frames_total, fps,
                     source_w, source_h, stiff, zeta,
                     to_source)
    captioned = 0.0
    fast_captions = []
    for pos, event in enumerate(parsed):
        if not event["caption"]:
            continue
        nxt = (parsed[pos + 1]["output_t_s"]
               if pos + 1 < len(parsed) else total_out)
        span = min(max(nxt - event["output_t_s"], 0.0), 3.0)
        captioned += span
        if span > 0 and len(
                event["caption"].split()) / span > 4.0:
            fast_captions.append(event["id"])
    out = {
        "title": title, "width": width,
        "height": height, "source_width": source_w,
        "source_height": source_h, "fps": fps,
        "duration_s": round(duration, 6),
        "idle_threshold_s": threshold,
        "idle_speed": speed, "stiffness": stiff,
        "damping_ratio": zeta, "zoom": round(zoom, 6),
        "events": parsed, "segments": segments,
        "idle_spans": idle_spans, "targets": targets,
        "key_chips": [{"id": e["id"], "key": e["key"],
                       "output_t_s": e["output_t_s"]}
                      for e in keys],
        "camera_path": path,
        "stats": {
            "events": len(parsed),
            "clicks": len(clicks), "keys": len(keys),
            "targets": len(targets),
            "frames": frames_total,
            "source_duration_s": round(duration, 6),
            "output_duration_s": round(total_out, 6),
            "saved_s": round(duration - total_out, 6),
            "speedup_ratio": round(
                duration / total_out, 6) if total_out else 0.0,
            "idle_spans": len(idle_spans),
            "idle_total_s": round(sum(
                s["idle_s"] for s in idle_spans), 6),
            "longest_idle_output_s": max(
                (s["output_s"] for s in idle_spans),
                default=0.0),
            "camera_travel_px": round(travel, 3),
            "peak_speed_px_s": round(peak_speed, 3),
            "overshoot_ratio": round(max(overshoot, 0.0), 6),
            "settle_s": round(settle_s, 6),
            "scale_max": max((p["scale"] for p in path),
                             default=1.0),
            "caption_coverage": round(
                captioned / total_out, 6) if total_out else 0.0,
            "outside": [e["id"] for e in parsed
                        if not e["inside"]],
            "unlabelled_clicks": [
                e["id"] for e in clicks if not e["label"]],
            "keyless_keys": [e["id"] for e in keys
                             if not e["key"]],
            "fast_captions": fast_captions,
            "no_clicks": not clicks,
            "no_keys": not keys,
            "excessive_speedup": bool(speed > 8.0),
            "excessive_zoom": bool(zoom > 3.0),
            "underdamped": bool(zeta < 0.7),
            "fast_camera": bool(peak_speed > 2500.0)}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def springcam_at(title, events, duration_s, time_s,
                 width=1920, height=1080,
                 source_width=None, source_height=None,
                 fps=30, idle_threshold_s=1.2,
                 idle_speed=4.0, stiffness=90.0,
                 damping_ratio=0.9, zoom=1.8):
    """Camera at output ``time_s``: source time after
    idle retiming, active target, spring centre/
    scale/crop/speed. Out-of-range raises."""
    req = springcam_compile(
        title, events, duration_s, width, height,
        source_width, source_height, fps,
        idle_threshold_s, idle_speed, stiffness,
        damping_ratio, zoom)
    t = _num(time_s, "output time")
    total = req["stats"]["output_duration_s"]
    if t < 0 or t >= total:
        raise ValueError(
            "time %ss outside output 0..%ss" % (t, total))
    frame = min(int(round(t * fps)),
                len(req["camera_path"]) - 1)
    point = req["camera_path"][frame]
    return {"time_s": round(t, 6), "frame": frame,
            "source_t_s": point["source_t"],
            "target": point["target"],
            "camera_centre": point["camera_centre"],
            "scale": point["scale"],
            "speed_px_s": point["speed_px_s"],
            "crop_rect": point["crop_rect"]}


def springcam_chapters_text(title, events, duration_s,
                            width=1920, height=1080,
                            source_width=None,
                            source_height=None, fps=30,
                            idle_threshold_s=1.2,
                            idle_speed=4.0,
                            stiffness=90.0,
                            damping_ratio=0.9, zoom=1.8):
    """ffmetadata chapters from labelled targets."""
    req = springcam_compile(
        title, events, duration_s, width, height,
        source_width, source_height, fps,
        idle_threshold_s, idle_speed, stiffness,
        damping_ratio, zoom)
    lines = [";FFMETADATA1", "title=%s" % req["title"]]
    targets = req["targets"]
    for pos, target in enumerate(targets):
        if not target["label"]:
            continue
        end = (targets[pos + 1]["output_t_s"]
               if pos + 1 < len(targets)
               else req["stats"]["output_duration_s"])
        lines += ["[CHAPTER]", "TIMEBASE=1/1000",
                  "START=%d" % int(round(
                      target["output_t_s"] * 1000)),
                  "END=%d" % int(round(end * 1000)),
                  "title=%s" % target["label"]]
    return "\n".join(lines) + "\n"


def springcam_manifest_text(title, events, duration_s,
                            width=1920, height=1080,
                            source_width=None,
                            source_height=None, fps=30,
                            idle_threshold_s=1.2,
                            idle_speed=4.0,
                            stiffness=90.0,
                            damping_ratio=0.9, zoom=1.8):
    """Camera manifest: retime segments, targets,
    key chips and one camera line per second."""
    req = springcam_compile(
        title, events, duration_s, width, height,
        source_width, source_height, fps,
        idle_threshold_s, idle_speed, stiffness,
        damping_ratio, zoom)
    st = req["stats"]
    lines = ["# springcam %s source %.3fs -> output "
             "%.3fs (saved %.3fs, %.2fx) idle>%gs @%gx "
             "spring k=%g zeta=%g zoom %.2fx sha %s"
             % (req["title"], st["source_duration_s"],
                st["output_duration_s"], st["saved_s"],
                st["speedup_ratio"],
                req["idle_threshold_s"], req["idle_speed"],
                req["stiffness"], req["damping_ratio"],
                req["zoom"], req["sha256"][:16])]
    for seg in req["segments"]:
        lines.append(
            "segment source %.3f..%.3f -> output "
            "%.3f..%.3f idle %.3fs saved %.3fs"
            % (seg["source_start_s"], seg["source_end_s"],
               seg["output_start_s"], seg["output_end_s"],
               seg["idle_s"], seg["saved_s"]))
    for target in req["targets"]:
        lines.append(
            "target %s t=%.3f centre %g,%g scale %.2fx "
            "clicks %s %s"
            % (target["id"], target["output_t_s"],
               target["x"], target["y"], target["scale"],
               ",".join(target["clicks"]),
               target["label"]))
    for chip in req["key_chips"]:
        lines.append("key %s t=%.3f %s"
                     % (chip["id"], chip["output_t_s"],
                        chip["key"]))
    step = max(1, int(round(fps)))
    for point in req["camera_path"][::step]:
        lines.append(
            "t %.3f source %.3f target %s scale %.2fx "
            "speed %.0fpx/s"
            % (point["t"], point["source_t"],
               point["target"], point["scale"],
               point["speed_px_s"]))
    return "\n".join(lines) + "\n"


def springcam_png_bytes(title, events, duration_s,
                        width=1920, height=1080,
                        source_width=None,
                        source_height=None, fps=30,
                        idle_threshold_s=1.2,
                        idle_speed=4.0, stiffness=90.0,
                        damping_ratio=0.9, zoom=1.8):
    """Contact sheet: retime bar, targets, spring path."""
    from PIL import Image, ImageDraw
    req = springcam_compile(
        title, events, duration_s, width, height,
        source_width, source_height, fps,
        idle_threshold_s, idle_speed, stiffness,
        damping_ratio, zoom)
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    st = req["stats"]
    draw.text((30, 20), "springcam %s: source %.1fs -> "
              "output %.1fs saved %.1fs (%.2fx)"
              % (req["title"], st["source_duration_s"],
                 st["output_duration_s"], st["saved_s"],
                 st["speedup_ratio"]),
              fill=(240, 240, 245))
    total = max(st["source_duration_s"], 1e-9)
    for seg in req["segments"]:
        x0 = 30 + seg["source_start_s"] / total * 1040
        x1 = 30 + seg["source_end_s"] / total * 1040
        colour = (232, 179, 75) if seg["idle_s"] else \
            (95, 143, 209)
        draw.rectangle([x0, 60, x1, 92], fill=colour)
    draw.text((30, 100), "source timeline (amber = "
              "idle sped up %gx)" % req["idle_speed"],
              fill=(180, 180, 195))
    sx = 640.0 / req["source_width"]
    sy = 360.0 / req["source_height"]
    draw.rectangle([30, 140, 670, 500],
                   fill=(38, 44, 66),
                   outline=(95, 143, 209), width=2)
    pts = [(30 + p["camera_centre"][0] * sx,
            140 + p["camera_centre"][1] * sy)
           for p in req["camera_path"][::3]]
    if len(pts) > 1:
        draw.line(pts, fill=(95, 209, 201), width=2)
    for target in req["targets"]:
        cx = 30 + target["x"] * sx
        cy = 140 + target["y"] * sy
        draw.ellipse([cx - 9, cy - 9, cx + 9, cy + 9],
                     fill=(232, 95, 95),
                     outline=(240, 240, 245))
        draw.text((cx + 12, cy - 6),
                  target["label"] or target["id"],
                  fill=(240, 240, 245))
    lines = [
        "targets %d clicks %d keys %d idle spans %d"
        % (st["targets"], st["clicks"], st["keys"],
           st["idle_spans"]),
        "travel %.0fpx peak %.0fpx/s overshoot %.1f%%"
        % (st["camera_travel_px"], st["peak_speed_px_s"],
           100 * st["overshoot_ratio"]),
        "settle %.2fs scale max %.2fx captions %.0f%%"
        % (st["settle_s"], st["scale_max"],
           100 * st["caption_coverage"]),
        "spring k=%g zeta=%g zoom %.2fx"
        % (req["stiffness"], req["damping_ratio"],
           req["zoom"]),
        "springcam sha %s" % req["sha256"][:16]]
    y = 160
    for line in lines:
        draw.text((700, y), line, fill=(180, 240, 200))
        y += 30
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def springcam_svg_text(title, events, duration_s,
                       width=1920, height=1080,
                       source_width=None,
                       source_height=None, fps=30,
                       idle_threshold_s=1.2,
                       idle_speed=4.0, stiffness=90.0,
                       damping_ratio=0.9, zoom=1.8):
    """Retime/spring timeline as SVG."""
    req = springcam_compile(
        title, events, duration_s, width, height,
        source_width, source_height, fps,
        idle_threshold_s, idle_speed, stiffness,
        damping_ratio, zoom)
    st = req["stats"]
    total = max(st["source_duration_s"], 1e-9)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="900" height="420">',
             '<rect width="100%%" height="100%%" '
             'fill="#181820"/>']
    for seg in req["segments"]:
        x = 20 + seg["source_start_s"] / total * 860
        w = (seg["source_end_s"]
             - seg["source_start_s"]) / total * 860
        fill = "#e8b34b" if seg["idle_s"] else "#5f8fd1"
        parts.append(
            '<rect x="%.1f" y="40" width="%.1f" '
            'height="34" fill="%s"/>' % (x, w, fill))
    sx = 860.0 / req["source_width"]
    sy = 240.0 / req["source_height"]
    pts = " ".join(
        "%.1f,%.1f" % (20 + p["camera_centre"][0] * sx,
                       110 + p["camera_centre"][1] * sy)
        for p in req["camera_path"][::3])
    parts.append('<polyline points="%s" fill="none" '
                 'stroke="#5fd1c9" stroke-width="2"/>'
                 % pts)
    for target in req["targets"]:
        cx = 20 + target["x"] * sx
        cy = 110 + target["y"] * sy
        parts.append(
            '<circle cx="%.1f" cy="%.1f" r="8" '
            'fill="#e85f5f"/>' % (cx, cy))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="#f0f0f5" '
            'font-size="13">%s</text>'
            % (cx + 12, cy + 4,
               target["label"] or target["id"]))
    parts.append(
        '<text x="10" y="400" fill="#b4b4c3" '
        'font-size="13">springcam %s: %.1fs -> %.1fs '
        'saved %.1fs, travel %.0fpx, overshoot %.1f%%, '
        'settle %.2fs</text>'
        % (req["title"], st["source_duration_s"],
           st["output_duration_s"], st["saved_s"],
           st["camera_travel_px"],
           100 * st["overshoot_ratio"], st["settle_s"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "source_width": d.get("source_width"),
            "source_height": d.get("source_height"),
            "fps": d.get("fps", 30),
            "idle_threshold_s": d.get(
                "idle_threshold_s", 1.2),
            "idle_speed": d.get("idle_speed", 4.0),
            "stiffness": d.get("stiffness", 90.0),
            "damping_ratio": d.get("damping_ratio", 0.9),
            "zoom": d.get("zoom", 1.8)}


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
        add("springcam-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("springcam-licence", "error",
            "licence %r is not MIT" % (d.get("licence"),),
            "declare MIT; the screenstudio-alternative "
            "host stays outside, no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = springcam_compile(
            d.get("title"), d.get("events"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("springcam-invalid-input", "error", str(exc),
            "declare an event log the spring can hold",
            "retimed")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"events": st["events"],
                 "frames": st["frames"],
                 "output_duration_s":
                     st["output_duration_s"],
                 "targets": st["targets"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["outside"],
             "springcam-event-outside", "error",
             "event outside source: %s" % (st["outside"],),
             "keep event x/y inside the source",
             "clustered"),
            (st["no_clicks"],
             "springcam-no-clicks", "error",
             "no clicks; no camera targets",
             "declare clicks or drop the spring camera",
             "clustered"),
            (st["excessive_speedup"],
             "springcam-excessive-speedup", "error",
             "idle speed %gx over 8x" % proof["idle_speed"],
             "cap idle speedup at 8x; motion strobes",
             "retimed"),
            (st["overshoot_ratio"] > 0.25,
             "springcam-overshoot", "error",
             "spring overshoot %.1f%% over 25%%"
             % (100 * st["overshoot_ratio"]),
             "raise damping_ratio toward 1.0", "sprung"),
            (st["caption_coverage"] < 0.5,
             "springcam-caption-coverage", "error",
             "captions cover only %.0f%% of output"
             % (100 * st["caption_coverage"]),
             "caption at least half the output",
             "captioned"),
            (st["unlabelled_clicks"],
             "springcam-unlabelled-click", "warning",
             "click(s) with no label: %s"
             % (st["unlabelled_clicks"],),
             "label clicks for chapters", "clustered"),
            (st["no_keys"],
             "springcam-no-keys", "warning",
             "no key events; no keystroke chips",
             "declare keys or accept none", "clustered"),
            (st["keyless_keys"],
             "springcam-keyless-key", "warning",
             "key event(s) with no key: %s"
             % (st["keyless_keys"],),
             "name the key for its chip", "clustered"),
            (st["longest_idle_output_s"] > 2.0,
             "springcam-long-idle", "warning",
             "longest idle still %.1fs on output"
             % st["longest_idle_output_s"],
             "raise idle_speed or trim the gap",
             "retimed"),
            (st["underdamped"],
             "springcam-underdamped", "warning",
             "damping_ratio %g under 0.7"
             % proof["damping_ratio"],
             "raise damping; camera will wobble",
             "sprung"),
            (st["excessive_zoom"],
             "springcam-excessive-zoom", "warning",
             "zoom %.2fx over 3x" % proof["zoom"],
             "lower the zoom; pixels will show",
             "sprung"),
            (st["fast_camera"],
             "springcam-fast-camera", "warning",
             "peak camera speed %.0fpx/s over 2500"
             % st["peak_speed_px_s"],
             "soften stiffness or move targets nearer",
             "sprung"),
            (st["fast_captions"],
             "springcam-fast-caption", "warning",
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
                add("springcam-rendered-mismatch", "error",
                    "rendered edit differs from "
                    "springcam_compile output",
                    "ship springcam_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SPRINGCAM_STATUSES:
        add("springcam-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("springcam-output-failed", "error",
            "springcam marked failed",
            "recompile the edit; do not ship", "declared")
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
                "code": "springcam-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "springcam-accept-unknown-code",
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
        raise ValueError("springcam bundle must be a dict")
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


def springcam_plan(d):
    """Plan the idle-speedup/spring-camera gate. ``d``
    is {"board": {"name"}, "licence": "MIT", "title",
    "events", "duration_s", "width", "height",
    "source_width", "source_height", "fps",
    "idle_threshold_s", "idle_speed", "stiffness",
    "damping_ratio", "zoom",
    "rendered": <springcam_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("springcam", _normalise,
                      _evaluate, d)


def springcam_check(plan):
    """Validate a :func:`springcam_plan` dict; findings
    are re-derived, never trusted from the plan."""
    return _gate_check("springcam", "a", _evaluate,
                       springcam_coverage, plan)


def springcam_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(springcam_check,
                        springcam_text, plan)


def springcam_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("springcam", springcam_check,
                      plan)


def springcam_coverage():
    """The six idle-speedup/spring-camera guarantees,
    all enforced, plus honest pipeline coverage: this
    module retimes idle spans, clusters clicks,
    springs the camera and compiles chapters/manifest
    itself; the screenstudio-alternative host that
    inspired the shape and any recording or MP4
    render stay outside."""
    return {"total": len(SPRINGCAM_GUARANTEES),
            "enforced": len(SPRINGCAM_GUARANTEES),
            "guarantees": [g[0]
                           for g in SPRINGCAM_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "board, MIT licence"},
                {"stage": "retimed", "status": "covered",
                 "note": "idle speedup mapping"},
                {"stage": "clustered", "status": "covered",
                 "note": "click targets, key chips"},
                {"stage": "sprung", "status": "covered",
                 "note": "spring overshoot/settle"},
                {"stage": "captioned", "status": "covered",
                 "note": "coverage on output"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, events,
    duration_s} فيُجمَّع التحرير هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "springcam needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or not bundle.get("events") \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "springcam needs rendered, or "
                "title+events+duration_s")
        bundle["rendered"] = springcam_compile(
            bundle["title"], bundle["events"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = springcam_report(springcam_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة كاميرا النابض وتسريع الخمول: سجل "
        "أحداث خام يُعاد توقيته بتسريع فائض الخمول، "
        "والنقرات تُجمَّع بالزمن والمسافة أهداف "
        "كاميرا يطاردها مركزها ومقياسها بنابض درجة "
        "ثانية يُكامَل لكل إطار فيُقاس التجاوز "
        "والاستقرار والسفر وذروة السرعة، ورقائق "
        "مفاتيح وتغطية تعليقات على المخرجات، وورقة "
        "PNG وخط SVG زمني وفصول ffmetadata وبيان "
        "كاميرا قبل الشحن",
        "board{name}, licence, title, events, "
        "duration_s, width?, height?, source_width?, "
        "source_height?, fps?, idle_threshold_s?, "
        "idle_speed?, stiffness?, damping_ratio?, "
        "zoom?, rendered? | title+events+duration_s, "
        "accepted?"),
}
