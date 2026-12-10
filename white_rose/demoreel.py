"""بوابة ريل السيناريو المسجّل (film.demoreel).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``demoreel`` في القلم الحي: مقاطع سيناريو
مسجّلة (قصّ من المصدر + سرعة) تُبلّط خطًا زمنيًا
واحدًا للمخرجات بدقة الإطار، وعلامات الخط الزمني
تهبط عند أزمنة المخرجات، وإطارات التكبير المفتاحية
تُستوفى بتنعيم smoothstep وقصّها يُحصر داخل
الإطار، والتنبيهات تثبّت نصًا داخل الإطار، وتغطية
التعليقات وسرعة قراءتها وتداخلات المصدر وفجواته
تُقاس، وورقة PNG وخط SVG وفصول ffmetadata وبيان
مونتاج ffmpeg تُجمَّع حتميًا وتُهشَّم.
فكرة مضيف demoreel مدروسة منها (رخصة MIT كما
دوّنها القلم؛ المضيف نفسه غير مضمّن ولا أي رندر
MP4) — عقد فقط، لا مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.demostudio`` ديمو مسرود بمخطط ولقطة شاشة،
و``film.aidemo`` إعادة تشغيل خطوات متصفح بمؤشر،
و``film.animatic`` لوحات بكاميرا مستوفاة؛ لا شيء
قبلها جمّع مقاطع مسجّلة مقصوصة ومسرَّعة إلى ريل
بعلامات وتنبيهات وتكبير مفتاحي.

- :func:`demoreel_compile` تجميع الريل وقياسه.
- :func:`demoreel_at` حالة الخط الزمني عند زمن.
- :func:`demoreel_png_bytes` ورقة اتصال PNG.
- :func:`demoreel_svg_text` خط زمني SVG.
- :func:`demoreel_chapters_text` فصول ffmetadata.
- :func:`demoreel_manifest_text` بيان مونتاج ffmpeg.
- البوابة ``demoreel_plan/check/report/text/coverage``
  تحكم على الحزمة {board, licence, title, segments,
  width, height, fps, rendered, status, accepted}
  بست ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مسجّل السيناريو وأي رندر MP4 يبقون
خارجًا؛ البوابة تجمّع المقاطع المعلنة هنا محليًا
وتحكم عليها.
"""

import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text

CAPABILITY = "film.demoreel"

DEMOREEL_GUARANTEES = (
    ("declared", "reel declared; licence MIT "
     "(demoreel host stays outside, no code copied)"),
    ("edited", "recorded scenario segments trim and "
     "speed-ramp into one output timeline; source "
     "overlaps and gaps measured"),
    ("marked", "every segment carries a timeline mark; "
     "a reel with no marks blocks, duplicate marks named"),
    ("zoomed", "zoom keyframes interpolate with crop "
     "clamped inside the frame; outside centres block"),
    ("called-out", "callouts pin text inside the frame; "
     "caption coverage and reading speed measured"),
    ("rendered", "contact sheet, SVG timeline, chapters "
     "and ffmpeg edit manifest compiled deterministically "
     "and hashed; tampered output blocks"),
)
DEMOREEL_STATUSES = ("completed", "failed")
DEMOREEL_MAX_SEGMENTS = 128
DEMOREEL_MAX_DURATION = 1800.0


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


def _crop(x, y, scale):
    """قصّ التكبير حول مركز، محصورًا داخل الإطار."""
    side = 1.0 / scale
    cx = min(max(x - side / 2.0, 0.0), 1.0 - side)
    cy = min(max(y - side / 2.0, 0.0), 1.0 - side)
    return {"x": round(cx, 6), "y": round(cy, 6),
            "w": round(side, 6), "h": round(side, 6)}


def _zoom_keys(raw, sid):
    keys = raw.get("zoom") or []
    if not isinstance(keys, (list, tuple)):
        raise ValueError("segment %s zoom list" % sid)
    out = []
    for key in keys:
        if not isinstance(key, dict):
            raise ValueError("segment %s zoom dict" % sid)
        at = _num(key.get("at", 0.0), "zoom at")
        x = _num(key.get("x", 0.5), "zoom x")
        y = _num(key.get("y", 0.5), "zoom y")
        scale = _num(key.get("scale", 1.0), "zoom scale")
        if not 0.0 <= at <= 1.0:
            raise ValueError("segment %s zoom at" % sid)
        if scale < 1.0:
            raise ValueError("segment %s zoom scale" % sid)
        out.append({
            "at": at, "x": x, "y": y, "scale": scale,
            "inside": bool(0.0 <= x <= 1.0
                           and 0.0 <= y <= 1.0),
            "crop": _crop(x, y, scale)})
    out.sort(key=lambda k: k["at"])
    return out


