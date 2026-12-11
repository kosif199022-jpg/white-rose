"""بوابة عقد البكسل الطبقي إلى متجه نظيف
(film.pixvec).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``pixvec`` في القلم الحي (run 129،
ad4be40..272516a): طبقات بكسل معلنة تتشارك لوحة
واحدة ولوحة ألوان مقفلة، تُدمج خلايا الحبر هنا
محليًا جشعًا إلى مستطيلات قصوى لكل طبقة ولون مع
إثبات أن مجموع مساحاتها يساوي عدد الحبر تمامًا،
ويُصدَر مسار SVG نظيف واحد لكل طبقة ولون مع قياس
توفير البايتات مقابل مستطيل لكل بكسل، وحساب
حجب المركّب، وإطارات حركة معلنة بإزاحات لكل
طبقة. نموذج baipix/baipix مدروس منها (MIT حسب
القائمة فقط، غير موثقة كما دوّن القلم؛ المضيف
نفسه غير مضمّن) — عقد فقط، لا مضيف ولا كود
منسوخ، ولا يُدّعى أن محرر بكسل أو ترميز GIF/APNG
حقيقيًا نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـpixvec في الوردة):
``film.pgrid`` شبكة نصية واحدة تُقاس وحدها؛
``film.cosprite`` عمليات تحرير وكيل على سبرايت
واحد؛ لا شيء قبلها جمّع طبقات بكسل معلنة إلى
مستطيلات قصوى بمساحة دقيقة ومسار لكل لون وحجب
مركّب وإطارات بإزاحات.

- :func:`pixvec_compile` تجميع الطبقات وقياسه.
- :func:`pixvec_at` إطار الحركة عند زمن.
- :func:`pixvec_png_bytes` ورقة اتصال PNG.
- :func:`pixvec_svg_text` المتجه النظيف SVG.
- :func:`pixvec_chapters_text` فصول الطبقات.
- :func:`pixvec_manifest_text` بيان التجميع.
- البوابة ``pixvec_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, layers, palette, duration_s, captions,
  frames, min_merge_ratio, rendered, status,
  accepted} بسبع ضمانات. الإعفاءات بكود دقيق +
  سبب.

حد صريح: مضيف baipix/baipix (رخصة غير موثقة،
عقد فقط) وأدوات الفرشاة وتظليل الحجم الأيزومتري
وترميز GIF/APNG وكتابة ملفات المضيف يبقون
خارجًا؛ البوابة تجمّع وتقيس وتحكم هنا محليًا.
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
from .gate_report import \
    gate_finding_adder_declared as \
    _gate_finding_adder_declared
from .gate_report import \
    gate_normalise as _gate_normalise
from .pgrid import _clean_rows, _lock_palette

CAPABILITY = "film.pixvec"

PIXVEC_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(baipix/baipix MIT per listing only, unverified; "
     "host stays outside, no code copied)"),
    ("layered", "pixel layers declared with id, label, "
     "z-order, opacity and rectangular rows sharing one "
     "canvas size; stack ordered back to front"),
    ("merged", "ink cells merged greedily into maximal "
     "rectangles per layer and colour; rectangle areas "
     "sum exactly to the ink count, no cell lost or "
     "double-drawn"),
    ("vector", "one clean SVG path per layer and colour "
     "from the merged rectangles, with the byte saving "
     "against a naive one-rect-per-pixel SVG measured"),
    ("framed", "animation frames declared with start, "
     "duration and per-layer offsets; unknown layers "
     "and out-of-timeline frames named, coverage, "
     "overlaps and gaps measured"),
    ("captioned", "caption coverage of the timeline "
     "and reading speed measured; captions under "
     "half the timeline block"),
    ("rendered", "contact sheet, SVG stack, chapters "
     "and manifest compiled deterministically and "
     "hashed; tampered blocks"),
)
PIXVEC_STATUSES = ("completed", "failed")
PIXVEC_MAX_ITEMS = 65536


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


def _item_id(item, kind):
    if not isinstance(item, dict):
        raise ValueError("%s must be a dict" % kind)
    wid = str(item.get("id") or "").strip()
    if not wid:
        raise ValueError("%s needs id" % kind)
    return wid


def _dup_ids(rows):
    counts = {}
    for row in rows:
        counts[row["id"]] = counts.get(row["id"], 0) + 1
    return sorted(k for k, v in counts.items() if v > 1)


def _merge_rects(rows, locked):
    """Greedy maximal rectangles: scan order, grow
    right then down while the whole span is the same
    unvisited ink char. Returns (rects, ink cells)."""
    height, width = len(rows), len(rows[0])
    ink = [(x, y, rows[y][x])
           for y in range(height) for x in range(width)
           if rows[y][x] in locked
           and locked[rows[y][x]] != "transparent"]
    visited = [[False] * width for _ in range(height)]
    rects = []
    for y in range(height):
        for x in range(width):
            char = rows[y][x]
            if visited[y][x] or char not in locked \
                    or locked[char] == "transparent":
                continue
            w = 1
            while x + w < width \
                    and not visited[y][x + w] \
                    and rows[y][x + w] == char:
                w += 1
            h = 1
            while y + h < height and all(
                    not visited[y + h][x + dx]
                    and rows[y + h][x + dx] == char
                    for dx in range(w)):
                h += 1
            for dy in range(h):
                for dx in range(w):
                    visited[y + dy][x + dx] = True
            rects.append({"char": char,
                          "colour": locked[char],
                          "x": x, "y": y, "w": w, "h": h,
                          "area": w * h})
    return rects, ink


def _layer_rows(layers, locked, unknown_chars, dims_seen):
    rows = []
    for item in layers or []:
        lid = _item_id(item, "layer")
        z = item.get("z")
        if not isinstance(z, int) or isinstance(z, bool):
            raise ValueError("layer z must be an int")
        opacity = _num(item.get("opacity", 1.0), "opacity")
        if not 0.0 <= opacity <= 1.0:
            raise ValueError("opacity 0..1")
        grid = _clean_rows(item.get("rows"))
        height, width = len(grid), len(grid[0])
        dims_seen.add((width, height))
        for line in grid:
            for char in line:
                if char not in locked:
                    unknown_chars.add(char)
        rects, ink = _merge_rects(grid, locked)
        rect_area = sum(r["area"] for r in rects)
        paths = {}
        for rect in rects:
            paths.setdefault(rect["char"], []).append(
                "M%d %dh%dv%dh%dZ" % (
                    rect["x"], rect["y"], rect["w"],
                    rect["h"], -rect["w"]))
        orphans = [
            [x, y, char] for x, y, char in ink
            if not any(0 <= x + dx < width
                       and 0 <= y + dy < height
                       and grid[y + dy][x + dx] == char
                       for dx, dy in ((1, 0), (-1, 0),
                                      (0, 1), (0, -1)))]
        xs = [x for x, _y, _c in ink]
        ys = [y for _x, y, _c in ink]
        rows.append({
            "id": lid,
            "label": str(item.get("label") or "").strip(),
            "z": z, "opacity": round(opacity, 6),
            "width": width, "height": height,
            "rows": grid, "ink_cells": len(ink),
            "rects": rects, "rect_count": len(rects),
            "rect_area": rect_area,
            "area_exact": rect_area == len(ink),
            "merge_ratio": round(
                len(ink) / len(rects), 6) if rects else 0.0,
            "paths": [
                {"char": char, "colour": locked[char],
                 "rects": len(paths[char]),
                 "d": "".join(paths[char])}
                for char in sorted(paths)],
            "orphans": orphans,
            "bbox": ([min(xs), min(ys), max(xs), max(ys)]
                     if ink else None)})
    rows.sort(key=lambda r: (r["z"], r["id"]))
    return rows


def _occlusion(layer_rows, locked, canvas_w, canvas_h,
               dims_seen):
    """A cell is occluded for a layer when a fully
    opaque layer above it has ink there (same canvas
    only); also the composite ink cell count."""
    occluded = {r["id"]: 0 for r in layer_rows}
    composite = 0
    if len(dims_seen) <= 1 and layer_rows:
        for y in range(canvas_h):
            for x in range(canvas_w):
                stack = [
                    r for r in layer_rows
                    if r["opacity"] > 0
                    and r["rows"][y][x] in locked
                    and locked[r["rows"][y][x]]
                    != "transparent"]
                if stack:
                    composite += 1
                for row in stack[:-1]:
                    if any(above["opacity"] >= 1.0
                           for above in stack
                           if above["z"] > row["z"]):
                        occluded[row["id"]] += 1
    for row in layer_rows:
        row["occluded_cells"] = occluded[row["id"]]
        row["fully_occluded"] = bool(
            row["ink_cells"]
            and occluded[row["id"]] >= row["ink_cells"])
    return composite


def _frame_rows(frames, layer_rows, canvas_w, canvas_h,
                duration):
    layer_ids = {r["id"] for r in layer_rows}
    unknown, clipped, rows = set(), [], []
    for item in frames or []:
        fid = _item_id(item, "frame")
        at_s = _num(item.get("at_s", 0.0), "frame at_s")
        dur = _num(item.get("duration_s"),
                   "frame duration_s")
        if dur <= 0:
            raise ValueError("frame duration_s > 0")
        offsets_in = item.get("offsets") or {}
        if not isinstance(offsets_in, dict):
            raise ValueError("frame offsets must be a dict")
        offsets = {}
        for lid, vec in sorted(offsets_in.items()):
            if str(lid) not in layer_ids:
                unknown.add(str(lid))
            if not isinstance(vec, (list, tuple)) \
                    or len(vec) != 2 or any(
                        not isinstance(v, int)
                        or isinstance(v, bool) for v in vec):
                raise ValueError(
                    "offset [dx, dy] ints per layer")
            offsets[str(lid)] = [vec[0], vec[1]]
            row = next((r for r in layer_rows
                        if r["id"] == str(lid)), None)
            if row is not None and row["bbox"] is not None:
                x0, y0, x1, y1 = row["bbox"]
                if x0 + vec[0] < 0 or y0 + vec[1] < 0 \
                        or x1 + vec[0] >= canvas_w \
                        or y1 + vec[1] >= canvas_h:
                    clipped.append("%s:%s" % (fid, lid))
        rows.append({
            "id": fid,
            "label": str(item.get("label") or "").strip(),
            "at_s": round(at_s, 6),
            "duration_s": round(dur, 6),
            "end_s": round(at_s + dur, 6),
            "offsets": offsets,
            "outside": bool(at_s < 0
                            or at_s + dur > duration)})
    spans = sorted(
        (max(0.0, f["at_s"]), min(duration, f["end_s"]))
        for f in rows)
    covered, cur, overlaps = 0.0, None, 0
    for start, end in spans:
        if end <= start:
            continue
        if cur is None or start >= cur[1]:
            if cur is not None:
                covered += cur[1] - cur[0]
            cur = [start, end]
        else:
            overlaps += 1
            cur[1] = max(cur[1], end)
    if cur is not None:
        covered += cur[1] - cur[0]
    return rows, unknown, clipped, covered, overlaps


def _caption_rows(captions, duration):
    rows, spans, fast = [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"), "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start or start < 0:
            raise ValueError("caption needs 0 <= start < end")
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


def pixvec_compile(title, layers, palette, duration_s,
                   captions=None, frames=None,
                   min_merge_ratio=1.2):
    """Compile declared pixel layers sharing one canvas
    and a locked palette into maximal rectangles per
    colour (areas sum exactly to the ink count), one
    clean SVG path per layer and colour with the
    measured byte saving against naive per-pixel
    rects, composite occlusion accounting and declared
    animation frames with per-layer offsets.
    Structural problems raise."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("pixvec title required")
    duration = _num(duration_s, "duration_s")
    min_merge = _num(min_merge_ratio, "min_merge_ratio")
    if duration <= 0 or min_merge < 1.0:
        raise ValueError("duration/merge cap out of range")
    locked = _lock_palette(palette)
    for name, value in (("layers", layers),
                        ("captions", captions),
                        ("frames", frames)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > PIXVEC_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)
    unknown_chars, dims_seen = set(), set()
    layer_rows = _layer_rows(layers, locked,
                             unknown_chars, dims_seen)
    canvas_w = layer_rows[0]["width"] if layer_rows else 0
    canvas_h = layer_rows[0]["height"] if layer_rows else 0
    composite_ink = _occlusion(layer_rows, locked,
                               canvas_w, canvas_h, dims_seen)
    total_ink = sum(r["ink_cells"] for r in layer_rows)
    total_rects = sum(r["rect_count"] for r in layer_rows)
    svg_chars = sum(len(p["d"]) + 40
                    for r in layer_rows for p in r["paths"])
    naive_chars = total_ink * 46
    frame_rows, unknown_frame_layers, clipped, \
        frame_covered, overlaps = _frame_rows(
            frames, layer_rows, canvas_w, canvas_h, duration)
    caption_rows, covered, fast_captions = _caption_rows(
        captions, duration)
    used_chars = {p["char"] for r in layer_rows
                  for p in r["paths"]}
    z_counts = {}
    for row in layer_rows:
        z_counts[row["z"]] = z_counts.get(row["z"], 0) + 1
    out = {
        "title": title,
        "canvas": {"width": canvas_w, "height": canvas_h},
        "duration_s": round(duration, 6),
        "min_merge_ratio": round(min_merge, 6),
        "palette": locked,
        "layers": layer_rows, "frames": frame_rows,
        "captions": caption_rows,
        "stats": {
            "layers": len(layer_rows),
            "frames": len(frame_rows),
            "colours": len(used_chars),
            "ink_cells": total_ink,
            "rects": total_rects,
            "merge_ratio": round(
                total_ink / total_rects, 6)
            if total_rects else 0.0,
            "area_exact": all(r["area_exact"]
                              for r in layer_rows),
            "svg_chars": svg_chars,
            "naive_chars": naive_chars,
            "svg_saving": round(
                1.0 - svg_chars / naive_chars, 6)
            if naive_chars else 0.0,
            "composite_ink": composite_ink,
            "composite_coverage": round(
                composite_ink / (canvas_w * canvas_h), 6)
            if canvas_w and canvas_h else 0.0,
            "duplicate_layers": _dup_ids(layer_rows),
            "duplicate_frames": _dup_ids(frame_rows),
            "duplicate_z": sorted(
                z for z, n in z_counts.items() if n > 1),
            "mismatched_dims": sorted(
                "%dx%d" % d for d in dims_seen)
            if len(dims_seen) > 1 else [],
            "unknown_chars": sorted(unknown_chars),
            "unused_palette": sorted(
                c for c, v in locked.items()
                if v != "transparent"
                and c not in used_chars),
            "empty_layers": [r["id"] for r in layer_rows
                             if not r["ink_cells"]],
            "hidden_layers": [r["id"] for r in layer_rows
                              if r["opacity"] <= 0],
            "fully_occluded": [r["id"] for r in layer_rows
                               if r["fully_occluded"]],
            "orphan_count": sum(len(r["orphans"])
                                for r in layer_rows),
            "low_merge_layers": [
                r["id"] for r in layer_rows
                if r["ink_cells"]
                and r["merge_ratio"] < min_merge],
            "unlabelled": [r["id"] for r in layer_rows
                           if not r["label"]],
            "unknown_frame_layers": sorted(
                unknown_frame_layers),
            "frame_outside": [f["id"] for f in frame_rows
                              if f["outside"]],
            "frame_coverage": round(
                frame_covered / duration, 6),
            "frame_overlaps": overlaps,
            "clipped_offsets": clipped,
            "caption_coverage": round(covered / duration, 6),
            "fast_captions": fast_captions,
            "frames_out_of_order": sum(
                1 for a, b in zip(frame_rows, frame_rows[1:])
                if b["at_s"] < a["at_s"]),
            "duplicate_frame_times": (
                len(frame_rows)
                - len({f["at_s"] for f in frame_rows})),
            "no_layers": not layer_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def pixvec_at(title, layers, palette, duration_s,
              time_s, **kwargs):
    """Active animation frame at one time with its
    per-layer offsets and the shifted composite ink
    bbox; out-of-range refused."""
    req = pixvec_compile(title, layers, palette,
                         duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    active = None
    for frame in sorted(req["frames"],
                        key=lambda f: f["at_s"]):
        if frame["at_s"] <= t < frame["end_s"] or (
                t == req["duration_s"]
                and frame["end_s"] == t):
            active = frame
    offsets = active["offsets"] if active else {}
    cells = []
    for row in req["layers"]:
        if row["opacity"] <= 0:
            continue
        dx, dy = offsets.get(row["id"], [0, 0])
        for y, line in enumerate(row["rows"]):
            for x, char in enumerate(line):
                if char in req["palette"] and \
                        req["palette"][char] != "transparent":
                    cells.append((x + dx, y + dy))
    bbox = ([min(c[0] for c in cells),
             min(c[1] for c in cells),
             max(c[0] for c in cells),
             max(c[1] for c in cells)] if cells else None)
    return {"t": round(t, 6),
            "frame": active["id"] if active else None,
            "offsets": offsets, "ink_bbox": bbox,
            "ink_cells": len(cells)}


def pixvec_chapters_text(title, layers, palette,
                         duration_s, **kwargs):
    """One chapter line per layer, back to front."""
    req = pixvec_compile(title, layers, palette,
                         duration_s, **kwargs)
    rows = []
    for layer in req["layers"]:
        rows.append(
            "layer z%d %s ink %d rects %d merge %.2f "
            "paths %d occluded %d"
            % (layer["z"], layer["id"],
               layer["ink_cells"], layer["rect_count"],
               layer["merge_ratio"], len(layer["paths"]),
               layer["occluded_cells"]))
    for frame in req["frames"]:
        rows.append(
            "frame %s %.3f..%.3fs offsets %s"
            % (frame["id"], frame["at_s"],
               frame["end_s"], frame["offsets"]))
    return "\n".join(rows) + ("\n" if rows else "")


def pixvec_manifest_text(title, layers, palette,
                         duration_s, **kwargs):
    """Layer/colour/frame manifest."""
    req = pixvec_compile(title, layers, palette,
                         duration_s, **kwargs)
    st = req["stats"]
    rows = ["# pixvec %s canvas %dx%d %.3fs %d layers "
            "%d frames ink %d rects %d merge %.2f "
            "svg saving %.0f%% captions %.0f%% sha %s"
            % (req["title"], req["canvas"]["width"],
               req["canvas"]["height"], req["duration_s"],
               st["layers"], st["frames"], st["ink_cells"],
               st["rects"], st["merge_ratio"],
               100 * st["svg_saving"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for layer in req["layers"]:
        rows.append(
            "layer %s z%d ink %d rects %d colours %s"
            % (layer["id"], layer["z"],
               layer["ink_cells"], layer["rect_count"],
               ",".join(p["colour"]
                        for p in layer["paths"]) or "-"))
    for frame in req["frames"]:
        rows.append("frame %s at %.3fs for %.3fs"
                    % (frame["id"], frame["at_s"],
                       frame["duration_s"]))
    rows.append("composite %.0f%% orphans %d unused %s"
                % (100 * st["composite_coverage"],
                   st["orphan_count"],
                   st["unused_palette"] or "none"))
    return "\n".join(rows) + "\n"


def pixvec_png_bytes(title, layers, palette,
                     duration_s, **kwargs):
    """Contact sheet: composite pixels, layer stack."""
    from PIL import Image, ImageDraw
    req = pixvec_compile(title, layers, palette,
                         duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "pixvec %s: %d layers %d frames ink %d "
              "rects %d merge %.2f"
              % (req["title"], st["layers"], st["frames"],
                 st["ink_cells"], st["rects"],
                 st["merge_ratio"]),
              fill=(240, 240, 245))
    cw = max(req["canvas"]["width"], 1)
    ch = max(req["canvas"]["height"], 1)
    scale = max(1, int(min(520.0 / cw, 520.0 / ch)))
    ox, oy = 40, 60
    draw.rectangle([ox, oy, ox + cw * scale,
                    oy + ch * scale],
                   outline=(120, 120, 140), width=2)
    for layer in req["layers"]:
        if layer["opacity"] <= 0:
            continue
        for rect in layer["rects"]:
            value = rect["colour"]
            colour = tuple(int(value[i:i + 2], 16)
                           for i in (1, 3, 5))
            draw.rectangle(
                [ox + rect["x"] * scale,
                 oy + rect["y"] * scale,
                 ox + (rect["x"] + rect["w"]) * scale - 1,
                 oy + (rect["y"] + rect["h"]) * scale - 1],
                fill=colour)
    for idx, layer in enumerate(req["layers"]):
        draw.text((620, 60 + idx * 26),
                  "z%d %s ink %d rects %d merge %.2f"
                  % (layer["z"], layer["id"],
                     layer["ink_cells"],
                     layer["rect_count"],
                     layer["merge_ratio"]),
                  fill=(180, 240, 200))
    notes = [
        "composite coverage %.0f%% orphans %d"
        % (100 * st["composite_coverage"],
           st["orphan_count"]),
        "svg %d chars vs naive %d, saving %.0f%%"
        % (st["svg_chars"], st["naive_chars"],
           100 * st["svg_saving"]),
        "frames cover %.0f%% captions %.0f%%"
        % (100 * st["frame_coverage"],
           100 * st["caption_coverage"]),
        "rectangles = merged ink, exact area proof",
        "pixvec sha %s" % req["sha256"][:16]]
    y = 60 + max(len(req["layers"]), 1) * 26 + 18
    for note in notes:
        draw.text((620, y), note[:62],
                  fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def pixvec_svg_text(title, layers, palette,
                    duration_s, **kwargs):
    """The clean vector itself: one path per layer
    and colour, scaled x16, plus a summary line."""
    req = pixvec_compile(title, layers, palette,
                         duration_s, **kwargs)
    st = req["stats"]
    cw, ch = req["canvas"]["width"], req["canvas"]["height"]
    scale = 16
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="%d" height="%d">'
             % (cw * scale, ch * scale + 40),
             '<rect width="%d" height="%d" '
             'fill="#181820"/>' % (cw * scale,
                                   ch * scale + 40)]
    for layer in req["layers"]:
        if layer["opacity"] <= 0:
            continue
        parts.append(
            '<g id="%s" transform="scale(%d)" '
            'opacity="%.3g">' % (layer["id"], scale,
                                 layer["opacity"]))
        for path in layer["paths"]:
            parts.append('<path fill="%s" d="%s"/>'
                         % (path["colour"], path["d"]))
        parts.append("</g>")
    parts.append(
        '<text x="8" y="%d" fill="#b4b4c3" '
        'font-size="13">pixvec %s: %d layers, ink %d, '
        'rects %d, merge %.2f, captions %.0f%%</text>'
        % (ch * scale + 28, req["title"], st["layers"],
           st["ink_cells"], st["rects"],
           st["merge_ratio"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "frames": d.get("frames"),
            "min_merge_ratio": d.get(
                "min_merge_ratio", 1.2)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("pixvec-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("pixvec-licence", "error",
            "licence %r is not contract-only "
            "(baipix/baipix MIT per listing "
            "only, unverified; host outside, "
            "no code copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = pixvec_compile(
            d.get("title"), d.get("layers"),
            d.get("palette"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("pixvec-invalid-input", "error", str(exc),
            "declare layers the compiler can hold",
            "layered")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"layers": st["layers"],
                 "frames": st["frames"],
                 "ink_cells": st["ink_cells"],
                 "rects": st["rects"],
                 "merge_ratio": st["merge_ratio"],
                 "sha256": proof["sha256"]}
        if st["no_layers"]:
            add("pixvec-no-layers", "error",
                "no layers declared",
                "declare the pixel layers", "layered")
        if st["duplicate_layers"] \
                or st["duplicate_frames"]:
            add("pixvec-duplicate-id", "error",
                "duplicate id(s) layers %s frames %s"
                % (st["duplicate_layers"],
                   st["duplicate_frames"]),
                "one id per layer/frame", "layered")
        if st["mismatched_dims"]:
            add("pixvec-mismatched-dims", "error",
                "layers disagree on canvas size %s"
                % (st["mismatched_dims"],),
                "one canvas size for every layer",
                "layered")
        if st["unknown_chars"]:
            add("pixvec-unknown-char", "error",
                "char(s) %s not in the locked palette"
                % (st["unknown_chars"],),
                "declare every ink char", "layered")
        if not st["area_exact"]:
            add("pixvec-area-mismatch", "error",
                "merged rectangle areas do not sum "
                "to the ink count",
                "re-merge; no cell lost or doubled",
                "merged")
        if st["unknown_frame_layers"]:
            add("pixvec-unknown-frame-layer", "error",
                "frame offset(s) name unknown layer(s) %s"
                % (st["unknown_frame_layers"],),
                "offset only declared layers", "framed")
        if st["frame_outside"]:
            add("pixvec-frame-outside", "error",
                "frame(s) %s outside the timeline"
                % (st["frame_outside"],),
                "keep frames inside the duration",
                "framed")
        if st["caption_coverage"] < 0.5:
            add("pixvec-caption-coverage", "error",
                "captions cover only %.0f%% of the timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("pixvec-unlabelled", "warning",
                "unlabelled layer(s) %s"
                % (st["unlabelled"],),
                "label every layer", "layered")
        if st["duplicate_z"]:
            add("pixvec-duplicate-z", "warning",
                "duplicate z-order value(s) %s"
                % (st["duplicate_z"],),
                "one z per layer", "layered")
        if st["empty_layers"]:
            add("pixvec-empty-layer", "warning",
                "layer(s) %s draw nothing"
                % (st["empty_layers"],),
                "drop or paint empty layers", "layered")
        if st["hidden_layers"]:
            add("pixvec-hidden-layer", "warning",
                "layer(s) %s at opacity 0"
                % (st["hidden_layers"],),
                "hidden layers do not ship", "layered")
        if st["fully_occluded"]:
            add("pixvec-fully-occluded", "warning",
                "layer(s) %s fully hidden under opaque "
                "ink above" % (st["fully_occluded"],),
                "drop or reveal occluded layers",
                "layered")
        if st["orphan_count"]:
            add("pixvec-orphans", "warning",
                "%d orphan pixel(s) with no same-char "
                "neighbour" % st["orphan_count"],
                "a stray pixel is usually a typo",
                "merged")
        if st["low_merge_layers"]:
            add("pixvec-low-merge", "warning",
                "layer(s) %s merge under %.2f cells "
                "per rectangle"
                % (st["low_merge_layers"],
                   proof["min_merge_ratio"]),
                "noisy layers vectorise poorly",
                "merged")
        if st["unused_palette"]:
            add("pixvec-unused-palette", "warning",
                "palette entries never used: %s"
                % st["unused_palette"],
                "drop dead colours from the palette",
                "vector")
        if st["colours"] > 16:
            add("pixvec-many-colours", "warning",
                "%d colours in use" % st["colours"],
                "pixel art reads better locked down",
                "vector")
        if st["frame_overlaps"]:
            add("pixvec-frame-overlap", "warning",
                "%d overlapping frame span(s)"
                % st["frame_overlaps"],
                "one frame on screen at a time",
                "framed")
        if st["frames"] and st["frame_coverage"] < 0.99:
            add("pixvec-frame-gap", "warning",
                "frames cover only %.0f%% of the timeline"
                % (100 * st["frame_coverage"]),
                "tile the timeline with frames",
                "framed")
        if st["clipped_offsets"]:
            add("pixvec-clipped-offset", "warning",
                "offset(s) push ink off canvas %s"
                % (st["clipped_offsets"],),
                "keep shifted ink on canvas", "framed")
        if st["fast_captions"]:
            add("pixvec-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["frames_out_of_order"]:
            add("pixvec-out-of-order", "warning",
                "%d frame(s) out of time order"
                % st["frames_out_of_order"],
                "sort the frame list", "framed")
        if st["duplicate_frame_times"]:
            add("pixvec-duplicate-frame-time", "warning",
                "%d duplicate frame time(s)"
                % st["duplicate_frame_times"],
                "one frame per time", "framed")
        if complete:
            if rendered != proof:
                add("pixvec-rendered-mismatch", "error",
                    "rendered pixvec compile differs "
                    "from pixvec_compile output",
                    "ship pixvec_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in PIXVEC_STATUSES:
        add("pixvec-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("pixvec-output-failed", "error",
            "pixvec marked failed",
            "recompile the stack; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'pixvec', raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'pixvec',
        ('board', 'licence', 'title', 'layers',
         'palette', 'duration_s'),
        _compile_kwargs)


def pixvec_plan(d):
    """Plan the pixvec gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "layers", "palette", "duration_s", "captions",
    "frames", "min_merge_ratio",
    "rendered": <pixvec_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("pixvec", _normalise,
                      _evaluate, d)


def pixvec_check(plan):
    """Validate a :func:`pixvec_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("pixvec", "a",
                       _evaluate,
                       pixvec_coverage, plan)


def pixvec_report(plan):
    """Gate result + per-code counts for one stack."""
    return _gate_report(pixvec_check, pixvec_text,
                        plan)


def pixvec_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("pixvec", pixvec_check, plan)


def pixvec_coverage():
    """The seven pixvec guarantees, all enforced,
    plus honest pipeline coverage: this module
    compiles the declared pixel layers itself (greedy
    maximal rectangle merge with exact area proof,
    one SVG path per layer and colour, composite
    occlusion, animation frames with offsets); the
    pixel editor host (baipix/baipix MIT per listing
    only, unverified, contract only), brush tools,
    isometric volume shading, GIF/APNG encoding and
    host file write stay outside."""
    return _gate_coverage(
        PIXVEC_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("layered", "covered",
             "layers, z-order, one canvas size"),
            ("merged", "covered",
             "maximal rects, exact area proof"),
            ("vector", "covered",
             "one path per layer/colour, saving"),
            ("framed", "covered",
             "frames, offsets, coverage, gaps"),
            ("captioned", "covered",
             "coverage, reading speed"),
            ("rendered", "covered",
             "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, layers,
    palette, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "pixvec needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("layers") is None \
                or bundle.get("palette") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "pixvec needs rendered, or title+"
                "layers+palette+duration_s")
        bundle["rendered"] = pixvec_compile(
            bundle["title"], bundle["layers"],
            bundle["palette"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = pixvec_report(pixvec_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد البكسل الطبقي إلى متجه نظيف: "
        "طبقات بكسل معلنة تتشارك لوحة واحدة ولوحة "
        "ألوان مقفلة تُدمج خلايا حبرها جشعًا إلى "
        "مستطيلات قصوى لكل طبقة ولون بمساحة دقيقة "
        "تساوي الحبر، ومسار SVG واحد لكل لون مع "
        "قياس التوفير مقابل بكسل-مستطيل، وحجب "
        "مركّب وإطارات حركة بإزاحات لكل طبقة، "
        "والمجهول والمختلف المقاس وخارج الخط "
        "يحظرون، وتغطية التعليقات تُقاس، وورقة "
        "PNG ومتجه SVG وفصول وبيان قبل الشحن "
        "(pixvec layered pixel vector merge "
        "rectangles svg paths occlusion frames)",
        "board{name}, licence, title, layers, "
        "palette, duration_s, captions?, frames?, "
        "min_merge_ratio?, "
        "rendered? | title+layers+palette+duration_s, "
        "accepted?"),
}
