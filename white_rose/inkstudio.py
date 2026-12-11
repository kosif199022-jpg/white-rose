"""بوابة خلايا استوديو الحبر وقشر البصل والتصدير
(film.inkstudio).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``inkstudio`` في القلم الحي (run 117):
الوحدة هنا هي خط زمني لخلايا إطار-بإطار معلنة —
كل خلية بمعرّف وامتداد وعنوان وطبقة ومؤلف —
تُجمَّع إلى ترتيب تسطيح الطبقات لكل إطار،
وأشباح قشر بصل (سابق أحمر وتالٍ أخضر بعتامة
تتناقص مع المسافة)، وتعارضات مؤلفين متعددين
عند تداخل الطبقة نفسها، وعقد تصدير متعدد
الصيغ (تأخيرات GIF بالسنتي-ثانية مع قصّ
وانحراف، وكسور تأخير APNG، وعدد إطارات
WebM/MP4، وتسمية سلسلة PNG) تُقاس ولا
تُفترض، وتغطية التعليقات وسرعة القراءة
تُقاس، وورقة PNG وخريطة SVG وفصول وبيان
تُجمَّع حتميًا وتُهشَّم. نموذج inkstudio مدروس
منها (GPL-3.0 كما دوّنه القلم: تسجيل فقط
DO-NOT-EMBED، المضيف نفسه غير مضمّن) — عقد
فقط، لا مضيف ولا كود منسوخ، وادّعاء ترخيص
قابل للتضمين يُحظر، ولا يُدّعى كتابة أي ملف
مضيف أو صيغة تصدير.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.brushstudio`` مكتبة فرش ووضعيات
بينية ومجموعة تصدير معلنة، و``film.cosprite``
عمليات وكيل على مشروع سبرايت بطبقات مقفلة
بشريًا، و``film.inklayer`` سجلات ضربات حبر،
و``visual.ink_sim`` محاكاة انتشار حبر؛ لا شيء
قبلها جمّع خلايا إطار-بإطار معلنة إلى تسطيح
وأشباح قشر بصل وتعارض مؤلفين وعقد تصدير
بقصّ GIF وانحرافه.

- :func:`inkstudio_compile` تجميع الخلايا وعقد
  التصدير وقياسهما.
- :func:`inkstudio_at` مكدس التسطيح والأشباح
  عند زمن.
- :func:`inkstudio_png_bytes` ورقة اتصال PNG.
- :func:`inkstudio_svg_text` خريطة الطبقات
  وعقد التصدير SVG.
- :func:`inkstudio_chapters_text` فصول الخلايا.
- :func:`inkstudio_manifest_text` بيان الخلايا.
- البوابة ``inkstudio_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, cels, duration_s, fps, width, height,
  onion_before, onion_after, onion_alpha,
  formats, captions, rendered, status, accepted}
  بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف inkstudio (GPL-3.0، تسجيل فقط)
وأي كتابة GIF/APNG/فيديو يبقون خارجًا؛ البوابة
تجمّع وتربط وتحكم هنا محليًا.
"""

import hashlib
import io
import json
import math
from fractions import Fraction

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

CAPABILITY = "film.inkstudio"

INKSTUDIO_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (inkstudio is GPL-3.0, "
     "record-only; studio host stays outside, "
     "no code copied)"),
    ("tracked", "cels carry id, span, label, layer "
     "and author; unlabelled, outside, duplicate-id "
     "and out-of-order cels named"),
    ("celled", "holds compiled per frame with layer "
     "flatten order; gaps, same-layer overlaps and "
     "long holds measured"),
    ("studio", "onion-skin ghosts (previous red, "
     "next green, alpha decaying by distance) and "
     "multiplayer authors compiled; same-layer "
     "overlaps by different authors block"),
    ("exported", "export contract per declared "
     "format: GIF centisecond delays with clamp and "
     "drift, APNG delay fractions, WebM/MP4 frame "
     "counts, PNG-sequence file naming; unknown "
     "formats refused"),
    ("captioned", "caption coverage of the "
     "timeline and reading speed measured; "
     "captions under half the timeline block"),
    ("rendered", "contact sheet, SVG map, chapters "
     "and manifest compiled deterministically and "
     "hashed; tampered blocks"),
)
INKSTUDIO_STATUSES = ("completed", "failed")
INKSTUDIO_MAX_CELS = 65536
INKSTUDIO_FORMATS = ("gif", "apng", "webm", "mp4",
                     "pngseq")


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