def _callout(raw, sid):
    callout = raw.get("callout")
    if callout is None:
        return None
    if not isinstance(callout, dict):
        raise ValueError("segment %s callout dict" % sid)
    out = {"text": str(callout.get("text") or "").strip(),
           "x": _num(callout.get("x", 0.5), "callout x"),
           "y": _num(callout.get("y", 0.5), "callout y")}
    out["inside"] = bool(0.0 <= out["x"] <= 1.0
                         and 0.0 <= out["y"] <= 1.0
                         and out["text"])
    return out


def demoreel_compile(title, segments, width=1280,
                     height=720, fps=30):
    """Compile a recorded scenario into an edited reel.

    ``segments`` is [{id, source_start, source_end,
    speed, mark, caption, zoom [{at, x, y, scale}],
    callout {text, x, y}}]. Each segment's output length
    is (source_end-source_start)/speed; segments tile the
    output timeline frame-accurately, marks land at output
    times, zoom keyframes interpolate, and source
    overlaps/gaps, callout placement and caption coverage
    are measured. Structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("demoreel title required")
    width = _num(width, "width")
    height = _num(height, "height")
    fps = _num(fps, "fps")
    if width <= 0 or height <= 0 or fps <= 0:
        raise ValueError("frame/fps invalid")
    if not isinstance(segments, (list, tuple)) or not (
            1 <= len(segments) <= DEMOREEL_MAX_SEGMENTS):
        raise ValueError(
            "segments 1..%d" % DEMOREEL_MAX_SEGMENTS)
    parsed, seen, start = [], set(), 0.0
    prev_end = None
    for pos, raw in enumerate(segments):
        if not isinstance(raw, dict):
            raise ValueError(
                "segment %d must be a dict" % pos)
        sid = str(raw.get("id") or "").strip()
        if not sid or sid in seen:
            raise ValueError(
                "segment id missing/duplicate: %r" % (sid,))
        seen.add(sid)
        src0 = _num(raw.get("source_start"), "source_start")
        src1 = _num(raw.get("source_end"), "source_end")
        if src0 < 0 or src1 <= src0:
            raise ValueError(
                "segment %s source range" % sid)
        speed = _num(raw.get("speed", 1.0), "speed")
        if speed <= 0:
            raise ValueError("segment %s speed" % sid)
        duration = (src1 - src0) / speed
        caption = str(raw.get("caption") or "").strip()
        parsed.append({
            "id": sid,
            "source_start": src0, "source_end": src1,
            "source_duration_s": round(src1 - src0, 6),
            "speed": speed,
            "start_s": round(start, 6),
            "duration_s": round(duration, 6),
            "end_s": round(start + duration, 6),
            "start_frame": int(round(start * fps)),
            "end_frame": int(
                round((start + duration) * fps)),
            "frames": int(round(duration * fps)),
            "mark": str(raw.get("mark") or "").strip(),
            "caption": caption,
            "caption_cps": round(
                len(caption) / duration, 3)
            if caption else 0.0,
            "zoom": _zoom_keys(raw, sid),
            "callout": _callout(raw, sid),
            "source_gap_s": round(src0 - prev_end, 6)
            if prev_end is not None else 0.0})
        prev_end = src1
        start += duration
    if start > DEMOREEL_MAX_DURATION:
        raise ValueError("demoreel longer than %ss"
                         % DEMOREEL_MAX_DURATION)
    marks = [{"segment": s["id"], "label": s["mark"],
              "time_s": s["start_s"],
              "frame": s["start_frame"]}
             for s in parsed if s["mark"]]
    labels = [m["label"] for m in marks]
    captioned = sum(s["duration_s"] for s in parsed
                    if s["caption"])
    out = {
        "title": title, "width": width,
        "height": height, "fps": fps,
        "segments": parsed, "marks": marks,
        "stats": {
            "segments": len(parsed),
            "source_duration_s": round(sum(
                s["source_duration_s"]
                for s in parsed), 6),
            "duration_s": round(start, 6),
            "frames": sum(s["frames"] for s in parsed),
            "marks": len(marks),
            "callouts": sum(1 for s in parsed
                            if s["callout"]),
            "max_zoom": max(
                [k["scale"] for s in parsed
                 for k in s["zoom"]] or [1.0]),
            "caption_coverage": round(
                captioned / start, 6) if start else 0.0,
            "source_overlaps": [
                s["id"] for s in parsed
                if s["source_gap_s"] < 0],
            "source_gaps": [
                s["id"] for s in parsed
                if s["source_gap_s"] > 0.001],
            "unmarked": [s["id"] for s in parsed
                         if not s["mark"]],
            "duplicate_marks": sorted(
                {label for label in labels
                 if labels.count(label) > 1}),
            "zoom_outside": [
                s["id"] for s in parsed
                if any(not k["inside"]
                       for k in s["zoom"])],
            "callout_outside": [
                s["id"] for s in parsed
                if s["callout"]
                and not s["callout"]["inside"]],
            "fast_segments": [s["id"] for s in parsed
                              if s["speed"] > 2.0],
            "slow_segments": [s["id"] for s in parsed
                              if s["speed"] < 0.5],
            "long_segments": [
                s["id"] for s in parsed
                if s["duration_s"] > 10.0],
            "no_callout": [s["id"] for s in parsed
                           if not s["callout"]],
            "fast_captions": [
                s["id"] for s in parsed
                if s["caption_cps"] > 25.0]}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def _zoom_at(seg, fraction):
    keys = seg["zoom"]
    if not keys:
        return {"x": 0.5, "y": 0.5, "scale": 1.0,
                "crop": {"x": 0.0, "y": 0.0,
                         "w": 1.0, "h": 1.0}}
    if fraction <= keys[0]["at"]:
        key = keys[0]
    elif fraction >= keys[-1]["at"]:
        key = keys[-1]
    else:
        key = keys[-1]
        for a, b in zip(keys, keys[1:]):
            if a["at"] <= fraction <= b["at"]:
                span = b["at"] - a["at"] or 1.0
                t = (fraction - a["at"]) / span
                eased = t * t * (3.0 - 2.0 * t)
                key = {
                    name: a[name] + eased
                    * (b[name] - a[name])
                    for name in ("x", "y", "scale")}
                break
    return {"x": round(key["x"], 6),
            "y": round(key["y"], 6),
            "scale": round(key["scale"], 6),
            "crop": _crop(key["x"], key["y"],
                          key["scale"])}


def demoreel_at(title, segments, time_s, width=1280,
                height=720, fps=30):
    """Timeline state at output ``time_s``: segment,
    source time (speed-mapped), frame, interpolated zoom
    and active callout/mark. Out-of-range raises."""
    req = demoreel_compile(title, segments, width,
                           height, fps)
    t = _num(time_s, "reel time")
    total = req["stats"]["duration_s"]
    if t < 0 or t >= total:
        raise ValueError(
            "time %ss outside reel 0..%ss" % (t, total))
    for seg in req["segments"]:
        if seg["start_s"] <= t < seg["end_s"]:
            offset = t - seg["start_s"]
            fraction = offset / seg["duration_s"]
            return {
                "time_s": round(t, 6),
                "segment": seg["id"],
                "mark": seg["mark"],
                "offset_s": round(offset, 6),
                "source_time_s": round(
                    seg["source_start"]
                    + offset * seg["speed"], 6),
                "frame": int(round(t * fps)),
                "fraction": round(fraction, 6),
                "zoom": _zoom_at(seg, fraction),
                "callout": seg["callout"],
                "caption": seg["caption"]}
    raise ValueError("time %ss unresolved" % t)


def demoreel_chapters_text(title, segments, width=1280,
                           height=720, fps=30):
    """ffmetadata chapters from the timeline marks."""
    req = demoreel_compile(title, segments, width,
                           height, fps)
    lines = [";FFMETADATA1", "title=%s" % req["title"]]
    for mark in req["marks"]:
        lines += ["[CHAPTER]", "TIMEBASE=1/1000",
                  "START=%d" % int(round(
                      mark["time_s"] * 1000)),
                  "END=%d" % int(round(
                      req["stats"]["duration_s"] * 1000)),
                  "title=%s" % mark["label"]]
    return "\n".join(lines) + "\n"


def demoreel_manifest_text(title, segments, width=1280,
                           height=720, fps=30):
    """ffmpeg edit manifest: trim/speed per segment."""
    req = demoreel_compile(title, segments, width,
                           height, fps)
    lines = ["# demoreel %s %gx%g @%g fps, %.3fs out "
             "of %.3fs source, sha %s"
             % (req["title"], req["width"], req["height"],
                req["fps"], req["stats"]["duration_s"],
                req["stats"]["source_duration_s"],
                req["sha256"][:16])]
    for seg in req["segments"]:
        lines.append(
            "segment %s trim %.3f %.3f setpts %.3f "
            "mark %s" % (
                seg["id"], seg["source_start"],
                seg["source_end"], 1.0 / seg["speed"],
                seg["mark"] or "-"))
    return "\n".join(lines) + "\n"


def demoreel_png_bytes(title, segments, width=1280,
                       height=720, fps=30):
    """Contact sheet: one segment card per segment."""
    from PIL import Image, ImageDraw
    req = demoreel_compile(title, segments, width,
                           height, fps)
    cols = min(3, len(req["segments"]))
    rows = (len(req["segments"]) + cols - 1) // cols
    cell_w, cell_h = 360, 250
    img = Image.new("RGB", (cols * cell_w + 20,
                            rows * cell_h + 130),
                    (24, 24, 32))
    draw = ImageDraw.Draw(img)
    fills = [(95, 143, 209), (232, 95, 95),
             (127, 201, 127), (232, 179, 75),
             (209, 127, 191), (95, 209, 201)]
    for pos, seg in enumerate(req["segments"]):
        ox = 10 + (pos % cols) * cell_w
        oy = 10 + (pos // cols) * cell_h
        colour = fills[pos % len(fills)]
        draw.rectangle([ox, oy, ox + cell_w - 12,
                        oy + cell_h - 42],
                       fill=(38, 44, 66),
                       outline=colour, width=2)
        draw.text((ox + 12, oy + 10),
                  "%s [%s] %.1f-%.1fs f%d-%d" % (
                      seg["id"], seg["mark"] or "-",
                      seg["start_s"], seg["end_s"],
                      seg["start_frame"],
                      seg["end_frame"]),
                  fill=(240, 240, 245))
        zoom = _zoom_at(seg, 0.5)
        crop = zoom["crop"]
        draw.rectangle(
            [ox + 30 + crop["x"] * (cell_w - 90),
             oy + 44 + crop["y"] * 96,
             ox + 30 + (crop["x"] + crop["w"])
             * (cell_w - 90),
             oy + 44 + (crop["y"] + crop["h"]) * 96],
            outline=(232, 179, 75), width=2)
        if seg["callout"]:
            cx = ox + 30 + seg["callout"]["x"] \
                * (cell_w - 90)
            cy = oy + 44 + seg["callout"]["y"] * 96
            draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6],
                         fill=colour)
            draw.text((ox + 12, oy + 150),
                      seg["callout"]["text"][:44],
                      fill=(240, 240, 245))
        draw.text((ox + 12, oy + 176),
                  "source %.1f-%.1fs speed %.2fx "
                  "zoom %.2fx" % (
                      seg["source_start"],
                      seg["source_end"], seg["speed"],
                      zoom["scale"]),
                  fill=(180, 240, 200))
        draw.text((ox + 12, oy + cell_h - 34),
                  seg["caption"][:48],
                  fill=(180, 180, 195))
    st = req["stats"]
    lines = [
        "demoreel %s: %d segments, %.1fs out of %.1fs "
        "source, %d frames @%g"
        % (req["title"], st["segments"],
           st["duration_s"], st["source_duration_s"],
           st["frames"], req["fps"]),
        "marks %d  callouts %d  captions %.0f%%  "
        "max zoom %.2fx"
        % (st["marks"], st["callouts"],
           100 * st["caption_coverage"], st["max_zoom"]),
        "unmarked %s  gaps %s"
        % (st["unmarked"], st["source_gaps"]),
        "demoreel sha %s" % req["sha256"][:16]]
    y = rows * cell_h + 18
    for line in lines:
        draw.text((30, y), line[:110],
                  fill=(180, 180, 195))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def demoreel_svg_text(title, segments, width=1280,
                      height=720, fps=30):
    """Output timeline with marks as SVG."""
    req = demoreel_compile(title, segments, width,
                           height, fps)
    total = max(req["stats"]["duration_s"], 0.001)
    scale = 860.0 / total
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="900" height="%d">'
             % (150 + 44 * len(req["segments"])),
             '<rect width="100%%" height="100%%" '
             'fill="#181820"/>']
    fills = ["#5f8fd1", "#e85f5f", "#7fc97f",
             "#e8b34b", "#d17fbf", "#5fd1c9"]
    for i, seg in enumerate(req["segments"]):
        y = 30 + i * 44
        parts.append(
            '<rect x="%.1f" y="%d" width="%.1f" '
            'height="26" fill="%s" fill-opacity="0.8"/>'
            % (20 + seg["start_s"] * scale, y,
               max(4.0, seg["duration_s"] * scale),
               fills[i % len(fills)]))
        parts.append(
            '<text x="%.1f" y="%d" fill="#f0f0f5" '
            'font-size="13">%s [%s] %.1fs x%.2f</text>'
            % (26 + seg["start_s"] * scale, y + 17,
               seg["id"], seg["mark"] or "-",
               seg["duration_s"], seg["speed"]))
    for mark in req["marks"]:
        x = 20 + mark["time_s"] * scale
        parts.append(
            '<line x1="%.1f" y1="18" x2="%.1f" y2="%d" '
            'stroke="#f0f0f5" stroke-width="1"/>'
            % (x, x, 30 + 44 * len(req["segments"])))
    st = req["stats"]
    parts.append(
        '<text x="10" y="%d" fill="#b4b4c3" '
        'font-size="13">demoreel %s: %d segments, '
        '%.1fs, %d frames, %d marks</text>'
        % (80 + 44 * len(req["segments"]), req["title"],
           st["segments"], st["duration_s"],
           st["frames"], st["marks"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"width": d.get("width", 1280),
            "height": d.get("height", 720),
            "fps": d.get("fps", 30)}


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
        add("demoreel-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("demoreel-licence", "error",
            "licence %r is not MIT" % (d.get("licence"),),
            "declare MIT; the demoreel host stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = demoreel_compile(
            d.get("title"), d.get("segments"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("demoreel-invalid-input", "error", str(exc),
            "declare segments the edit can hold",
            "edited")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"segments": st["segments"],
                 "frames": st["frames"],
                 "duration_s": st["duration_s"],
                 "marks": st["marks"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["source_overlaps"],
             "demoreel-source-overlap", "error",
             "segment(s) overlap in source: %s"
             % (st["source_overlaps"],),
             "keep source ranges in order", "edited"),
            (st["marks"] == 0, "demoreel-no-marks",
             "error", "reel has no timeline marks",
             "mark every segment", "marked"),
            (st["zoom_outside"], "demoreel-zoom-outside",
             "error",
             "zoom centre(s) outside frame: %s"
             % (st["zoom_outside"],),
             "keep zoom centres inside 0..1", "zoomed"),
            (st["callout_outside"],
             "demoreel-callout-outside", "error",
             "callout(s) outside/empty: %s"
             % (st["callout_outside"],),
             "pin callout text inside the frame",
             "called-out"),
            (st["caption_coverage"] < 0.5,
             "demoreel-caption-coverage", "error",
             "captions cover only %.0f%% of the reel"
             % (100 * st["caption_coverage"],),
             "caption at least half the reel",
             "called-out"),
            (st["unmarked"] and st["marks"],
             "demoreel-unmarked", "warning",
             "segment(s) with no mark: %s"
             % (st["unmarked"],),
             "mark every segment", "marked"),
            (st["duplicate_marks"],
             "demoreel-duplicate-mark", "warning",
             "duplicate mark label(s): %s"
             % (st["duplicate_marks"],),
             "give each mark its own label", "marked"),
            (st["source_gaps"], "demoreel-source-gap",
             "warning",
             "source gap before segment(s): %s"
             % (st["source_gaps"],),
             "account for skipped source", "edited"),
            (st["fast_segments"] or st["slow_segments"],
             "demoreel-extreme-speed", "warning",
             "speed outside 0.5..2x in: %s"
             % (st["fast_segments"]
                + st["slow_segments"],),
             "keep speed ramps readable", "edited"),
            (st["long_segments"], "demoreel-long-segment",
             "warning",
             "segment(s) held over 10s: %s"
             % (st["long_segments"],),
             "split long segments", "edited"),
            (st["no_callout"], "demoreel-no-callout",
             "warning",
             "segment(s) with no callout: %s"
             % (st["no_callout"],),
             "call out what to watch", "called-out"),
            (st["fast_captions"], "demoreel-fast-caption",
             "warning",
             "caption(s) over 25 chars/s: %s"
             % (st["fast_captions"],),
             "shorten caption or lengthen segment",
             "called-out"),
        ]
        for hit, code, severity, message, hint, guar \
                in checks:
            if hit:
                add(code, severity, message, hint, guar)
        if complete:
            if rendered != proof:
                add("demoreel-rendered-mismatch", "error",
                    "rendered reel differs from "
                    "demoreel_compile output",
                    "ship demoreel_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in DEMOREEL_STATUSES:
        add("demoreel-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("demoreel-output-failed", "error",
            "demoreel marked failed",
            "recompile the reel; do not ship", "declared")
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
                "code": "demoreel-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "demoreel-accept-unknown-code",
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
        raise ValueError("demoreel bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "segments": d.get("segments")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def demoreel_plan(d):
    """Plan the scenario-reel gate. ``d`` is
    {"board": {"name"}, "licence": "MIT", "title",
    "segments", "width", "height", "fps",
    "rendered": <demoreel_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("demoreel", _normalise,
                      _evaluate, d)


def demoreel_check(plan):
    """Validate a :func:`demoreel_plan` dict; findings
    are re-derived, never trusted from the plan."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "demoreel":
        raise ValueError("not a demoreel_plan dict")
    findings, waived, complete, verified, facts = \
        _evaluate(plan)
    errors = sum(1 for f in findings
                 if f["severity"] == "error")
    warnings = sum(1 for f in findings
                   if f["severity"] == "warning")
    return {"ok": errors == 0, "errors": errors,
            "warnings": warnings, "findings": findings,
            "waived": waived,
            "demoreel_ready": errors == 0 and complete
            and verified,
            "complete": complete,
            "demoreel_verified": verified,
            "facts": facts,
            "coverage": demoreel_coverage()}


def demoreel_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(demoreel_check,
                        demoreel_text, plan)


def demoreel_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("demoreel", demoreel_check, plan)


def demoreel_coverage():
    """The six scenario-reel guarantees, all enforced,
    plus honest pipeline coverage: the Pen compiles the
    edit timeline, marks, zoom interpolation, chapters
    and manifest itself; the recorder host that inspired
    the shape and any MP4 render stay outside."""
    return {"total": len(DEMOREEL_GUARANTEES),
            "enforced": len(DEMOREEL_GUARANTEES),
            "guarantees": [g[0]
                           for g in DEMOREEL_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "board, MIT licence"},
                {"stage": "edited", "status": "covered",
                 "note": "trim/speed tile output"},
                {"stage": "marked", "status": "covered",
                 "note": "marks at output times"},
                {"stage": "zoomed", "status": "covered",
                 "note": "keyframes interpolated"},
                {"stage": "called-out", "status": "covered",
                 "note": "callouts + captions measured"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, segments}
    فيُجمَّع الريل هنا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "demoreel needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or not bundle.get("segments"):
            raise ValueError(
                "demoreel needs rendered, or "
                "title+segments")
        bundle["rendered"] = demoreel_compile(
            bundle["title"], bundle["segments"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = demoreel_report(demoreel_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة ريل السيناريو المسجّل: مقاطع مقصوصة "
        "من المصدر ومسرَّعة تُبلّط خط مخرجات واحدًا "
        "بدقة الإطار، وعلامات الخط الزمني تهبط عند "
        "أزمنة المخرجات والمكرر منها يُسمّى، وإطارات "
        "التكبير المفتاحية تُستوفى بتنعيم وقصّها "
        "يُحصر داخل الإطار، والتنبيهات تثبّت نصًا "
        "داخل الإطار، وتغطية التعليقات وسرعة قراءتها "
        "وتداخلات المصدر وفجواته تُقاس، وورقة PNG "
        "وخط SVG وفصول ffmetadata وبيان مونتاج "
        "ffmpeg قبل الشحن",
        "board{name}, licence, title, segments, width?, "
        "height?, fps?, rendered? | title+segments, "
        "accepted?"),
}
