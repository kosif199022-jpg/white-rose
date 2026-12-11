"""بوابة عقد التقاط الإطارات (film.framecap).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``framecap`` في القلم الحي (run 127،
f1ec691..b4e7175): مهام التقاط معلنة لكل
مشهد/مقطع (بداية/نهاية، دقة، مقياس جهاز، صيغة
صورة، نمط اسم ملف، وأزمنة التقاط مطلوبة
اختيارية) تُجمَّع هنا محليًا إلى جدول التقاط
دقيق لكل إطار: الأزمنة تُكمَّم على شبكة
الإطارات وتُزال مكرراتها، والإطارات الفائتة
والمكررة وخارج المدى تُسمّى، وأسماء الملفات
تُجمَّع من النمط مع فحص التصادم والأسماء غير
الآمنة، وأحجام الملفات لكل إطار والإجمالي
تُقدَّر من البكسلات المُقاسة والصيغة، وتغطية
التعليقات تُقاس، وورقة PNG وخريطة SVG وفصول
وبيان تُجمَّع حتميًا وتُهشَّم. نموذج
givemotion/givemotion مدروس منها (MIT حسب
القائمة فقط، غير موثقة كما دوّن القلم؛ المضيف
نفسه غير مضمّن) — عقد فقط، لا مضيف ولا كود
منسوخ، ولا يُدّعى أن تصيير متصفح أو التقاط
لقطات حقيقي نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـframecap في الوردة):
``shot_frame_contract`` حتمية frame(t) للقطة
واحدة، و``previs_capture_plan`` عدّ مناظر،
و``stopmotion_capture_plan`` توقيت أحداث؛ لا
شيء قبلها جمّع مهام التقاط معلنة إلى جدول
التقاط لكل إطار بأسماء ملفات وأحجام مقدّرة.

- :func:`framecap_compile` تجميع المهام والجدول
  وقياسه.
- :func:`framecap_at` حالة الالتقاط عند زمن.
- :func:`framecap_png_bytes` ورقة اتصال PNG.
- :func:`framecap_svg_text` خريطة المهام SVG.
- :func:`framecap_chapters_text` فصول المهام.
- :func:`framecap_manifest_text` بيان التجميع.
- البوابة ``framecap_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, jobs, duration_s, captions, fps,
  quantise_tolerance_ms, max_frame_bytes,
  max_total_bytes, rendered, status, accepted}
  بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف givemotion (رخصة غير موثقة،
عقد فقط) وتصيير المتصفح والتقاط اللقطات
والترميز وحرق التعليقات وكتابة ملفات المضيف
يبقون خارجًا؛ البوابة تجمّع وتقيس وتحكم هنا
محليًا.
"""

import hashlib
import io
import json
import math
import string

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
from .gate_report import \
    gate_finding_adder_declared as \
    _gate_finding_adder_declared
from .gate_report import \
    gate_normalise as _gate_normalise

CAPABILITY = "film.framecap"

FRAMECAP_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(givemotion/givemotion MIT per listing only, "
     "unverified; host stays outside, no code copied)"),
    ("scheduled", "capture jobs declared per scene/clip "
     "with start/end, resolution, device scale and "
     "format; per-frame capture schedule compiled"),
    ("quantised", "requested capture timestamps "
     "quantised onto the frame grid and de-duplicated; "
     "missed, duplicate and out-of-range frames named"),
    ("named", "output filenames compiled from the "
     "declared pattern per frame; collisions and "
     "unsafe names named"),
    ("sized", "per-frame and total file sizes "
     "estimated from scaled pixels and format; "
     "oversize frames and totals named"),
    ("captioned", "caption coverage of the timeline "
     "and reading speed measured; captions under "
     "half the timeline block"),
    ("rendered", "contact sheet, SVG timeline, "
     "chapters and manifest compiled deterministically "
     "and hashed; tampered blocks"),
)
FRAMECAP_STATUSES = ("completed", "failed")
FRAMECAP_MAX_ITEMS = 65536
FRAMECAP_FORMATS = ("png", "jpeg", "webp", "bmp")
FRAMECAP_BYTES_PER_PIXEL = {"png": 1.2, "jpeg": 0.18,
                            "webp": 0.12, "bmp": 3.0}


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


