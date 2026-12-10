"""بوابة كاميرا وبقعة ضوء التسجيل الشاشي (film.autokast).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``autokast`` في القلم الحي: أحداث مؤشر
(حركة/نقر/مفتاح/تمرير) تُرتَّب زمنيًا ويُقاس سفر
المؤشر وسرعته، وكاميرا ملساء تتبع المؤشر وتكبّر
عند النشاط وتخبو عند الخمول وقصّها يُحصر داخل
الإطار كل إطار، وبقعة ضوء تتبع المؤشر وتموّجات
النقر وتراكبات المفاتيح مؤقَّتة والنقر بلا عنوان
يُسمّى، وتغطية تعليقات الأحداث تُقاس، وورقة PNG
ومسار كاميرا SVG وفصول ffmetadata وبيان قصّ
ffmpeg تُجمَّع حتميًا وتُهشَّم.
فكرة مضيف autokast مدروسة منها (رخصة BSD-3-Clause
كما دوّنها القلم؛ المضيف نفسه غير مضمّن ولا أي
رندر MP4) — عقد فقط، لا مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.aidemo`` إعادة تشغيل خطوات ستوري بورد
بمؤشر مستوفى وتكبير حول أهداف معلنة،
و``film.demoreel`` مقاطع مسجّلة مقصوصة ومسرَّعة،
و``film.demostudio`` ديمو مسرود؛ لا شيء قبلها
حوّل أحداث مؤشر خام إلى مسار كاميرا ملساء وبقعة
ضوء وتموّجات لكل إطار.

- :func:`autokast_compile` تجميع المسار وقياسه.
- :func:`autokast_at` حالة الكاميرا عند زمن.
- :func:`autokast_png_bytes` ورقة اتصال PNG.
- :func:`autokast_svg_text` مسار كاميرا SVG.
- :func:`autokast_chapters_text` فصول ffmetadata.
- :func:`autokast_manifest_text` بيان قصّ ffmpeg.
- البوابة ``autokast_plan/check/report/text/coverage``
  تحكم على الحزمة {board, licence, title, events,
  width, height, fps, duration_s, zoom,
  spotlight_radius, smoothing, rendered, status,
  accepted} بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مسجّل الشاشة وأي رندر MP4 يبقون خارجًا؛
البوابة تجمّع الأحداث المعلنة هنا محليًا وتحكم
عليها.
"""

import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text

CAPABILITY = "film.autokast"

AUTOKAST_GUARANTEES = (
    ("declared", "screencast declared; licence "
     "BSD-3-Clause (autokast host stays outside, "
     "no code copied)"),
    ("tracked", "cursor events replay in time order; "
     "travel, speed, clicks, keys and scrolls measured; "
     "outside positions block"),
    ("camera", "smoothed camera follows the cursor and "
     "zooms on activity, easing out when idle; crop "
     "clamped inside the frame every frame"),
    ("spotlight", "spotlight disc follows the cursor; "
     "click ripples and key overlays timed; unlabelled "
     "clicks named"),
    ("captioned", "event captions cover the active "
     "timeline; coverage and reading speed measured"),
    ("rendered", "contact sheet, SVG camera path, "
     "chapters and ffmpeg crop manifest compiled "
     "deterministically and hashed; tampered blocks"),
)
AUTOKAST_STATUSES = ("completed", "failed")
AUTOKAST_MAX_EVENTS = 4096
AUTOKAST_MAX_FRAMES = 10800
AUTOKAST_KINDS = ("move", "click", "key", "scroll")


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


def _crop(cx, cy, scale):
    side = 1.0 / scale
    px = min(max(cx - side / 2.0, 0.0), 1.0 - side)
    py = min(max(cy - side / 2.0, 0.0), 1.0 - side)
    return {"x": round(px, 6), "y": round(py, 6),
            "w": round(side, 6), "h": round(side, 6)}