def _parse_formats(formats):
    if formats is None:
        formats = ()
    if not isinstance(formats, (list, tuple)):
        raise ValueError("formats must be a list")
    wanted = []
    for fmt in formats:
        name = str(fmt or "").strip().lower()
        if name not in INKSTUDIO_FORMATS:
            raise ValueError(
                "unknown export format %r "
                "(gif/apng/webm/mp4/pngseq)" % (fmt,))
        if name not in wanted:
            wanted.append(name)
    return wanted


def _parse_cels(cels, duration, fps):
    if cels is None:
        cels = []
    if not isinstance(cels, (list, tuple)) \
            or len(cels) > INKSTUDIO_MAX_CELS:
        raise ValueError("cels must be a list")
    parsed, seen, duplicate_ids = [], set(), []
    layers, authors = [], []
    for raw in cels:
        if not isinstance(raw, dict):
            raise ValueError("cel must be a dict")
        cid = str(raw.get("id") or "").strip()
        if not cid:
            raise ValueError("cel id required")
        if cid in seen and cid not in duplicate_ids:
            duplicate_ids.append(cid)
        seen.add(cid)
        start = _num(raw.get("start_s"), "start_s")
        end = _num(raw.get("end_s"), "end_s")
        if end <= start:
            raise ValueError("cel span invalid")
        layer = str(raw.get("layer") or "").strip()
        author = str(raw.get("author") or "").strip()
        if not layer or not author:
            raise ValueError(
                "cel layer and author required")
        if layer not in layers:
            layers.append(layer)
        if author not in authors:
            authors.append(author)
        parsed.append({
            "id": cid, "start_s": round(start, 6),
            "end_s": round(end, 6),
            "label": str(raw.get("label")
                         or "").strip(),
            "layer": layer, "author": author,
            "hold_s": round(end - start, 6),
            "hold_frames": int(round(
                (end - start) * fps)),
            "outside": start < 0 or end > duration})
    return parsed, layers, authors, duplicate_ids


def _overlap_pairs(parsed):
    """Same-layer overlaps split by author agreement:
    one author warns, different authors conflict."""
    overlaps, conflicts = [], []
    for i, a in enumerate(parsed):
        for b in parsed[i + 1:]:
            if a["layer"] != b["layer"]:
                continue
            if a["start_s"] < b["end_s"] - 1e-9 \
                    and b["start_s"] \
                    < a["end_s"] - 1e-9:
                pair = "%s/%s" % (a["id"], b["id"])
                if a["author"] != b["author"]:
                    conflicts.append(pair)
                else:
                    overlaps.append(pair)
    return overlaps, conflicts


def _ghost_rows(parsed, before, after, alpha):
    ghosts, total, peak = {}, 0, 0.0
    for cel in parsed:
        peers = sorted(
            (c for c in parsed
             if c["layer"] == cel["layer"]
             and c["id"] != cel["id"]),
            key=lambda c: (c["start_s"], c["id"]))
        prev = [c for c in peers
                if c["end_s"] <= cel["start_s"] + 1e-9]
        nxt = [c for c in peers
               if c["start_s"] >= cel["end_s"] - 1e-9]
        rows = []
        sides = (
            ("prev", "#e5484d",
             reversed(prev[-before:]) if before
             else []),
            ("next", "#3e9b4f",
             nxt[:after] if after else []))
        for side, tint, chosen in sides:
            for dist, peer in enumerate(chosen,
                                         start=1):
                value = alpha * 0.6 ** (dist - 1)
                rows.append({
                    "cel": peer["id"], "side": side,
                    "distance": dist,
                    "alpha": round(value, 6),
                    "tint": tint})
        ghosts[cel["id"]] = rows
        total += len(rows)
        for row in rows:
            peak = max(peak, row["alpha"])
    return ghosts, total, peak