def _job_id(item):
    if not isinstance(item, dict):
        raise ValueError("job must be a dict")
    jid = str(item.get("id") or "").strip()
    if not jid:
        raise ValueError("job needs id")
    return jid


def _caption_rows(captions, duration):
    rows, spans, fast = [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"), "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start or start < 0:
            raise ValueError(
                "caption needs 0 <= start < end")
        text = str(item.get("text") or "").strip()
        wps = len(text.split()) / (end - start)
        rows.append({"start_s": round(start, 6),
                     "end_s": round(end, 6), "text": text,
                     "words_per_s": round(wps, 6)})
        spans.append((max(0.0, start), min(duration, end)))
        if wps > 4.0:
            fast.append(text[:24])
    covered, cur = 0.0, None
    for start, end in sorted(spans):
        if end <= start:
            continue
        if cur is None or start > cur[1]:
            if cur is not None:
                covered += cur[1] - cur[0]
            cur = [start, end]
        else:
            cur[1] = max(cur[1], end)
    if cur is not None:
        covered += cur[1] - cur[0]
    return rows, covered, fast


def framecap_compile(title, jobs, duration_s,
                     captions=None, fps=30,
                     quantise_tolerance_ms=1.0,
                     max_frame_bytes=8000000,
                     max_total_bytes=2000000000):
    """Compile declared capture jobs into the exact
    per-frame capture schedule a headless host must
    execute. Structural problems raise."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("framecap title required")
    duration = _num(duration_s, "duration_s")
    quantise_tol = _num(quantise_tolerance_ms,
                        "quantise_tolerance_ms")
    max_frame = _num(max_frame_bytes, "max_frame_bytes")
    max_total = _num(max_total_bytes, "max_total_bytes")
    if duration <= 0 or quantise_tol < 0 \
            or max_frame <= 0 or max_total <= 0:
        raise ValueError("duration/size caps > 0")
    if not isinstance(fps, int) or isinstance(fps, bool) \
            or not 1 <= fps <= 240:
        raise ValueError("fps 1..240")
    if duration * fps > 200000:
        raise ValueError("frame count too large")
    for name, value in (("jobs", jobs),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > FRAMECAP_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)

    job_rows, schedule = [], []
    missed, duplicate_captures = [], []
    out_of_range, quantise_over = [], []
    unsafe_names, unknown_formats = [], set()
    odd_dimensions, fractional_scales = [], []
    for item in jobs or []:
        jid = _job_id(item)
        start = _num(item.get("start_s"), "job start_s")
        end = _num(item.get("end_s"), "job end_s")
        if start < 0 or end <= start:
            raise ValueError("job needs 0 <= start < end")
        width, height = item.get("width"), item.get("height")
        for name, value in (("width", width),
                            ("height", height)):
            if not isinstance(value, int) \
                    or isinstance(value, bool) \
                    or not 16 <= value <= 16384:
                raise ValueError(
                    "job %s 16..16384 int" % name)
        scale = _num(item.get("device_scale", 1.0),
                     "device_scale")
        if not 0.25 <= scale <= 4.0:
            raise ValueError("device_scale 0.25..4")
        fmt = str(item.get("format") or "png") \
            .strip().lower()
        if fmt not in FRAMECAP_FORMATS:
            unknown_formats.add(fmt)
        pattern = str(item.get("name_pattern")
                      or "{scene}_{frame:06d}.{ext}").strip()
        if not pattern:
            raise ValueError("job needs name_pattern")
        fields = [field for _lit, field, _spec, _conv
                  in string.Formatter().parse(pattern)
                  if field is not None]
        bad_fields = sorted(set(fields)
                            - {"scene", "frame", "ext"})
        if bad_fields:
            raise ValueError(
                "name_pattern fields %s not allowed"
                % (bad_fields,))
        requested = item.get("requested_times")
        if requested is not None and (
                not isinstance(requested, (list, tuple))
                or len(requested) > FRAMECAP_MAX_ITEMS):
            raise ValueError("requested_times must be a list")
        px_w = int(round(width * scale))
        px_h = int(round(height * scale))
        if px_w % 2 or px_h % 2:
            odd_dimensions.append(jid)
        if abs(scale - round(scale)) > 1e-9:
            fractional_scales.append(jid)
        first = int(math.ceil(start * fps - 1e-9))
        last = int(math.ceil(end * fps - 1e-9))
        expected = list(range(first, last))
        if requested is None:
            wanted = [(frame / fps, frame)
                      for frame in expected]
        else:
            wanted = []
            for raw_t in requested:
                t_req = _num(raw_t, "requested time")
                frame = int(math.floor(t_req * fps + 0.5))
                wanted.append((t_req, frame))
        seen_frames, captured = {}, []
        for t_req, frame in wanted:
            error_ms = abs(t_req - frame / fps) * 1000.0
            if error_ms > quantise_tol:
                quantise_over.append(
                    "%s@%.3f" % (jid, t_req))
            if frame < first or frame >= last:
                out_of_range.append("%s:%d" % (jid, frame))
                continue
            if frame in seen_frames:
                duplicate_captures.append(
                    "%s:%d" % (jid, frame))
                continue
            seen_frames[frame] = t_req
            captured.append((frame, t_req, error_ms))
        captured_frames = {frame for frame, _t, _e
                           in captured}
        job_missed = [frame for frame in expected
                      if frame not in captured_frames]
        missed.extend("%s:%d" % (jid, frame)
                      for frame in job_missed[:1000])
        factor = FRAMECAP_BYTES_PER_PIXEL.get(fmt, 1.2)
        est_bytes = int(round(px_w * px_h * factor))
        for frame, t_req, error_ms in sorted(captured):
            filename = pattern.format(
                scene=jid, frame=frame, ext=fmt)
            if "/" in filename or "\\" in filename \
                    or ".." in filename \
                    or filename.startswith("."):
                unsafe_names.append(filename)
            schedule.append({
                "frame": frame,
                "t": round(frame / fps, 6),
                "job_id": jid,
                "filename": filename,
                "format": fmt,
                "width_px": px_w, "height_px": px_h,
                "est_bytes": est_bytes,
                "requested_t": round(t_req, 6),
                "quantise_error_ms": round(error_ms, 6)})
        job_rows.append({
            "id": jid,
            "label": str(item.get("label") or "").strip(),
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "width": width, "height": height,
            "device_scale": round(scale, 6),
            "width_px": px_w, "height_px": px_h,
            "format": fmt,
            "name_pattern": pattern,
            "style": str(item.get("style") or "").strip(),
            "first_frame": first, "last_frame": last - 1,
            "expected_frames": len(expected),
            "captured_frames": len(captured),
            "missed_frames": len(job_missed),
            "est_bytes_per_frame": est_bytes,
            "est_total_bytes": est_bytes * len(captured),
            "outside": bool(start >= duration
                            or end > duration)})
    schedule.sort(key=lambda r: (r["frame"], r["job_id"]))

    def _counts(key):
        out = {}
        for row in schedule:
            out[row[key]] = out.get(row[key], 0) + 1
        return sorted(k for k, v in out.items() if v > 1)

    caption_rows, covered, fast = _caption_rows(
        captions, duration)
    id_counts = {}
    for row in job_rows:
        id_counts[row["id"]] = id_counts.get(row["id"], 0) + 1
    total_bytes = sum(r["est_bytes"] for r in schedule)
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps,
        "quantise_tolerance_ms": round(quantise_tol, 6),
        "max_frame_bytes": int(max_frame),
        "max_total_bytes": int(max_total),
        "jobs": job_rows, "captions": caption_rows,
        "schedule": schedule,
        "stats": {
            "jobs": len(job_rows),
            "total_frames": int(math.ceil(duration * fps)),
            "expected_frames": sum(
                r["expected_frames"] for r in job_rows),
            "captured_frames": len(schedule),
            "missed_count": sum(
                r["missed_frames"] for r in job_rows),
            "missed": missed,
            "duplicate_captures": duplicate_captures,
            "out_of_range": out_of_range,
            "quantise_over": quantise_over,
            "max_quantise_error_ms": round(
                max((r["quantise_error_ms"]
                     for r in schedule), default=0.0), 6),
            "collisions": _counts("filename"),
            "unsafe_names": sorted(set(unsafe_names)),
            "shared_frames": _counts("frame"),
            "unknown_formats": sorted(unknown_formats),
            "odd_dimensions": odd_dimensions,
            "fractional_scales": fractional_scales,
            "formats": sorted({r["format"]
                               for r in job_rows}),
            "est_total_bytes": total_bytes,
            "est_max_frame_bytes": max(
                (r["est_bytes"] for r in schedule),
                default=0),
            "oversize_frames": sorted(
                {r["job_id"] for r in schedule
                 if r["est_bytes"] > max_frame}),
            "oversize_total": bool(total_bytes > max_total),
            "duplicate_jobs": sorted(
                k for k, v in id_counts.items() if v > 1),
            "outside": [r["id"] for r in job_rows
                        if r["outside"]],
            "unlabelled": [r["id"] for r in job_rows
                           if not r["label"]],
            "caption_coverage": round(covered / duration, 6),
            "fast_captions": fast,
            "overlaps": [[a["id"], b["id"]]
                         for i, a in enumerate(job_rows)
                         for b in job_rows[i + 1:]
                         if a["start_s"] < b["end_s"]
                         and b["start_s"] < a["end_s"]],
            "out_of_order": sum(
                1 for a, b in zip(job_rows, job_rows[1:])
                if b["start_s"] < a["start_s"]),
            "duplicate_starts": (
                len(job_rows)
                - len({r["start_s"] for r in job_rows})),
            "no_jobs": not job_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def framecap_at(title, jobs, duration_s, time_s, **kwargs):
    """Capture state at one time; out-of-range refused."""
    req = framecap_compile(title, jobs, duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    frame = min(int(t * req["fps"]),
                req["stats"]["total_frames"] - 1)
    entries = [dict(r) for r in req["schedule"]
               if r["frame"] == frame]
    covering = [r["id"] for r in req["jobs"]
                if r["start_s"] <= t < r["end_s"]]
    return {"t": round(t, 6), "frame": frame,
            "covering_jobs": covering,
            "captured": bool(entries),
            "entries": entries}


def framecap_chapters_text(title, jobs, duration_s,
                           **kwargs):
    """One chapter line per declared capture job."""
    req = framecap_compile(title, jobs, duration_s, **kwargs)
    rows = []
    for job in req["jobs"]:
        rows.append(
            "job %.3f..%.3f %s %s %dx%d@%sx %s "
            "frames %d..%d captured %d/%d"
            % (job["start_s"], job["end_s"], job["id"],
               job["style"] or "-", job["width"],
               job["height"], job["device_scale"],
               job["format"], job["first_frame"],
               job["last_frame"], job["captured_frames"],
               job["expected_frames"]))
    return "\n".join(rows) + ("\n" if rows else "")


def framecap_manifest_text(title, jobs, duration_s,
                           **kwargs):
    """Capture-job/frame/filename/size manifest."""
    req = framecap_compile(title, jobs, duration_s, **kwargs)
    st = req["stats"]
    rows = ["# framecap %s %.3fs %d jobs %d frames "
            "captured %d missed %d est %d bytes "
            "captions %.0f%% sha %s"
            % (req["title"], req["duration_s"], st["jobs"],
               st["total_frames"], st["captured_frames"],
               st["missed_count"], st["est_total_bytes"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for job in req["jobs"]:
        rows.append(
            "job %s %.3f..%.3f %dx%d@%sx=%dx%d %s "
            "pattern %s frames %d..%d captured %d/%d "
            "est %d bytes"
            % (job["id"], job["start_s"], job["end_s"],
               job["width"], job["height"],
               job["device_scale"], job["width_px"],
               job["height_px"], job["format"],
               job["name_pattern"], job["first_frame"],
               job["last_frame"], job["captured_frames"],
               job["expected_frames"],
               job["est_total_bytes"]))
    for row in req["schedule"][:12]:
        rows.append(
            "frame %d t %.3f %s %s %d bytes"
            % (row["frame"], row["t"], row["job_id"],
               row["filename"], row["est_bytes"]))
    if len(req["schedule"]) > 12:
        rows.append("... %d more frames"
                    % (len(req["schedule"]) - 12))
    rows.append("collisions %s missed %d duplicates %s "
                "out-of-range %s"
                % (st["collisions"] or "none",
                   st["missed_count"],
                   st["duplicate_captures"] or "none",
                   st["out_of_range"] or "none"))
    return "\n".join(rows) + "\n"


def framecap_png_bytes(title, jobs, duration_s, **kwargs):
    """Contact sheet: job spans, capture ticks, sizes."""
    from PIL import Image, ImageDraw
    req = framecap_compile(title, jobs, duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "framecap %s: %d jobs %d frames captured %d "
              "missed %d"
              % (req["title"], st["jobs"],
                 st["total_frames"], st["captured_frames"],
                 st["missed_count"]),
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)

    def x_of(t):
        return 130 + t / total * 920

    colours = [(95, 209, 201), (150, 190, 255),
               (240, 200, 120), (200, 120, 220),
               (120, 220, 140), (240, 140, 140)]
    for idx, job in enumerate(req["jobs"][:6]):
        y = 70 + idx * 56
        colour = colours[idx % len(colours)]
        draw.text((30, y + 8), job["id"][:12],
                  fill=(180, 180, 195))
        draw.rectangle(
            [x_of(job["start_s"]), y,
             x_of(min(job["end_s"], total)), y + 40],
            outline=colour, width=2)
        draw.text(
            (x_of(job["start_s"]) + 4, y + 4),
            "%s %dx%d@%sx %s" % (job["id"], job["width"],
                                  job["height"],
                                  job["device_scale"],
                                  job["format"]),
            fill=(225, 235, 245))
        draw.text(
            (x_of(job["start_s"]) + 4, y + 20),
            "frames %d..%d captured %d/%d"
            % (job["first_frame"], job["last_frame"],
               job["captured_frames"],
               job["expected_frames"]),
            fill=(180, 200, 215))
    tick_y = 70 + min(len(req["jobs"]), 6) * 56 + 16
    draw.text((30, tick_y), "ticks",
              fill=(180, 180, 195))
    for row in req["schedule"]:
        x = x_of(row["t"])
        draw.line([x, tick_y + 4, x, tick_y + 22],
                  fill=(120, 220, 140))
    for name in st["missed"][:200]:
        frame = int(name.rsplit(":", 1)[1])
        x = x_of(frame / req["fps"])
        draw.line([x, tick_y + 4, x, tick_y + 22],
                  fill=(240, 90, 90), width=2)
    notes = [
        "est total %d bytes max frame %d bytes "
        "formats %s" % (st["est_total_bytes"],
                        st["est_max_frame_bytes"],
                        ",".join(st["formats"])),
        "collisions %s duplicates %s out-of-range %s"
        % (st["collisions"] or "none",
           st["duplicate_captures"] or "none",
           st["out_of_range"] or "none"),
        "max quantise error %sms captions %.0f%%"
        % (st["max_quantise_error_ms"],
           100 * st["caption_coverage"]),
        "rows = capture jobs; green tick = captured "
        "frame, red = missed",
        "framecap sha %s" % req["sha256"][:16]]
    y = tick_y + 44
    for note in notes:
        draw.text((90, y), note, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def framecap_svg_text(title, jobs, duration_s, **kwargs):
    """Frame-capture job timeline as SVG."""
    req = framecap_compile(title, jobs, duration_s, **kwargs)
    st = req["stats"]
    total = max(req["duration_s"], 1e-9)

    def x_of(t):
        return 40 + t / total * 1020

    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="1100" height="420">',
             '<rect width="1100" height="420" '
             'fill="#181820"/>',
             '<text x="40" y="30" fill="#f0f0f5" '
             'font-size="16">framecap %s: %d jobs, '
             '%d frames captured %d</text>'
             % (req["title"], st["jobs"],
                st["total_frames"], st["captured_frames"])]
    for idx, job in enumerate(req["jobs"][:6]):
        y = 60 + idx * 48
        parts.append(
            '<rect x="%.1f" y="%d" width="%.1f" '
            'height="36" fill="none" stroke="#5fd1c9"/>'
            '<text x="%.1f" y="%d" fill="#b4f0e6" '
            'font-size="11">%s %dx%d@%sx %s '
            'captured %d/%d</text>'
            % (x_of(job["start_s"]), y,
               x_of(min(job["end_s"], total))
               - x_of(job["start_s"]),
               x_of(job["start_s"]) + 4, y + 22,
               job["id"], job["width"], job["height"],
               job["device_scale"], job["format"],
               job["captured_frames"],
               job["expected_frames"]))
    parts.append(
        '<text x="40" y="395" fill="#b4b4c3" '
        'font-size="13">framecap %s: missed %d, '
        'est %d bytes, captions %.0f%%</text>'
        % (req["title"], st["missed_count"],
           st["est_total_bytes"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "fps": d.get("fps", 30),
            "quantise_tolerance_ms": d.get(
                "quantise_tolerance_ms", 1.0),
            "max_frame_bytes": d.get(
                "max_frame_bytes", 8000000),
            "max_total_bytes": d.get(
                "max_total_bytes", 2000000000)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("framecap-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("framecap-licence", "error",
            "licence %r is not contract-only "
            "(givemotion/givemotion MIT per listing "
            "only, unverified; host outside, "
            "no code copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = framecap_compile(
            d.get("title"), d.get("jobs"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("framecap-invalid-input", "error", str(exc),
            "declare jobs the compiler can hold",
            "scheduled")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"jobs": st["jobs"],
                 "total_frames": st["total_frames"],
                 "captured_frames": st["captured_frames"],
                 "missed_count": st["missed_count"],
                 "est_total_bytes": st["est_total_bytes"],
                 "sha256": proof["sha256"]}
        if st["no_jobs"]:
            add("framecap-no-jobs", "error",
                "no capture jobs declared",
                "declare one job per scene/clip",
                "scheduled")
        if st["duplicate_jobs"]:
            add("framecap-duplicate-id", "error",
                "duplicate job id(s) %s"
                % (st["duplicate_jobs"],),
                "one id per capture job", "scheduled")
        if st["unknown_formats"]:
            add("framecap-unknown-format", "error",
                "unknown image format(s) %s"
                % (st["unknown_formats"],),
                "use png/jpeg/webp/bmp", "scheduled")
        if st["outside"]:
            add("framecap-outside", "error",
                "job(s) %s outside the timeline"
                % (st["outside"],),
                "keep jobs inside the duration",
                "scheduled")
        if st["collisions"]:
            add("framecap-name-collision", "error",
                "filename collision(s) %s"
                % (st["collisions"][:8],),
                "one filename per captured frame",
                "named")
        if st["unsafe_names"]:
            add("framecap-unsafe-name", "error",
                "unsafe filename(s) %s"
                % (st["unsafe_names"][:8],),
                "flat filenames, no paths or ..",
                "named")
        if st["caption_coverage"] < 0.5:
            add("framecap-caption-coverage", "error",
                "captions cover only %.0f%% of the timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("framecap-unlabelled", "warning",
                "unlabelled job(s) %s" % (st["unlabelled"],),
                "label every capture job", "scheduled")
        if st["missed_count"]:
            add("framecap-missed-frames", "warning",
                "%d expected frame(s) never captured"
                % st["missed_count"],
                "capture every frame or declare sparse",
                "quantised")
        if st["duplicate_captures"]:
            add("framecap-duplicate-capture", "warning",
                "duplicate capture(s) %s"
                % (st["duplicate_captures"][:8],),
                "one capture per frame per job",
                "quantised")
        if st["out_of_range"]:
            add("framecap-out-of-range", "warning",
                "requested frame(s) outside their job %s"
                % (st["out_of_range"][:8],),
                "request frames inside the job range",
                "quantised")
        if st["quantise_over"]:
            add("framecap-quantise-error", "warning",
                "timestamp(s) off the frame grid past "
                "%.1fms: %s"
                % (proof["quantise_tolerance_ms"],
                   st["quantise_over"][:8]),
                "request exact frame times", "quantised")
        if st["oversize_frames"] or st["oversize_total"]:
            add("framecap-oversize", "warning",
                "estimated size over cap: frame jobs %s "
                "total %d bytes"
                % (st["oversize_frames"],
                   st["est_total_bytes"]),
                "lower scale/format or raise the cap",
                "sized")
        if st["odd_dimensions"]:
            add("framecap-odd-dimensions", "warning",
                "job(s) %s scale to odd pixel dimensions"
                % (st["odd_dimensions"],),
                "even dimensions for the encoder", "sized")
        if st["fractional_scales"]:
            add("framecap-fractional-scale", "warning",
                "job(s) %s use fractional device scale"
                % (st["fractional_scales"],),
                "integer device scale captures cleaner",
                "sized")
        if st["overlaps"]:
            add("framecap-overlap", "warning",
                "overlapping job pair(s) %s"
                % (st["overlaps"],),
                "separate overlapping jobs", "scheduled")
        if st["fast_captions"]:
            add("framecap-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["out_of_order"]:
            add("framecap-out-of-order", "warning",
                "%d job(s) out of time order"
                % st["out_of_order"],
                "sort the job list", "scheduled")
        if st["duplicate_starts"]:
            add("framecap-duplicate-start", "warning",
                "%d duplicate job start(s)"
                % st["duplicate_starts"],
                "one job per start", "scheduled")
        if complete:
            if rendered != proof:
                add("framecap-rendered-mismatch", "error",
                    "rendered framecap compile differs "
                    "from framecap_compile output",
                    "ship framecap_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in FRAMECAP_STATUSES:
        add("framecap-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("framecap-output-failed", "error",
            "framecap marked failed",
            "recompile the schedule; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "framecap", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "framecap",
        ("board", "licence", "title", "jobs",
         "duration_s"),
        _compile_kwargs)


def framecap_plan(d):
    """Plan the framecap gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "jobs", "duration_s", "captions", "fps",
    "quantise_tolerance_ms", "max_frame_bytes",
    "max_total_bytes",
    "rendered": <framecap_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("framecap", _normalise,
                      _evaluate, d)


def framecap_check(plan):
    """Validate a :func:`framecap_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("framecap", "a",
                       _evaluate,
                       framecap_coverage, plan)


def framecap_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(framecap_check, framecap_text,
                        plan)


def framecap_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("framecap", framecap_check, plan)


def framecap_coverage():
    """The seven framecap guarantees, all enforced,
    plus honest pipeline coverage: this module compiles
    the declared capture jobs into the exact per-frame
    capture schedule (quantised/deduped timestamps,
    missed/duplicate/out-of-range frames, compiled
    filenames with collision and unsafe-name checks,
    size estimates) itself; the frame-capture host
    (givemotion/givemotion MIT per listing only,
    unverified, contract only), browser rendering,
    screenshot capture, encoding, caption burn-in and
    host file write stay outside."""
    return _gate_coverage(FRAMECAP_GUARANTEES, [
        ("declared", "covered",
          "board, contract-only licence"),
         ("scheduled", "covered",
          "jobs, per-frame capture schedule"),
         ("quantised", "covered",
          "grid quantise, dedupe, missed named"),
         ("named", "covered",
          "filename pattern, collisions, unsafe"),
         ("sized", "covered",
          "scaled pixels, format size estimate"),
         ("captioned", "covered",
          "coverage, reading speed"),
         ("rendered", "covered",
          "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, jobs,
    duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "framecap needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("jobs") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "framecap needs rendered, or title+"
                "jobs+duration_s")
        bundle["rendered"] = framecap_compile(
            bundle["title"], bundle["jobs"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = framecap_report(framecap_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد التقاط الإطارات: مهام التقاط "
        "معلنة لكل مشهد بدقة ومقياس جهاز وصيغة "
        "ونمط اسم ملف تُجمَّع إلى جدول التقاط "
        "دقيق لكل إطار بأزمنة مكمّمة على الشبكة "
        "وفائت ومكرر وخارج مدى مسمّى وأسماء "
        "ملفات بفحص تصادم وأمان وأحجام مقدّرة، "
        "والمجهول وخارج الخط والتصادم يحظرون، "
        "وتغطية التعليقات تُقاس، وورقة PNG "
        "وخريطة SVG وفصول وبيان قبل الشحن "
        "(framecap frame capture schedule quantise "
        "filename collision size estimate)",
        "board{name}, licence, title, jobs, "
        "duration_s, captions?, fps?, "
        "quantise_tolerance_ms?, max_frame_bytes?, "
        "max_total_bytes?, "
        "rendered? | title+jobs+duration_s, "
        "accepted?"),
}
