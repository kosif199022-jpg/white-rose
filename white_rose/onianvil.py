"""بوابة استيراد الإطارات وحذف تكرار الأطلس
(film.onianvil).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``onianvil`` في القلم الحي (run 135،
067c199..88f63ec، هبطت كاملة أثناء دفعة
spookygroup فضُمّنت بالترتيب): بيان استيراد معلن
(إطارات بهاش محتوى وأبعاد وقص ووسوم وشرائح ومدة
إمساك) يُجمَّع هنا محليًا إلى حذف تكرار قانوني
بالهاش+الأبعاد وخريطة أسماء بديلة وحزم رفّي
للإطارات الفريدة فقط في أطلس معلن بحشوة، مع
قياس البكسلات/البايتات الموفّرة وحدود القص
ونطاقات الوسوم والشرائح وتغطية التعليقات.
نموذج rbm13s/OniAnvil مدروس منها (رخصة غير
موثقة كما دوّن القلم؛ المضيف نفسه غير مضمّن) —
عقد فقط، لا مضيف ولا كود منسوخ، ولا يُدّعى أن
تحليل .aseprite أو أدوات رسم حقيقية نُفّذت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـonianvil في الوردة):
``film.pincel`` جدول تشغيل وسوم؛
``film.pixvec`` بكسل طبقي لمتجه؛ حزم الأطلس
القديم يعبّئ سبرايتات معطاة في صورة؛ لا شيء
قبلها حذف تكرار بيان استيراد قانونيًا وحزم
الفريد فقط مع خريطة بدائل وبايتات موفّرة.

- :func:`onianvil_compile` تجميع الحذف والحزم.
- :func:`onianvil_at` الإطار النشط عند زمن.
- :func:`onianvil_png_bytes` ورقة الأطلس PNG.
- :func:`onianvil_svg_text` مستطيلات الأطلس SVG.
- :func:`onianvil_chapters_text` فصول الإمساك.
- :func:`onianvil_manifest_text` بيان التجميع.
- البوابة ``onianvil_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, frames, duration_s, captions, atlas,
  tags, rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف rbm13s/OniAnvil (رخصة غير
موثقة، عقد فقط) وتحليل .aseprite وأدوات الرسم
وكتابة ملفات المضيف يبقون خارجًا؛ البوابة
تجمّع وتقيس وتحكم هنا محليًا.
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

CAPABILITY = "film.onianvil"

ONIANVIL_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(rbm13s/OniAnvil licence unverified; host stays "
     "outside, no code copied)"),
    ("frames", "every imported frame has one id, a "
     "label, a hex content hash, dimensions, an "
     "in-bounds trim, known tags and in-bounds slices"),
    ("dedup", "frames dedup canonically by content "
     "hash plus dimensions; every frame maps to its "
     "canonical frame and saved pixels/bytes measured"),
    ("atlas", "unique frames shelf-pack into the "
     "declared atlas with padding; overflow, shelves "
     "and occupancy measured"),
    ("timed", "frame holds tile the timeline inside "
     "the duration and tag ranges stay in bounds"),
    ("captioned", "caption coverage and reading "
     "speed are measured; captions under half block"),
    ("rendered", "atlas sheet, SVG rects, chapters "
     "and manifest compiled deterministically and "
     "hashed; tampered blocks"),
)
ONIANVIL_STATUSES = ("completed", "failed")
ONIANVIL_MAX_ITEMS = 65536
ONIANVIL_BYTES_PER_PIXEL = 4
ONIANVIL_HIGH_DUPLICATE = 0.5

_PALETTE_RGB = [(176, 48, 64), (62, 155, 79),
                (242, 194, 48), (150, 110, 200),
                (135, 206, 235), (244, 234, 216),
                (240, 140, 60), (120, 220, 180)]
_PALETTE_HEX = ["#b03040", "#3e9b4f", "#f2c230",
                "#966ec8", "#87ceeb", "#f4ead8",
                "#f08c3c", "#78dcb4"]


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


def _check_list(name, value):
    if value is not None and (
            not isinstance(value, (list, tuple))
            or len(value) > ONIANVIL_MAX_ITEMS):
        raise ValueError("%s must be a list" % name)


def _duplicates(rows):
    counts = {}
    for row in rows:
        counts[row["id"]] = counts.get(row["id"], 0) + 1
    return sorted(k for k, v in counts.items() if v > 1)


def _rect(value, width, height, what):
    if value is None:
        return {"x": 0, "y": 0, "width": width,
                "height": height}
    if isinstance(value, dict):
        raw = (value.get("x", 0), value.get("y", 0),
               value.get("width"), value.get("height"))
    elif isinstance(value, (list, tuple)) \
            and len(value) == 4:
        raw = tuple(value)
    else:
        raise ValueError("%s must be a rect" % what)
    return {"x": int(_num(raw[0], what + " x")),
            "y": int(_num(raw[1], what + " y")),
            "width": int(_num(raw[2], what + " width")),
            "height": int(_num(raw[3],
                               what + " height"))}


def _in_bounds(rect, width, height):
    return (rect["x"] >= 0 and rect["y"] >= 0
            and rect["width"] > 0 and rect["height"] > 0
            and rect["x"] + rect["width"] <= width
            and rect["y"] + rect["height"] <= height)


def _frame_rows(frames, duration):
    rows = []
    for index, item in enumerate(frames or []):
        if not isinstance(item, dict):
            raise ValueError("frame must be a dict")
        fid = str(item.get("id") or "").strip()
        if not fid:
            raise ValueError("frame needs id")
        width = int(_num(item.get("width"),
                         "frame width"))
        height = int(_num(item.get("height"),
                          "frame height"))
        if width <= 0 or height <= 0:
            raise ValueError(
                "frame dims must be positive")
        content_hash = str(
            item.get("hash")
            or item.get("content_hash")
            or "").strip().lower()
        trim = _rect(item.get("trim"), width, height,
                     "trim")
        frame_tags = item.get("tags") or []
        if not isinstance(frame_tags, (list, tuple)):
            raise ValueError("frame tags must be a list")
        frame_tags = [str(t or "").strip()
                      for t in frame_tags]
        slices = []
        for entry in item.get("slices") or []:
            if isinstance(entry, dict):
                sid = str(entry.get("id")
                          or entry.get("name")
                          or "").strip()
                label = str(entry.get("label")
                            or "").strip()
                rect = _rect(entry, width, height,
                             "slice")
            else:
                sid = str(entry or "").strip()
                label = sid
                rect = _rect(None, width, height,
                             "slice")
            slices.append({
                "id": sid, "label": label, "rect": rect,
                "in_bounds": _in_bounds(rect, width,
                                        height)})
        hold = item.get("hold_s",
                        item.get("duration_s"))
        if hold is None:
            hold = duration / max(len(frames or []), 1)
        hold = _num(hold, "frame hold_s")
        rows.append({
            "index": index, "id": fid,
            "label": str(item.get("label")
                         or "").strip(),
            "hash": content_hash,
            "width": width, "height": height,
            "trim": trim,
            "trim_in_bounds": _in_bounds(
                trim, width, height),
            "tags": frame_tags, "slices": slices,
            "hold_s": round(hold, 6)})
    return rows


def _dedup(frame_rows):
    canonical_of, alias_map, unique_rows = {}, {}, []
    for row in frame_rows:
        key = (row["hash"], row["width"], row["height"])
        if key in canonical_of:
            row["canonical"] = canonical_of[key]
            row["is_alias"] = True
        else:
            canonical_of[key] = row["id"]
            row["canonical"] = row["id"]
            row["is_alias"] = False
            unique_rows.append(row)
        alias_map[row["id"]] = row["canonical"]
    return unique_rows, alias_map


def _pack(unique_rows, frame_rows, atlas_w, atlas_h,
          padding):
    placements, overflow = {}, []
    cursor_x, cursor_y, shelf_h, shelves = 0, 0, 0, 1
    for row in unique_rows:
        w, h = row["width"], row["height"]
        if w > atlas_w or h > atlas_h:
            overflow.append(row["id"])
            placements[row["id"]] = None
            continue
        if cursor_x + w > atlas_w:
            cursor_x = 0
            cursor_y += shelf_h + padding
            shelf_h = 0
            shelves += 1
        if cursor_y + h > atlas_h:
            overflow.append(row["id"])
            placements[row["id"]] = None
            continue
        placements[row["id"]] = {"x": cursor_x,
                                 "y": cursor_y,
                                 "width": w,
                                 "height": h}
        cursor_x += w + padding
        shelf_h = max(shelf_h, h)
    if not unique_rows:
        shelves = 0
    for row in frame_rows:
        row["atlas_rect"] = placements.get(
            row["canonical"])
    return placements, overflow, shelves


def _tag_rows(tags, frame_rows):
    rows = []
    for item in tags or []:
        if not isinstance(item, dict):
            raise ValueError("tag must be a dict")
        tid = str(item.get("id") or item.get("name")
                  or "").strip()
        if not tid:
            raise ValueError("tag needs id")
        first = int(_num(
            item.get("from", item.get("start", 0)),
            "tag from"))
        last = int(_num(
            item.get("to", item.get("end", first)),
            "tag to"))
        rows.append({
            "id": tid,
            "label": str(item.get("label")
                         or "").strip(),
            "from": first, "to": last,
            "frames": [frame_rows[i]["id"]
                       for i in range(
                           max(first, 0),
                           min(last,
                               len(frame_rows) - 1) + 1)]
            if frame_rows else []})
    return rows


def _caption_rows(captions, duration):
    rows, spans, fast = [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                     "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start or start < 0:
            raise ValueError(
                "caption needs 0 <= start < end")
        text = str(item.get("text") or "").strip()
        wps = len(text.split()) / (end - start)
        rows.append({"start_s": round(start, 6),
                     "end_s": round(end, 6),
                     "text": text,
                     "words_per_s": round(wps, 6)})
        spans.append((max(0.0, start),
                      min(duration, end)))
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


def onianvil_compile(title, frames, duration_s,
                     captions=None, atlas=None,
                     tags=None):
    """Compile an aseprite-import/atlas-dedup contract:
    an import manifest — frames with id/label/content-
    hash/width/height/trim/tags/slices plus a hold per
    frame — becomes canonical dedup by hash+dimensions,
    an alias map for every frame, shelf-packing of the
    unique frames only into a declared atlas with
    padding, saved pixels/bytes and dedup ratio, trim
    bounds, tag/slice range checks and caption
    coverage/speed. Structural problems raise; contract
    violations are measured in stats for the gate."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("onianvil title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s out of range")
    for name, value in (("frames", frames),
                        ("captions", captions),
                        ("tags", tags)):
        _check_list(name, value)
    atlas = atlas or {}
    if not isinstance(atlas, dict):
        raise ValueError("atlas must be a dict")
    atlas_w = _num(atlas.get("width", 256),
                   "atlas width")
    atlas_h = _num(atlas.get("height", 256),
                   "atlas height")
    padding = _num(atlas.get("padding", 2),
                   "atlas padding")
    if atlas_w <= 0 or atlas_h <= 0 or padding < 0:
        raise ValueError("atlas dims/padding out of range")
    atlas_w, atlas_h = int(atlas_w), int(atlas_h)
    padding = int(padding)

    frame_rows = _frame_rows(frames, duration)
    hexdigits = set("0123456789abcdef")
    bad_hashes = [
        row["id"] for row in frame_rows
        if not 8 <= len(row["hash"]) <= 64
        or any(c not in hexdigits for c in row["hash"])]
    bad_trims = [row["id"] for row in frame_rows
                 if not row["trim_in_bounds"]]
    bad_slices = [
        "%s:%s" % (row["id"], entry["id"] or "?")
        for row in frame_rows for entry in row["slices"]
        if not entry["id"] or not entry["in_bounds"]]
    empty_frames = [
        row["id"] for row in frame_rows
        if row["hash"] and set(row["hash"]) == {"0"}]

    unique_rows, alias_map = _dedup(frame_rows)
    aliases = [row for row in frame_rows
               if row["is_alias"]]
    total_pixels = sum(row["width"] * row["height"]
                       for row in frame_rows)
    unique_pixels = sum(row["width"] * row["height"]
                        for row in unique_rows)
    saved_pixels = total_pixels - unique_pixels
    placements, overflow, shelves = _pack(
        unique_rows, frame_rows, atlas_w, atlas_h,
        padding)

    tag_rows = _tag_rows(tags, frame_rows)
    declared_tags = {row["id"] for row in tag_rows}
    unknown_tag_ranges = [
        row["id"] for row in tag_rows
        if row["from"] < 0 or row["to"] < row["from"]
        or row["to"] >= len(frame_rows)]
    unknown_tag_ranges += [
        "%s:%s" % (row["id"], tag)
        for row in frame_rows for tag in row["tags"]
        if tag not in declared_tags]
    referenced = {tag for row in frame_rows
                  for tag in row["tags"]}
    unused_tags = [row["id"] for row in tag_rows
                   if row["id"] not in referenced]
    tagged = {fid for row in tag_rows
              for fid in row["frames"]}

    timeline, cursor, invalid_holds = [], 0.0, []
    for row in frame_rows:
        if row["hold_s"] <= 0:
            invalid_holds.append(row["id"])
        timeline.append({
            "index": row["index"], "frame": row["id"],
            "canonical": row["canonical"],
            "is_alias": row["is_alias"],
            "start_s": round(cursor, 6),
            "end_s": round(cursor + row["hold_s"], 6),
            "hold_s": row["hold_s"],
            "atlas_rect": row["atlas_rect"],
            "tags": list(row["tags"])})
        cursor += row["hold_s"]

    caption_rows, covered, fast = _caption_rows(
        captions, duration)
    labels = {}
    for row in frame_rows + tag_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(
                    row["id"])
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "atlas": {"width": atlas_w, "height": atlas_h,
                  "padding": padding},
        "frames": frame_rows, "tags": tag_rows,
        "timeline": timeline, "captions": caption_rows,
        "alias_map": alias_map,
        "placements": placements,
        "stats": {
            "frames": len(frame_rows),
            "unique_frames": len(unique_rows),
            "aliases": len(aliases),
            "alias_ids": [row["id"] for row in aliases],
            "dedup_ratio": round(
                len(aliases) / len(frame_rows), 6)
            if frame_rows else 0.0,
            "total_pixels": total_pixels,
            "unique_pixels": unique_pixels,
            "saved_pixels": saved_pixels,
            "saved_bytes": saved_pixels
            * ONIANVIL_BYTES_PER_PIXEL,
            "savings_ratio": round(
                saved_pixels / total_pixels, 6)
            if total_pixels else 0.0,
            "atlas_occupancy": round(
                unique_pixels / (atlas_w * atlas_h), 6),
            "shelves": shelves,
            "overflow": overflow,
            "tags": len(tag_rows),
            "tagged_frames": len(tagged),
            "tag_coverage": round(
                len(tagged) / len(frame_rows), 6)
            if frame_rows else 0.0,
            "slices": sum(len(row["slices"])
                          for row in frame_rows),
            "timeline_s": round(cursor, 6),
            "timeline_coverage": round(
                min(cursor, duration) / duration, 6),
            "timeline_outside": cursor > duration + 1e-9,
            "invalid_holds": invalid_holds,
            "duplicate_frames": _duplicates(frame_rows),
            "duplicate_tags": _duplicates(tag_rows),
            "bad_hashes": bad_hashes,
            "bad_trims": bad_trims,
            "bad_slices": bad_slices,
            "unknown_tag_ranges": sorted(
                set(unknown_tag_ranges)),
            "unused_tags": unused_tags,
            "empty_frames": empty_frames,
            "unlabelled": [
                row["id"] for row in
                frame_rows + tag_rows if not row["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast,
            "no_frames": not frame_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def onianvil_at(title, frames, duration_s, time_s,
                **kwargs):
    """Frame/alias/canonical/atlas rect at one time;
    out-of-range refused."""
    req = onianvil_compile(title, frames, duration_s,
                           **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    active = None
    for entry in req["timeline"]:
        if entry["start_s"] <= t < entry["end_s"] or (
                t == req["duration_s"]
                and entry["end_s"] == req["duration_s"]
                and entry["start_s"] <= t):
            active = entry
    if active is None:
        return {"t": round(t, 6), "frame": None,
                "canonical": None, "is_alias": False,
                "atlas_rect": None, "tags": [],
                "progress": 0.0}
    span = active["end_s"] - active["start_s"]
    return {"t": round(t, 6), "frame": active["frame"],
            "index": active["index"],
            "canonical": active["canonical"],
            "is_alias": active["is_alias"],
            "atlas_rect": active["atlas_rect"],
            "tags": list(active["tags"]),
            "progress": round(
                (t - active["start_s"]) / span, 6)
            if span else 0.0}


def onianvil_chapters_text(title, frames, duration_s,
                           **kwargs):
    """One chapter line per timeline hold + tag ranges."""
    req = onianvil_compile(title, frames, duration_s,
                           **kwargs)
    rows = []
    for entry in req["timeline"]:
        rect = entry["atlas_rect"] or {}
        rows.append(
            "frame %s %.3f..%.3fs canonical %s alias %s "
            "atlas %s,%s %sx%s tags %s"
            % (entry["frame"], entry["start_s"],
               entry["end_s"], entry["canonical"],
               entry["is_alias"], rect.get("x", "-"),
               rect.get("y", "-"),
               rect.get("width", "-"),
               rect.get("height", "-"),
               ",".join(entry["tags"]) or "none"))
    for tag in req["tags"]:
        rows.append("  tag %s %d..%d %s frames %s"
                    % (tag["id"], tag["from"], tag["to"],
                       tag["label"],
                       ",".join(tag["frames"])))
    return "\n".join(rows) + ("\n" if rows else "")


def onianvil_manifest_text(title, frames, duration_s,
                           **kwargs):
    """Import manifest with dedup/atlas accounting."""
    req = onianvil_compile(title, frames, duration_s,
                           **kwargs)
    st = req["stats"]
    rows = ["# onianvil %s %.3fs %d frames %d unique "
            "%d aliases dedup %.0f%% saved %dpx %dB "
            "atlas %dx%d pad %d shelves %d captions "
            "%.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["frames"], st["unique_frames"],
               st["aliases"], 100 * st["dedup_ratio"],
               st["saved_pixels"], st["saved_bytes"],
               req["atlas"]["width"],
               req["atlas"]["height"],
               req["atlas"]["padding"], st["shelves"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["frames"]:
        rect = row["atlas_rect"] or {}
        rows.append(
            "frame %s hash %s %dx%d trim %d,%d %dx%d "
            "canonical %s alias %s atlas %s,%s hold "
            "%.3fs tags %s %s"
            % (row["id"], row["hash"][:12], row["width"],
               row["height"], row["trim"]["x"],
               row["trim"]["y"], row["trim"]["width"],
               row["trim"]["height"], row["canonical"],
               row["is_alias"], rect.get("x", "-"),
               rect.get("y", "-"), row["hold_s"],
               ",".join(row["tags"]) or "none",
               row["label"]))
    rows.append(
        "overflow %s unused-tags %s occupancy %.0f%% "
        "timeline %.3fs"
        % (st["overflow"] or "none",
           st["unused_tags"] or "none",
           100 * st["atlas_occupancy"],
           st["timeline_s"]))
    return "\n".join(rows) + "\n"


def onianvil_png_bytes(title, frames, duration_s,
                       **kwargs):
    """Atlas sheet: unique rects, aliases, timeline."""
    from PIL import Image, ImageDraw
    req = onianvil_compile(title, frames, duration_s,
                           **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "onianvil %s: %d frames %d unique %d "
              "aliases saved %dpx atlas %dx%d"
              % (req["title"], st["frames"],
                 st["unique_frames"], st["aliases"],
                 st["saved_pixels"],
                 req["atlas"]["width"],
                 req["atlas"]["height"]),
              fill=(240, 240, 245))
    scale = min(640.0 / max(req["atlas"]["width"], 1),
                380.0 / max(req["atlas"]["height"], 1))
    draw.rectangle(
        [30, 56, 30 + req["atlas"]["width"] * scale,
         56 + req["atlas"]["height"] * scale],
        outline=(200, 200, 215), width=2)
    unique = [row for row in req["frames"]
              if not row["is_alias"]]
    for i, row in enumerate(unique[:24]):
        rect = row["atlas_rect"]
        if not rect:
            continue
        x0 = 30 + rect["x"] * scale
        y0 = 56 + rect["y"] * scale
        x1 = x0 + max(rect["width"] * scale, 6)
        y1 = y0 + max(rect["height"] * scale, 6)
        draw.rectangle(
            [x0, y0, x1, y1],
            fill=_PALETTE_RGB[i % len(_PALETTE_RGB)])
        draw.text((x0 + 3, y0 + 3), row["id"][:12],
                  fill=(20, 20, 28))
    y = 64
    for row in req["frames"][:14]:
        draw.text((720, y),
                  "%s -> %s%s" % (
                      row["id"], row["canonical"],
                      " (alias)" if row["is_alias"]
                      else ""),
                  fill=(230, 230, 238))
        y += 22
    total = max(req["duration_s"], st["timeline_s"],
                0.001)
    draw.rectangle([30, 470, 1070, 520],
                   fill=(40, 40, 52))
    for i, entry in enumerate(req["timeline"]):
        tx0 = 30 + 1040 * entry["start_s"] / total
        tx1 = 30 + 1040 * entry["end_s"] / total
        draw.rectangle(
            [tx0, 474, max(tx1 - 2, tx0 + 2), 516],
            fill=_PALETTE_RGB[i % len(_PALETTE_RGB)])
        if tx1 - tx0 > 36:
            draw.text((tx0 + 4, 488),
                      entry["frame"][:12],
                      fill=(20, 20, 28))
    notes = [
        "dedup %.0f%% saved %dpx %dB occupancy %.0f%% "
        "shelves %d"
        % (100 * st["dedup_ratio"], st["saved_pixels"],
           st["saved_bytes"],
           100 * st["atlas_occupancy"], st["shelves"]),
        "overflow %s tags %d coverage %.0f%% captions "
        "%.0f%%"
        % (st["overflow"] or "none", st["tags"],
           100 * st["tag_coverage"],
           100 * st["caption_coverage"]),
        "onianvil sha %s" % req["sha256"][:16]]
    y = 540
    for note in notes:
        draw.text((30, y), note[:78],
                  fill=(180, 240, 200))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def onianvil_svg_text(title, frames, duration_s,
                      **kwargs):
    """Atlas rects + alias map as SVG."""
    req = onianvil_compile(title, frames, duration_s,
                           **kwargs)
    st = req["stats"]
    scale = min(640.0 / max(req["atlas"]["width"], 1),
                380.0 / max(req["atlas"]["height"], 1))
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="520">',
           '<rect width="1100" height="520" '
           'fill="#181820"/>',
           '<rect id="atlas" x="30" y="16" '
           'width="%.1f" height="%.1f" fill="none" '
           'stroke="#c8c8d7"/>'
           % (req["atlas"]["width"] * scale,
              req["atlas"]["height"] * scale)]
    unique = [row for row in req["frames"]
              if not row["is_alias"]]
    for i, row in enumerate(unique[:24]):
        rect = row["atlas_rect"]
        if not rect:
            continue
        x = 30 + rect["x"] * scale
        y = 16 + rect["y"] * scale
        out.append(
            '<rect id="frame-%s" x="%.1f" y="%.1f" '
            'width="%.1f" height="%.1f" fill="%s"/>'
            % (row["id"], x, y,
               max(rect["width"] * scale, 6),
               max(rect["height"] * scale, 6),
               _PALETTE_HEX[i % len(_PALETTE_HEX)]))
        out.append(
            '<text x="%.1f" y="%.1f" fill="#14141c" '
            'font-size="11">%s</text>'
            % (x + 3, y + 14, row["id"]))
    y = 40
    for row in req["frames"][:14]:
        out.append(
            '<text x="720" y="%d" fill="#e6e6ee" '
            'font-size="11">%s -&gt; %s%s</text>'
            % (y, row["id"], row["canonical"],
               " (alias)" if row["is_alias"] else ""))
        y += 20
    out.append(
        '<text x="30" y="490" fill="#b4f0c8" '
        'font-size="13">onianvil %s: %d frames, %d '
        'unique, %d aliases, saved %dpx</text>'
        % (req["title"], st["frames"],
           st["unique_frames"], st["aliases"],
           st["saved_pixels"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "atlas": d.get("atlas"),
            "tags": d.get("tags")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("onianvil-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence")
                  or "").strip().lower()
    if licence != "contract-only":
        add("onianvil-licence", "error",
            "licence %r is not contract-only "
            "(rbm13s/OniAnvil licence unverified; host "
            "outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = onianvil_compile(
            d.get("title"), d.get("frames"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("onianvil-invalid-input", "error", str(exc),
            "declare frames the compiler can hold",
            "frames")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"frames": st["frames"],
                 "unique_frames": st["unique_frames"],
                 "aliases": st["aliases"],
                 "saved_pixels": st["saved_pixels"],
                 "saved_bytes": st["saved_bytes"],
                 "sha256": proof["sha256"]}
        if st["no_frames"]:
            add("onianvil-no-frames", "error",
                "no frames declared",
                "declare the imported frames", "frames")
        if st["duplicate_frames"] \
                or st["duplicate_tags"]:
            add("onianvil-duplicate-id", "error",
                "duplicate frame(s) %s tag(s) %s"
                % (st["duplicate_frames"],
                   st["duplicate_tags"]),
                "one id per frame and tag", "frames")
        if st["bad_hashes"]:
            add("onianvil-bad-hash", "error",
                "frame(s) without a hex content hash: %s"
                % (st["bad_hashes"],),
                "hash every frame's pixels", "frames")
        if st["bad_trims"]:
            add("onianvil-bad-trim", "error",
                "trim outside frame bounds: %s"
                % (st["bad_trims"],),
                "keep trims inside the frame", "frames")
        if st["bad_slices"]:
            add("onianvil-bad-slice", "error",
                "slice(s) unnamed or out of bounds: %s"
                % (st["bad_slices"],),
                "name slices and keep them in bounds",
                "frames")
        if st["overflow"]:
            add("onianvil-atlas-overflow", "error",
                "unique frame(s) do not fit the atlas: %s"
                % (st["overflow"],),
                "grow the atlas or shrink frames",
                "atlas")
        if st["unknown_tag_ranges"]:
            add("onianvil-unknown-tag-range", "error",
                "tag range/reference outside the "
                "frames: %s"
                % (st["unknown_tag_ranges"],),
                "keep tag ranges inside the frame list",
                "timed")
        if st["invalid_holds"]:
            add("onianvil-invalid-hold", "error",
                "frame(s) with non-positive hold: %s"
                % (st["invalid_holds"],),
                "give every frame a positive hold",
                "timed")
        if st["timeline_outside"]:
            add("onianvil-timeline-outside", "error",
                "holds run to %.3fs, outside the %.3fs "
                "piece" % (st["timeline_s"],
                           proof["duration_s"]),
                "keep holds inside the duration",
                "timed")
        if st["caption_coverage"] < 0.5:
            add("onianvil-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("onianvil-unlabelled", "warning",
                "unlabelled frame/tag id(s) %s"
                % (st["unlabelled"],),
                "label every frame and tag", "frames")
        if st["frames"] > 1 and not st["aliases"]:
            add("onianvil-no-dedup", "warning",
                "no duplicate frames deduped",
                "check hashes if duplicates were "
                "expected", "dedup")
        if st["dedup_ratio"] > ONIANVIL_HIGH_DUPLICATE:
            add("onianvil-high-duplicate", "warning",
                "%.0f%% of frames are aliases"
                % (100 * st["dedup_ratio"]),
                "most holds repeat one image; confirm "
                "the import", "dedup")
        if st["empty_frames"]:
            add("onianvil-empty-frame", "warning",
                "frame(s) with an all-zero hash: %s"
                % (st["empty_frames"],),
                "drop or fill empty frames", "frames")
        if st["unused_tags"]:
            add("onianvil-unused-tag", "warning",
                "tag(s) no frame references: %s"
                % (st["unused_tags"],),
                "reference or drop unused tags", "timed")
        if st["duplicate_labels"]:
            add("onianvil-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_labels"],),
                "one label per frame and tag", "frames")
        if st["frames"] \
                and not st["timeline_outside"] \
                and st["timeline_coverage"] < 0.99:
            add("onianvil-timeline-gap", "warning",
                "holds cover only %.0f%% of the piece"
                % (100 * st["timeline_coverage"]),
                "fill the duration or accept stillness",
                "timed")
        if st["fast_captions"]:
            add("onianvil-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("onianvil-rendered-mismatch",
                    "error",
                    "rendered onianvil compile "
                    "differs from onianvil_compile "
                    "output",
                    "ship onianvil_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in ONIANVIL_STATUSES:
        add("onianvil-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("onianvil-output-failed", "error",
            "onianvil marked failed",
            "recompile the import; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "onianvil", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "onianvil",
        ("board", "licence", "title", "frames",
         "duration_s"),
        _compile_kwargs)


def onianvil_plan(d):
    """Plan the onianvil gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "frames", "duration_s", "captions", "atlas",
    "tags", "rendered": <onianvil_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("onianvil", _normalise,
                      _evaluate, d)


def onianvil_check(plan):
    """Validate a :func:`onianvil_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("onianvil", "a",
                       _evaluate,
                       onianvil_coverage, plan)


def onianvil_report(plan):
    """Gate result + per-code counts for one import."""
    return _gate_report(onianvil_check,
                        onianvil_text, plan)


def onianvil_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("onianvil",
                      onianvil_check, plan)


def onianvil_coverage():
    """The seven onianvil guarantees, all enforced,
    plus honest pipeline coverage: this module compiles
    the declared import manifest itself (canonical
    dedup, alias map, shelf-packing, saved bytes,
    trim/tag/slice checks, caption coverage); the
    sprite-editor host (rbm13s/OniAnvil licence
    unverified, contract only), .aseprite parsing,
    drawing tools and host file write stay outside."""
    return _gate_coverage(
        ONIANVIL_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("frames", "covered",
             "hashes, trims, tags, slices"),
            ("dedup", "covered",
             "canonical map, saved pixels/bytes"),
            ("atlas", "covered",
             "shelf-packing, overflow, occupancy"),
            ("timed", "covered",
             "holds inside, tag ranges"),
            ("captioned", "covered",
             "coverage, reading speed"),
            ("rendered", "covered",
             "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    frames, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "onianvil needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("frames") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "onianvil needs rendered, or "
                "title+frames+duration_s")
        bundle["rendered"] = onianvil_compile(
            bundle["title"], bundle["frames"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = onianvil_report(onianvil_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة استيراد الإطارات وحذف تكرار الأطلس: "
        "بيان استيراد معلن بإطارات بهاش محتوى "
        "وأبعاد وقص ووسوم وشرائح ومدة إمساك يُجمَّع "
        "إلى حذف تكرار قانوني بالهاش+الأبعاد "
        "وخريطة أسماء بديلة وحزم رفّي للفريد فقط "
        "في أطلس معلن بحشوة، والفيض والنطاق "
        "المجهول وخارج الخط يحظرون، والبكسلات/"
        "البايتات الموفّرة والإشغال تُقاس، وورقة "
        "PNG ومستطيلات SVG وفصول وبيان قبل الشحن "
        "(onianvil aseprite import atlas dedup "
        "canonical alias shelf pack hash trim slice)",
        "board{name}, licence, title, frames, "
        "duration_s, captions?, atlas?, tags?, "
        "rendered? | title+frames+duration_s, "
        "accepted?"),
}