def _compile_frames(parsed, layers, duration, fps):
    frame_count = int(round(duration * fps))
    if frame_count < 1 or frame_count > 10000000:
        raise ValueError("frame count out of range")
    frames, gap_frames = [], 0
    for index in range(frame_count):
        t = index / fps
        active = [c for c in parsed
                  if c["start_s"] <= t < c["end_s"]]
        active.sort(key=lambda c: (
            layers.index(c["layer"]), c["start_s"],
            c["id"]))
        if not active:
            gap_frames += 1
        frames.append({
            "frame": index, "t": round(t, 6),
            "cels": [c["id"] for c in active],
            "layers": [c["layer"] for c in active],
            "authors": sorted({c["author"]
                               for c in active})})
    return frames, frame_count, gap_frames


def _compile_segments(parsed, duration):
    bounds = sorted({0.0, duration} | {
        min(max(c[k], 0.0), duration)
        for c in parsed for k in ("start_s", "end_s")})
    segments = []
    for lo, hi in zip(bounds, bounds[1:]):
        if hi - lo <= 1e-9:
            continue
        active = [c["id"] for c in parsed
                  if c["start_s"] <= lo + 1e-9
                  and c["end_s"] >= hi - 1e-9]
        if active:
            segments.append({
                "start_s": round(lo, 6),
                "end_s": round(hi, 6),
                "span_s": round(hi - lo, 6),
                "cels": sorted(active)})
    return segments


def _export_contract(wanted, segments, covered_s,
                     frame_count, duration, fps,
                     width, height, title):
    exports = {}
    for name in wanted:
        if name == "gif":
            delays = [max(2, int(round(
                s["span_s"] * 100))) for s in segments]
            clamped = sum(
                1 for s, d in zip(segments, delays)
                if d > round(s["span_s"] * 100))
            total_cs = sum(delays)
            exports[name] = {
                "frames": len(segments),
                "delays_cs": delays,
                "clamped_delays": clamped,
                "duration_s": round(total_cs / 100, 6),
                "drift_s": round(total_cs / 100
                                 - covered_s, 6)}
        elif name == "apng":
            delays = []
            for seg in segments:
                frac = Fraction(seg["span_s"]) \
                    .limit_denominator(1000)
                delays.append([frac.numerator,
                               frac.denominator])
            exports[name] = {
                "frames": len(segments),
                "delays": delays,
                "duration_s": round(covered_s, 6),
                "drift_s": 0.0}
        elif name in ("webm", "mp4"):
            exports[name] = {
                "frames": frame_count, "fps": fps,
                "duration_s": round(duration, 6),
                "est_bytes": int(round(
                    duration * width * height * fps
                    * 0.05 / 8))}
        else:
            pad = max(4, len(str(
                max(frame_count - 1, 0))))
            slug = "".join(
                ch if ch.isalnum() or ch in "-_"
                else "_" for ch in title)
            exports[name] = {
                "files": frame_count, "pad": pad,
                "first": "%s_%s.png"
                         % (slug, str(0).zfill(pad)),
                "last": "%s_%s.png" % (
                    slug,
                    str(frame_count - 1).zfill(pad))}
    return exports


def _parse_captions(captions, duration):
    caption_spans = []
    for raw in captions or []:
        if not isinstance(raw, dict):
            raise ValueError("caption must be a dict")
        start = _num(raw.get("start_s"), "cap start")
        end = _num(raw.get("end_s"), "cap end")
        if start < 0 or end <= start \
                or end > duration:
            raise ValueError("caption span invalid")
        caption_spans.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "text": str(raw.get("text")
                        or "").strip()})
    cursor_t = covered = 0.0
    for cap_item in sorted(
            caption_spans, key=lambda c: c["start_s"]):
        if cap_item["end_s"] > cursor_t:
            covered += cap_item["end_s"] - max(
                cursor_t, cap_item["start_s"])
            cursor_t = cap_item["end_s"]
    fast_captions = [
        c["text"][:24] for c in caption_spans
        if c["text"] and len(c["text"].split())
        / max(c["end_s"] - c["start_s"], 1e-9) > 4.0]
    return caption_spans, covered, fast_captions