def autokast_compile(title, events, width=1280,
                     height=720, fps=30, duration_s=None,
                     zoom=1.6, spotlight_radius=0.18,
                     smoothing=0.12):
    """Compile cursor events into a camera/spotlight track.

    ``events`` is [{t, kind move/click/key/scroll, x, y,
    key, caption, label}] with x/y normalised 0..1. The
    camera centre/scale are smoothed per frame toward the
    cursor (zoom while active, easing to 1.0 after 2.5s
    idle), crop clamped in frame; spotlight, click
    ripples, key overlays, cursor travel/speed, idle
    spans and caption coverage are measured. Structural
    problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("autokast title required")
    width = _num(width, "width")
    height = _num(height, "height")
    fps = _num(fps, "fps")
    zoom = _num(zoom, "zoom")
    radius = _num(spotlight_radius, "spotlight_radius")
    smoothing = _num(smoothing, "smoothing")
    if width <= 0 or height <= 0 or fps <= 0:
        raise ValueError("frame/fps invalid")
    if zoom < 1.0 or not 0.0 < radius <= 1.0:
        raise ValueError("zoom/spotlight invalid")
    if not 0.0 < smoothing <= 1.0:
        raise ValueError("smoothing 0..1")
    if not isinstance(events, (list, tuple)) or not (
            1 <= len(events) <= AUTOKAST_MAX_EVENTS):
        raise ValueError(
            "events 1..%d" % AUTOKAST_MAX_EVENTS)
    parsed, prev_t, out_of_order = [], None, []
    for pos, raw in enumerate(events):
        if not isinstance(raw, dict):
            raise ValueError("event %d must be a dict" % pos)
        t = _num(raw.get("t"), "event t")
        if t < 0:
            raise ValueError("event %d t negative" % pos)
        kind = str(raw.get("kind") or "").strip().lower()
        if kind not in AUTOKAST_KINDS:
            raise ValueError(
                "event %d kind %r" % (pos, kind))
        x = _num(raw.get("x", 0.5), "event x")
        y = _num(raw.get("y", 0.5), "event y")
        if prev_t is not None and t < prev_t:
            out_of_order.append(pos)
        prev_t = max(prev_t or 0.0, t)
        parsed.append({
            "index": pos, "t": round(t, 6), "kind": kind,
            "x": x, "y": y,
            "inside": bool(0.0 <= x <= 1.0
                           and 0.0 <= y <= 1.0),
            "key": str(raw.get("key") or "").strip(),
            "caption": str(raw.get("caption")
                           or "").strip(),
            "label": str(raw.get("label") or "").strip()})
    ordered = sorted(parsed,
                     key=lambda e: (e["t"], e["index"]))
    last_t = ordered[-1]["t"]
    duration = (_num(duration_s, "duration_s")
                if duration_s is not None
                else last_t + 1.0)
    if duration <= last_t:
        raise ValueError("duration must pass last event")
    frames = int(round(duration * fps))
    if frames > AUTOKAST_MAX_FRAMES:
        raise ValueError("autokast longer than %d frames"
                         % AUTOKAST_MAX_FRAMES)
    travel, max_speed, prev = 0.0, 0.0, None
    for ev in ordered:
        if prev is not None:
            dist = math.hypot(
                (ev["x"] - prev["x"]) * width,
                (ev["y"] - prev["y"]) * height)
            travel += dist
            dt = ev["t"] - prev["t"]
            if dt > 0:
                max_speed = max(max_speed, dist / dt)
        prev = ev
    clicks = [e for e in ordered if e["kind"] == "click"]
    keys = [e for e in ordered if e["kind"] == "key"]
    scrolls = [e for e in ordered
               if e["kind"] == "scroll"]
    ripples = [{"t": e["t"], "x": e["x"], "y": e["y"],
                "label": e["label"],
                "end_s": round(e["t"] + 0.6, 6),
                "frame": int(round(e["t"] * fps))}
               for e in clicks]
    overlays = [{"t": e["t"], "key": e["key"],
                 "end_s": round(e["t"] + 1.2, 6),
                 "frame": int(round(e["t"] * fps))}
                for e in keys if e["key"]]
    idle_spans, prev_t2 = [], 0.0
    for ev in ordered:
        if ev["t"] - prev_t2 > 3.0:
            idle_spans.append({
                "start_s": round(prev_t2, 6),
                "end_s": ev["t"],
                "duration_s": round(ev["t"] - prev_t2, 6)})
        prev_t2 = max(prev_t2, ev["t"])
    if duration - prev_t2 > 3.0:
        idle_spans.append({
            "start_s": round(prev_t2, 6),
            "end_s": round(duration, 6),
            "duration_s": round(duration - prev_t2, 6)})
    captioned_until, captioned = 0.0, 0.0
    for ev in ordered:
        if ev["caption"]:
            end = min(duration, ev["t"] + 2.5)
            start = max(ev["t"], captioned_until)
            if end > start:
                captioned += end - start
                captioned_until = end
    path, cx, cy, scale = [], 0.5, 0.5, 1.0
    cam_travel, ei = 0.0, 0
    cursor = ordered[0]
    last_active = ordered[0]["t"]
    for frame in range(frames):
        t = frame / fps
        while ei < len(ordered) and ordered[ei]["t"] <= t:
            cursor = ordered[ei]
            last_active = ordered[ei]["t"]
            ei += 1
        active = (t - last_active) <= 2.5
        want = zoom if active else 1.0
        tx = cursor["x"] if active else 0.5
        ty = cursor["y"] if active else 0.5
        ncx = cx + smoothing * (tx - cx)
        ncy = cy + smoothing * (ty - cy)
        cam_travel += math.hypot(
            (ncx - cx) * width, (ncy - cy) * height)
        cx, cy = ncx, ncy
        scale += smoothing * (want - scale)
        path.append({
            "frame": frame, "t": round(t, 6),
            "cx": round(cx, 6), "cy": round(cy, 6),
            "scale": round(scale, 6),
            "cursor_x": cursor["x"],
            "cursor_y": cursor["y"],
            "crop": _crop(cx, cy, scale)})
    out = {
        "title": title, "width": width,
        "height": height, "fps": fps,
        "duration_s": round(duration, 6),
        "zoom": zoom, "spotlight_radius": radius,
        "smoothing": smoothing,
        "events": ordered, "ripples": ripples,
        "key_overlays": overlays, "camera_path": path,
        "stats": {
            "events": len(ordered),
            "clicks": len(clicks), "keys": len(keys),
            "scrolls": len(scrolls),
            "frames": frames,
            "duration_s": round(duration, 6),
            "cursor_travel_px": round(travel, 3),
            "max_cursor_speed_px_s": round(max_speed, 3),
            "camera_travel_px": round(cam_travel, 3),
            "max_scale": max(p["scale"] for p in path),
            "spotlight_area_fraction": round(
                math.pi * radius * radius
                * height / width, 6),
            "caption_coverage": round(
                captioned / duration, 6) if duration else 0.0,
            "outside": [e["index"] for e in ordered
                        if not e["inside"]],
            "out_of_order": out_of_order,
            "unlabelled_clicks": [
                e["index"] for e in clicks
                if not e["label"]],
            "keyless_keys": [e["index"] for e in keys
                             if not e["key"]],
            "idle_spans": idle_spans,
            "fast_cursor": bool(max_speed > 2500.0)}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def autokast_at(title, events, time_s, width=1280,
                height=720, fps=30, duration_s=None,
                zoom=1.6, spotlight_radius=0.18,
                smoothing=0.12):
    """Camera/spotlight state at ``time_s``: interpolated
    centre/scale/crop, cursor, active ripple/key overlay.
    Out-of-range raises."""
    req = autokast_compile(
        title, events, width, height, fps, duration_s,
        zoom, spotlight_radius, smoothing)
    t = _num(time_s, "screencast time")
    total = req["stats"]["duration_s"]
    if t < 0 or t >= total:
        raise ValueError(
            "time %ss outside screencast 0..%ss"
            % (t, total))
    path = req["camera_path"]
    pos = t * fps
    lo = min(int(pos), len(path) - 1)
    hi = min(lo + 1, len(path) - 1)
    frac = pos - lo
    a, b = path[lo], path[hi]

    def mix(name):
        return round(a[name] + frac * (b[name] - a[name]), 6)

    scale, cx, cy = mix("scale"), mix("cx"), mix("cy")
    return {
        "time_s": round(t, 6),
        "frame": int(round(t * fps)),
        "cx": cx, "cy": cy, "scale": scale,
        "cursor_x": a["cursor_x"],
        "cursor_y": a["cursor_y"],
        "spotlight": {"x": a["cursor_x"],
                      "y": a["cursor_y"],
                      "radius": req["spotlight_radius"]},
        "crop": _crop(cx, cy, scale),
        "ripple": next(
            (r for r in req["ripples"]
             if r["t"] <= t < r["end_s"]), None),
        "key_overlay": next(
            (k for k in req["key_overlays"]
             if k["t"] <= t < k["end_s"]), None)}


def autokast_chapters_text(title, events, width=1280,
                           height=720, fps=30,
                           duration_s=None, zoom=1.6,
                           spotlight_radius=0.18,
                           smoothing=0.12):
    """ffmetadata chapters from labelled clicks."""
    req = autokast_compile(
        title, events, width, height, fps, duration_s,
        zoom, spotlight_radius, smoothing)
    lines = [";FFMETADATA1", "title=%s" % req["title"]]
    for ripple in req["ripples"]:
        if not ripple["label"]:
            continue
        lines += ["[CHAPTER]", "TIMEBASE=1/1000",
                  "START=%d" % int(round(
                      ripple["t"] * 1000)),
                  "END=%d" % int(round(
                      req["stats"]["duration_s"] * 1000)),
                  "title=%s" % ripple["label"]]
    return "\n".join(lines) + "\n"


def autokast_manifest_text(title, events, width=1280,
                           height=720, fps=30,
                           duration_s=None, zoom=1.6,
                           spotlight_radius=0.18,
                           smoothing=0.12):
    """ffmpeg crop manifest: one crop line per second."""
    req = autokast_compile(
        title, events, width, height, fps, duration_s,
        zoom, spotlight_radius, smoothing)
    lines = ["# autokast %s %gx%g @%g fps, %.3fs, "
             "zoom %.2fx, sha %s"
             % (req["title"], req["width"], req["height"],
                req["fps"], req["stats"]["duration_s"],
                req["zoom"], req["sha256"][:16])]
    step = max(1, int(round(fps)))
    for point in req["camera_path"][::step]:
        crop = point["crop"]
        lines.append(
            "t %.3f crop x=%d y=%d w=%d h=%d scale %.3f"
            % (point["t"], round(crop["x"] * width),
               round(crop["y"] * height),
               round(crop["w"] * width),
               round(crop["h"] * height), point["scale"]))
    return "\n".join(lines) + "\n"


def autokast_png_bytes(title, events, width=1280,
                       height=720, fps=30, duration_s=None,
                       zoom=1.6, spotlight_radius=0.18,
                       smoothing=0.12):
    """Contact sheet: one card per click/key moment."""
    from PIL import Image, ImageDraw
    req = autokast_compile(
        title, events, width, height, fps, duration_s,
        zoom, spotlight_radius, smoothing)
    moments = [e for e in req["events"]
               if e["kind"] in ("click", "key")] or \
        req["events"][:1]
    cols = min(3, len(moments))
    rows = (len(moments) + cols - 1) // cols
    cell_w, cell_h = 360, 250
    img = Image.new("RGB", (cols * cell_w + 20,
                            rows * cell_h + 130),
                    (24, 24, 32))
    draw = ImageDraw.Draw(img)
    fills = [(95, 143, 209), (232, 95, 95),
             (127, 201, 127), (232, 179, 75),
             (209, 127, 191), (95, 209, 201)]
    for pos, ev in enumerate(moments):
        ox = 10 + (pos % cols) * cell_w
        oy = 10 + (pos // cols) * cell_h
        colour = fills[pos % len(fills)]
        draw.rectangle([ox, oy, ox + cell_w - 12,
                        oy + cell_h - 42],
                       fill=(38, 44, 66),
                       outline=colour, width=2)
        draw.text((ox + 12, oy + 10),
                  "%s %.1fs %s" % (
                      ev["kind"], ev["t"],
                      ev["label"] or ev["key"] or "-"),
                  fill=(240, 240, 245))
        state = autokast_at(
            title, events, min(ev["t"],
                               req["duration_s"] - 0.01),
            width, height, fps, duration_s, zoom,
            spotlight_radius, smoothing)
        crop = state["crop"]
        draw.rectangle(
            [ox + 30 + crop["x"] * (cell_w - 90),
             oy + 44 + crop["y"] * 96,
             ox + 30 + (crop["x"] + crop["w"])
             * (cell_w - 90),
             oy + 44 + (crop["y"] + crop["h"]) * 96],
            outline=(232, 179, 75), width=2)
        cx = ox + 30 + ev["x"] * (cell_w - 90)
        cy = oy + 44 + ev["y"] * 96
        r = req["spotlight_radius"] * 96
        draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                     outline=colour, width=2)
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5],
                     fill=colour)
        draw.text((ox + 12, oy + 150),
                  "camera %.2f,%.2f scale %.2fx" % (
                      state["cx"], state["cy"],
                      state["scale"]),
                  fill=(180, 240, 200))
        draw.text((ox + 12, oy + cell_h - 34),
                  ev["caption"][:48],
                  fill=(180, 180, 195))
    st = req["stats"]
    lines = [
        "autokast %s: %d events, %.1fs, %d frames @%g"
        % (req["title"], st["events"], st["duration_s"],
           st["frames"], req["fps"]),
        "clicks %d  keys %d  cursor %.0fpx  "
        "camera %.0fpx  max scale %.2fx"
        % (st["clicks"], st["keys"],
           st["cursor_travel_px"],
           st["camera_travel_px"], st["max_scale"]),
        "captions %.0f%%  idle spans %d"
        % (100 * st["caption_coverage"],
           len(st["idle_spans"])),
        "autokast sha %s" % req["sha256"][:16]]
    y = rows * cell_h + 18
    for line in lines:
        draw.text((30, y), line[:110],
                  fill=(180, 180, 195))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def autokast_svg_text(title, events, width=1280,
                      height=720, fps=30, duration_s=None,
                      zoom=1.6, spotlight_radius=0.18,
                      smoothing=0.12):
    """Cursor + camera path over the frame as SVG."""
    req = autokast_compile(
        title, events, width, height, fps, duration_s,
        zoom, spotlight_radius, smoothing)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="900" height="560">',
             '<rect width="100%%" height="100%%" '
             'fill="#181820"/>',
             '<rect x="20" y="20" width="860" '
             'height="484" fill="#262c42"/>']
    step = max(1, len(req["camera_path"]) // 120)
    cam = " ".join(
        "%.1f,%.1f" % (20 + p["cx"] * 860,
                       20 + p["cy"] * 484)
        for p in req["camera_path"][::step])
    parts.append(
        '<polyline points="%s" fill="none" '
        'stroke="#e8b34b" stroke-width="2"/>' % cam)
    cur = " ".join(
        "%.1f,%.1f" % (20 + e["x"] * 860,
                       20 + e["y"] * 484)
        for e in req["events"])
    parts.append(
        '<polyline points="%s" fill="none" '
        'stroke="#5f8fd1" stroke-width="2"/>' % cur)
    for ripple in req["ripples"]:
        parts.append(
            '<circle cx="%.1f" cy="%.1f" r="%.1f" '
            'fill="none" stroke="#e85f5f" '
            'stroke-width="2"/>'
            % (20 + ripple["x"] * 860,
               20 + ripple["y"] * 484,
               req["spotlight_radius"] * 484))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="#f0f0f5" '
            'font-size="13">%s</text>'
            % (28 + ripple["x"] * 860,
               16 + ripple["y"] * 484,
               ripple["label"] or "click"))
    st = req["stats"]
    parts.append(
        '<text x="10" y="540" fill="#b4b4c3" '
        'font-size="13">autokast %s: %d events, %.1fs, '
        '%d clicks, max scale %.2fx</text>'
        % (req["title"], st["events"], st["duration_s"],
           st["clicks"], st["max_scale"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"width": d.get("width", 1280),
            "height": d.get("height", 720),
            "fps": d.get("fps", 30),
            "duration_s": d.get("duration_s"),
            "zoom": d.get("zoom", 1.6),
            "spotlight_radius": d.get(
                "spotlight_radius", 0.18),
            "smoothing": d.get("smoothing", 0.12)}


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
        add("autokast-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence not in ("bsd-3-clause", "bsd-3"):
        add("autokast-licence", "error",
            "licence %r is not BSD-3-Clause"
            % (d.get("licence"),),
            "declare BSD-3-Clause; the autokast host "
            "stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = autokast_compile(
            d.get("title"), d.get("events"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("autokast-invalid-input", "error", str(exc),
            "declare events the track can hold",
            "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"events": st["events"],
                 "frames": st["frames"],
                 "duration_s": st["duration_s"],
                 "clicks": st["clicks"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["outside"], "autokast-cursor-outside",
             "error",
             "cursor event(s) outside frame: %s"
             % (st["outside"],),
             "keep cursor inside 0..1", "tracked"),
            (st["clicks"] == 0, "autokast-no-clicks",
             "error",
             "screencast has no clicks to spotlight",
             "click what the viewer must see",
             "spotlight"),
            (st["caption_coverage"] < 0.5,
             "autokast-caption-coverage", "error",
             "captions cover only %.0f%% of the cast"
             % (100 * st["caption_coverage"],),
             "caption at least half the cast",
             "captioned"),
            (st["out_of_order"], "autokast-out-of-order",
             "warning",
             "event(s) out of time order: %s"
             % (st["out_of_order"],),
             "record events in time order", "tracked"),
            (st["unlabelled_clicks"],
             "autokast-unlabelled-click", "warning",
             "click(s) with no label: %s"
             % (st["unlabelled_clicks"],),
             "label every click for chapters",
             "spotlight"),
            (st["keyless_keys"], "autokast-keyless-key",
             "warning",
             "key event(s) with no key: %s"
             % (st["keyless_keys"],),
             "name the key for the overlay",
             "spotlight"),
            (st["idle_spans"], "autokast-idle", "warning",
             "%d idle span(s) over 3s"
             % len(st["idle_spans"]),
             "trim idle time or narrate it", "camera"),
            (st["fast_cursor"], "autokast-fast-cursor",
             "warning",
             "cursor peaks at %.0f px/s"
             % st["max_cursor_speed_px_s"],
             "glide the cursor; do not teleport",
             "tracked"),
            (st["keys"] == 0, "autokast-no-keys",
             "warning", "no keystrokes shown",
             "show keys when typing matters",
             "spotlight"),
        ]
        for hit, code, severity, message, hint, guar \
                in checks:
            if hit:
                add(code, severity, message, hint, guar)
        if complete:
            if rendered != proof:
                add("autokast-rendered-mismatch", "error",
                    "rendered cast differs from "
                    "autokast_compile output",
                    "ship autokast_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in AUTOKAST_STATUSES:
        add("autokast-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("autokast-output-failed", "error",
            "autokast marked failed",
            "recompile the cast; do not ship", "declared")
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
                "code": "autokast-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "autokast-accept-unknown-code",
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
        raise ValueError("autokast bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "events": d.get("events")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def autokast_plan(d):
    """Plan the camera/spotlight gate. ``d`` is
    {"board": {"name"}, "licence": "BSD-3-Clause",
    "title", "events", "width", "height", "fps",
    "duration_s", "zoom", "spotlight_radius",
    "smoothing", "rendered": <autokast_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("autokast", _normalise,
                      _evaluate, d)


def autokast_check(plan):
    """Validate an :func:`autokast_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "autokast":
        raise ValueError("not an autokast_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "autokast_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "autokast_verified": verified,
            "facts": facts,
            "coverage": autokast_coverage()}


def autokast_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(autokast_check,
                        autokast_text, plan)


def autokast_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("autokast", autokast_check, plan)


def autokast_coverage():
    """The six camera/spotlight guarantees, all enforced,
    plus honest pipeline coverage: the Pen compiles the
    smoothed camera path, spotlight, ripples, overlays,
    chapters and crop manifest itself; the screencast
    host that inspired the shape and any MP4 render stay
    outside."""
    return {"total": len(AUTOKAST_GUARANTEES),
            "enforced": len(AUTOKAST_GUARANTEES),
            "guarantees": [g[0]
                           for g in AUTOKAST_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "board, BSD-3-Clause licence"},
                {"stage": "tracked", "status": "covered",
                 "note": "cursor travel/speed measured"},
                {"stage": "camera", "status": "covered",
                 "note": "smoothed follow + zoom"},
                {"stage": "spotlight", "status": "covered",
                 "note": "disc, ripples, key overlays"},
                {"stage": "captioned", "status": "covered",
                 "note": "coverage measured"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, events}
    فيُجمَّع المسار هنا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "autokast needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or not bundle.get("events"):
            raise ValueError(
                "autokast needs rendered, or "
                "title+events")
        bundle["rendered"] = autokast_compile(
            bundle["title"], bundle["events"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = autokast_report(autokast_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة كاميرا وبقعة ضوء التسجيل الشاشي: "
        "أحداث مؤشر حركة/نقر/مفتاح/تمرير تُرتَّب "
        "زمنيًا ويُقاس سفر المؤشر وسرعته، وكاميرا "
        "ملساء تتبع المؤشر وتكبّر عند النشاط وتخبو "
        "عند الخمول وقصّها يُحصر داخل الإطار كل "
        "إطار، وبقعة ضوء تتبع المؤشر وتموّجات النقر "
        "وتراكبات المفاتيح مؤقَّتة والنقر بلا عنوان "
        "يُسمّى، وتغطية تعليقات الأحداث تُقاس، "
        "وورقة PNG ومسار كاميرا SVG وفصول "
        "ffmetadata وبيان قصّ ffmpeg قبل الشحن",
        "board{name}, licence, title, events, width?, "
        "height?, fps?, duration_s?, zoom?, "
        "spotlight_radius?, smoothing?, rendered? | "
        "title+events, accepted?"),
}