def inkstudio_compile(title, cels, duration_s, fps=12,
                      width=1920, height=1080,
                      onion_before=2, onion_after=1,
                      onion_alpha=0.35,
                      formats=INKSTUDIO_FORMATS,
                      captions=None):
    """Compile declared frame-by-frame cels
    [{id, start_s, end_s, label, layer, author}]
    to per-frame flatten order, onion-skin ghosts,
    multiplayer author conflicts and the per-format
    export contract (GIF delays quantized to
    centiseconds with the 2cs floor, APNG delay
    fractions, video frame counts, PNG-sequence
    naming). Structural problems raise."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("inkstudio title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    alpha = _num(onion_alpha, "onion_alpha")
    before = _num(onion_before, "onion_before")
    after = _num(onion_after, "onion_after")
    if min(duration, fps, width, height) <= 0 \
            or not 0.0 < alpha <= 1.0 \
            or before != int(before) \
            or after != int(after) \
            or not 0 <= before <= 8 \
            or not 0 <= after <= 8:
        raise ValueError(
            "duration/fps/frame > 0, onion_alpha "
            "in (0,1], onion counts int 0..8")
    wanted = _parse_formats(formats)
    parsed, layers, authors, duplicate_ids = \
        _parse_cels(cels, duration, fps)
    starts = [c["start_s"] for c in parsed]
    out_of_order = sum(
        1 for a, b in zip(starts, starts[1:])
        if b < a)
    layer_starts = {}
    for cel in parsed:
        layer_starts.setdefault(
            cel["layer"], []).append(cel["start_s"])
    duplicate_starts = sum(
        len(v) - len(set(v))
        for v in layer_starts.values())
    overlaps, conflicts = _overlap_pairs(parsed)
    ghosts, ghost_total, ghost_max = _ghost_rows(
        parsed, int(before), int(after), alpha)
    frames, frame_count, gap_frames = \
        _compile_frames(parsed, layers, duration, fps)
    segments = _compile_segments(parsed, duration)
    covered_s = sum(s["span_s"] for s in segments)
    exports = _export_contract(
        wanted, segments, covered_s, frame_count,
        duration, fps, width, height, title)
    caption_spans, covered, fast_captions = \
        _parse_captions(captions, duration)
    layer_counts = {name: sum(
        1 for c in parsed if c["layer"] == name)
        for name in layers}
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "onion_before": int(before),
        "onion_after": int(after),
        "onion_alpha": round(alpha, 6),
        "formats": wanted, "cels": parsed,
        "layers": layers, "authors": authors,
        "ghosts": ghosts, "frames": frames,
        "segments": segments, "exports": exports,
        "captions": caption_spans,
        "stats": {
            "cels": len(parsed),
            "layers": len(layers),
            "layer_counts": layer_counts,
            "authors": len(authors),
            "frames": frame_count,
            "segments": len(segments),
            "covered_s": round(covered_s, 6),
            "gap_frames": gap_frames,
            "gap_s": round(gap_frames / fps, 6),
            "hold_max_s": max(
                [c["hold_s"] for c in parsed]
                or [0.0]),
            "long_holds": [c["id"] for c in parsed
                           if c["hold_s"] > 2.0],
            "onion_ghosts": ghost_total,
            "onion_max_alpha": round(ghost_max, 6),
            "overlaps": overlaps,
            "author_conflicts": conflicts,
            "formats": wanted,
            "gif_drift_s": exports.get(
                "gif", {}).get("drift_s", 0.0),
            "gif_clamped": exports.get(
                "gif", {}).get("clamped_delays", 0),
            "captions": len(caption_spans),
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "unlabelled": [c["id"] for c in parsed
                           if not c["label"]],
            "outside_cels": [c["id"] for c in parsed
                             if c["outside"]],
            "duplicate_ids": duplicate_ids,
            "duplicate_starts": duplicate_starts,
            "out_of_order": out_of_order,
            "single_cel_layers": [
                name for name in layers
                if layer_counts[name] == 1],
            "no_cels": not parsed,
            "no_formats": not wanted}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def inkstudio_at(title, cels, duration_s, time_s,
                 **kwargs):
    """Flatten stack + onion ghosts at one time;
    out-of-range times are refused."""
    req = inkstudio_compile(title, cels, duration_s,
                            **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    index = min(int(t * req["fps"]),
                len(req["frames"]) - 1)
    frame = req["frames"][index]
    return {"t": round(t, 6), "frame": frame["frame"],
            "cels": frame["cels"],
            "layers": frame["layers"],
            "authors": frame["authors"],
            "ghosts": {cid: req["ghosts"].get(cid, [])
                       for cid in frame["cels"]},
            "gap": not frame["cels"]}


def inkstudio_chapters_text(title, cels, duration_s,
                            **kwargs):
    """One chapter line per cel."""
    req = inkstudio_compile(title, cels, duration_s,
                            **kwargs)
    lines = [
        "%s %.3f..%.3f layer %s author %s hold %.2fs "
        "ghosts %d %s"
        % (c["id"], c["start_s"], c["end_s"],
           c["layer"], c["author"], c["hold_s"],
           len(req["ghosts"].get(c["id"], [])),
           c["label"])
        for c in req["cels"]]
    return "\n".join(lines) + ("\n" if lines else "")


def inkstudio_manifest_text(title, cels, duration_s,
                            **kwargs):
    """Cel/onion/export compile manifest."""
    req = inkstudio_compile(title, cels, duration_s,
                            **kwargs)
    st = req["stats"]
    lines = ["# inkstudio %s %.3fs %d cels %d layers "
             "%d authors %d frames %d segments "
             "ghosts %d formats %s captions %.0f%% "
             "sha %s"
             % (req["title"], st["covered_s"],
                st["cels"], st["layers"],
                st["authors"], st["frames"],
                st["segments"], st["onion_ghosts"],
                ",".join(st["formats"]),
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for cel in req["cels"]:
        lines.append(
            "cel %s %.3f..%.3f layer %s author %s "
            "hold %.2fs/%df ghosts %d %s"
            % (cel["id"], cel["start_s"],
               cel["end_s"], cel["layer"],
               cel["author"], cel["hold_s"],
               cel["hold_frames"],
               len(req["ghosts"].get(cel["id"], [])),
               cel["label"]))
    for name in req["formats"]:
        lines.append("export %s %s"
                     % (name, req["exports"][name]))
    for cap_item in req["captions"]:
        lines.append("caption %.3f..%.3f %s"
                     % (cap_item["start_s"],
                        cap_item["end_s"],
                        cap_item["text"]))
    lines.append("gap %.3fs conflicts %s overlaps %s"
                 % (st["gap_s"],
                    st["author_conflicts"],
                    st["overlaps"]))
    return "\n".join(lines) + "\n"


_AUTHOR_RGB = ((95, 209, 201), (150, 190, 255),
               (232, 179, 75), (200, 120, 220),
               (120, 220, 140), (240, 140, 140))
_AUTHOR_HEX = ("#5fd1c9", "#96beff", "#e8b34b",
               "#c878dc", "#78dc8c", "#f08c8c")


def inkstudio_png_bytes(title, cels, duration_s,
                        **kwargs):
    """Contact sheet: layer lanes + onion ghosts."""
    from PIL import Image, ImageDraw
    req = inkstudio_compile(title, cels, duration_s,
                            **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "inkstudio %s: %d cels %d layers "
              "%d authors %d frames ghosts %d "
              "formats %s"
              % (req["title"], st["cels"],
                 st["layers"], st["authors"],
                 st["frames"], st["onion_ghosts"],
                 ",".join(st["formats"])),
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)
    lane_h = min(90, 380 // max(len(req["layers"]), 1))
    for li, layer in enumerate(req["layers"]):
        y0 = 70 + li * (lane_h + 18)
        draw.text((30, y0 + 4), layer[:10],
                  fill=(180, 180, 195))
        draw.rectangle([110, y0, 1030, y0 + lane_h],
                       fill=(38, 44, 66),
                       outline=(90, 100, 130))
        for cel in req["cels"]:
            if cel["layer"] != layer:
                continue
            x0 = 110 + cel["start_s"] / total * 920
            x1 = 110 + cel["end_s"] / total * 920
            colour = _AUTHOR_RGB[
                req["authors"].index(cel["author"])
                % len(_AUTHOR_RGB)]
            draw.rectangle(
                [x0, y0 + 6, x1, y0 + lane_h - 6],
                fill=colour)
            draw.text((x0 + 4, y0 + 10),
                      "%s %s" % (cel["id"],
                                 cel["author"][-1:]),
                      fill=(20, 20, 28))
            for ghost in req["ghosts"].get(
                    cel["id"], []):
                gx = x0 - 8 \
                    if ghost["side"] == "prev" \
                    else x1 + 2
                tint = (229, 72, 77) \
                    if ghost["side"] == "prev" \
                    else (62, 155, 79)
                draw.rectangle(
                    [gx, y0 + lane_h - 16, gx + 6,
                     y0 + lane_h - 6], fill=tint)
    cap_y = 70 + len(req["layers"]) * (lane_h + 18) + 10
    for cap_item in req["captions"]:
        x0 = 110 + cap_item["start_s"] / total * 920
        x1 = 110 + cap_item["end_s"] / total * 920
        draw.rectangle([x0, cap_y, x1, cap_y + 20],
                       outline=(150, 190, 255),
                       width=1)
        draw.text((x0 + 3, cap_y + 4),
                  cap_item["text"][:18],
                  fill=(180, 210, 255))
    lines = [
        "segments %d gap %.2fs hold max %.1fs "
        "conflicts %d"
        % (st["segments"], st["gap_s"],
           st["hold_max_s"],
           len(st["author_conflicts"])),
        "gif drift %.3fs clamped %d captions %.0f%%"
        % (st["gif_drift_s"], st["gif_clamped"],
           100 * st["caption_coverage"]),
        "lane = layer, colour = author, "
        "red/green ticks = onion ghosts",
        "inkstudio sha %s" % req["sha256"][:16]]
    y = 556
    for line in lines:
        draw.text((90, y), line, fill=(180, 240, 200))
        y += 22
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def inkstudio_svg_text(title, cels, duration_s,
                       **kwargs):
    """Layer lanes + export contract as SVG."""
    req = inkstudio_compile(title, cels, duration_s,
                            **kwargs)
    st = req["stats"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="420">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>']
    total = max(req["duration_s"], 1e-9)
    lane_h = min(80, 260 // max(len(req["layers"]), 1))
    for li, layer in enumerate(req["layers"]):
        y0 = 40 + li * (lane_h + 16)
        parts.append(
            '<text x="10" y="%d" fill="#b4b4c3" '
            'font-size="12">%s</text>'
            '<rect x="90" y="%d" width="830" '
            'height="%d" fill="#262c42"/>'
            % (y0 + 16, layer[:10], y0, lane_h))
        for cel in req["cels"]:
            if cel["layer"] != layer:
                continue
            x = 90 + cel["start_s"] / total * 830
            w = (cel["end_s"] - cel["start_s"]) \
                / total * 830
            colour = _AUTHOR_HEX[
                req["authors"].index(cel["author"])
                % len(_AUTHOR_HEX)]
            parts.append(
                '<rect x="%.1f" y="%d" width="%.1f" '
                'height="%d" fill="%s"/>'
                '<text x="%.1f" y="%d" '
                'fill="#14141c" font-size="12">'
                '%s %s</text>'
                % (x, y0 + 4, w, lane_h - 8, colour,
                   x + 4, y0 + 20, cel["id"],
                   cel["author"]))
    parts.append(
        '<text x="40" y="395" fill="#b4b4c3" '
        'font-size="13">inkstudio %s: %d cels, '
        '%d layers, %d authors, %d frames, '
        'ghosts %d, formats %s, gif drift %.3fs, '
        'captions %.0f%%</text>'
        % (req["title"], st["cels"], st["layers"],
           st["authors"], st["frames"],
           st["onion_ghosts"],
           ",".join(st["formats"]),
           st["gif_drift_s"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 12),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "onion_before": d.get("onion_before", 2),
            "onion_after": d.get("onion_after", 1),
            "onion_alpha": d.get("onion_alpha", 0.35),
            "formats": d.get(
                "formats", list(INKSTUDIO_FORMATS)),
            "captions": d.get("captions")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("inkstudio-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence")
                  or "").strip().lower()
    if licence != "contract-only":
        add("inkstudio-licence", "error",
            "licence %r is not contract-only "
            "(inkstudio is GPL-3.0, record-only; "
            "contract only, host outside)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = inkstudio_compile(
            d.get("title"), d.get("cels"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("inkstudio-invalid-input", "error",
            str(exc),
            "declare cels the compiler can hold",
            "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"cels": st["cels"],
                 "frames": st["frames"],
                 "segments": st["segments"],
                 "onion_ghosts": st["onion_ghosts"],
                 "formats": st["formats"],
                 "sha256": proof["sha256"]}
        if st["no_cels"]:
            add("inkstudio-no-cels", "error",
                "no cels declared",
                "declare the frame-by-frame cels",
                "tracked")
        if st["duplicate_ids"]:
            add("inkstudio-duplicate-id", "error",
                "duplicate cel id(s) %s"
                % (st["duplicate_ids"],),
                "one id per cel", "tracked")
        if st["outside_cels"]:
            add("inkstudio-cel-outside", "error",
                "cel(s) %s outside the timeline"
                % (st["outside_cels"],),
                "keep cels inside the duration",
                "tracked")
        if st["author_conflicts"]:
            add("inkstudio-author-conflict", "error",
                "same-layer overlap by different "
                "authors: %s"
                % (st["author_conflicts"],),
                "one author owns a layer span at a "
                "time; split or hand off", "studio")
        if st["no_formats"]:
            add("inkstudio-no-formats", "error",
                "no export formats declared",
                "declare gif/apng/webm/mp4/pngseq",
                "exported")
        if st["caption_coverage"] < 0.5:
            add("inkstudio-caption-coverage", "error",
                "captions cover only %.0f%% of "
                "the timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("inkstudio-unlabelled", "warning",
                "unlabelled cel(s) %s"
                % (st["unlabelled"],),
                "label every cel", "tracked")
        if st["gap_s"] > 0:
            add("inkstudio-gap", "warning",
                "%.2fs with no cel on any layer"
                % st["gap_s"],
                "cover the timeline or accept the gap",
                "celled")
        if st["overlaps"]:
            add("inkstudio-overlap", "warning",
                "same-layer overlap by one author: %s"
                % (st["overlaps"],),
                "one cel per layer at a time",
                "celled")
        if st["long_holds"]:
            add("inkstudio-long-hold", "warning",
                "hold over 2s: %s"
                % (st["long_holds"],),
                "split long holds or accept "
                "stillness", "celled")
        if st["authors"] == 1 and st["cels"]:
            add("inkstudio-single-author", "warning",
                "one author on every cel; "
                "multiplayer contract unexercised",
                "declare the real authors", "studio")
        if proof["onion_alpha"] > 0.6:
            add("inkstudio-onion-alpha", "warning",
                "onion alpha %.2f may hide the "
                "live cel" % proof["onion_alpha"],
                "keep ghost alpha at or under 0.6",
                "studio")
        if st["gif_clamped"]:
            add("inkstudio-gif-clamp", "warning",
                "%d GIF delay(s) clamped to the "
                "2cs floor, drift %.3fs"
                % (st["gif_clamped"],
                   st["gif_drift_s"]),
                "lower fps or merge short cels "
                "for GIF", "exported")
        if abs(st["gif_drift_s"]) > 0.1:
            add("inkstudio-gif-drift", "warning",
                "GIF duration drifts %.3fs from "
                "the cel timeline"
                % st["gif_drift_s"],
                "align cel spans to centiseconds",
                "exported")
        if st["single_cel_layers"]:
            add("inkstudio-single-cel-layer",
                "warning",
                "layer(s) with one cel: %s"
                % (st["single_cel_layers"],),
                "merge or animate the layer",
                "celled")
        if st["fast_captions"]:
            add("inkstudio-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["out_of_order"]:
            add("inkstudio-out-of-order", "warning",
                "%d cel(s) out of start order"
                % st["out_of_order"],
                "sort the cel list", "tracked")
        if st["duplicate_starts"]:
            add("inkstudio-duplicate-start",
                "warning",
                "%d duplicate cel start(s) on a "
                "layer" % st["duplicate_starts"],
                "one cel per layer per time",
                "tracked")
        if complete:
            if rendered != proof:
                add("inkstudio-rendered-mismatch",
                    "error",
                    "rendered cel compile differs "
                    "from inkstudio_compile output",
                    "ship inkstudio_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in INKSTUDIO_STATUSES:
        add("inkstudio-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("inkstudio-output-failed", "error",
            "inkstudio marked failed",
            "recompile the cels; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "inkstudio", raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "inkstudio",
        ("board", "licence", "title", "cels",
         "duration_s"), _compile_kwargs)


def inkstudio_plan(d):
    """Plan the ink-studio gate. ``d`` is
    {"board": {"name"}, "licence": "contract-only",
    "title", "cels", "duration_s", "fps", "width",
    "height", "onion_before", "onion_after",
    "onion_alpha", "formats", "captions",
    "rendered": <inkstudio_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("inkstudio", _normalise,
                      _evaluate, d)


def inkstudio_check(plan):
    """Validate an :func:`inkstudio_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("inkstudio", "a", _evaluate,
                       inkstudio_coverage, plan)


def inkstudio_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(inkstudio_check,
                        inkstudio_text, plan)


def inkstudio_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("inkstudio", inkstudio_check,
                      plan)


def inkstudio_coverage():
    """The seven ink-studio guarantees, all
    enforced, plus honest pipeline coverage: this
    module compiles declared cels to per-frame
    flatten order, onion-skin ghosts, author
    conflicts and the multi-format export contract
    itself; the inkstudio host (GPL-3.0,
    record-only, contract only) and any
    GIF/APNG/video write stay outside."""
    return _gate_coverage(INKSTUDIO_GUARANTEES, [
        ("declared", "covered",
         "board, contract-only licence"),
        ("tracked", "covered", "cels declared"),
        ("celled", "covered",
         "holds, flatten order, gaps"),
        ("studio", "covered",
         "onion ghosts, author conflicts"),
        ("exported", "covered",
         "gif/apng/webm/mp4/pngseq contract"),
        ("captioned", "covered",
         "coverage, reading speed"),
        ("rendered", "covered",
         "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, cels,
    duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما
    هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "inkstudio needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("cels") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "inkstudio needs rendered, or "
                "title+cels+duration_s")
        bundle["rendered"] = inkstudio_compile(
            bundle["title"], bundle["cels"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = inkstudio_report(inkstudio_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة خلايا استوديو الحبر وقشر البصل "
        "والتصدير: خلايا إطار-بإطار معلنة بطبقة "
        "ومؤلف تُجمَّع إلى ترتيب تسطيح لكل إطار "
        "وأشباح قشر بصل (سابق أحمر وتالٍ أخضر "
        "بعتامة متناقصة) وتعارضات مؤلفين عند "
        "تداخل الطبقة نفسها، وعقد تصدير GIF "
        "بقصّ سنتي-ثانية وانحراف وAPNG بكسور "
        "تأخير وWebM/MP4 بعدد إطارات وسلسلة "
        "PNG بتسمية، وفجوات واحتجازات طويلة "
        "وتغطية تعليقات تُقاس، وورقة PNG وخريطة "
        "SVG وفصول وبيان قبل الشحن",
        "board{name}, licence, title, cels, "
        "duration_s, fps?, width?, height?, "
        "onion_before?, onion_after?, "
        "onion_alpha?, formats?, captions?, "
        "rendered? | title+cels+duration_s, "
        "accepted?"),
}
