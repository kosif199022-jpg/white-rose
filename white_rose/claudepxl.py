"""بوابة بكسل-كود معلن (film.claudepxl).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``claudepxl`` في القلم الحي (run139): برنامج
رسم بكسل معلن (كانفس محدود بخلفية معلنة، لوحة
ألوان مقفلة بمفتاح وعنوان وحرف شبكة وhex، وإطارات
على خط زمني كل منها عمليات DSL مرتبة
fill/clear/rect/circle/line/point) يُجمَّع هنا
محليًا إطارًا إطارًا إلى شبكات بكسل دقيقة بحروف
اللوحة، مع حساب الحبر والمقصوص وإعادة الرسم
(overdraw) والبكسلات المتغيرة بين الإطارات وإثبات
إعادة تشغيل (replay) يطابق الشبكات بايتًا ببايت
وتغطية تعليقات وسرعة قراءتها. نموذج
augusto-scarvalho/claude-pxl مدروس منها (رخصة غير
موثقة كما دوّن القلم؛ المضيف نفسه غير مضمّن) —
عقد فقط (contract-only)، لا مضيف ولا كود منسوخ،
ولا يُدّعى أن محرر/مشغّل بكسل حقيقي نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـclaudepxl في الوردة):
``film.pixvec`` يدمج طبقات بكسل معلنة إلى مسارات
متجهة؛ ``film.pgrid`` يقيس سبرايت شبكة نصية
واحدًا؛ ``film.gridforge`` ينزّل مصدرًا مفرط
العينات إلى شبكته الأصلية؛ ``film.cosprite``
يطبّق عمليات تحرير وكيل على سبرايت واحد؛
``film.pixelfx`` يولّد تأثيرات بكسل ببذرة. لا شيء
قبلها جمّع DSL رسم معلنًا (عمليات فوق لوحة
مقفلة) إطارًا إطارًا إلى شبكات دقيقة بمحاسبة
مقصوص/إعادة-رسم/حبر/متغير وإثبات إعادة تشغيل.

- :func:`claudepxl_compile` تجميع البرنامج والشبكات.
- :func:`claudepxl_at` الإطار وشبكته عند زمن.
- :func:`claudepxl_png_bytes` ورقة شريط إطارات PNG.
- :func:`claudepxl_svg_text` إطارات SVG بمستطيلات.
- :func:`claudepxl_chapters_text` فصول الإطارات.
- :func:`claudepxl_manifest_text` بيان التجميع.
- البوابة ``claudepxl_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, canvas, palette, frames, duration_s,
  captions, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف claude-pxl (رخصة غير موثقة، عقد
فقط) وواجهة إعادة التشغيل الحية وترميز GIF
وكتابة ملفات المضيف يبقون خارجًا؛ البوابة تجمّع
وتقيس وتحكم هنا محليًا.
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

CAPABILITY = "film.claudepxl"

CLAUDEPXL_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(augusto-scarvalho/claude-pxl licence unverified; "
     "host stays outside, no code copied)"),
    ("canvas", "canvas width/height are positive and "
     "bounded and the background is a declared palette "
     "colour"),
    ("palette", "every palette colour has one key, a "
     "label, one grid character and a #rrggbb hex; "
     "duplicate keys/chars block"),
    ("ops", "every DSL op is a known kind (fill, clear, "
     "rect, circle, line, point) naming a declared "
     "colour with sane geometry; unknown ops/colours "
     "and invalid geometry block"),
    ("frames", "frames tile the timeline without "
     "overlap; each frame compiles its ops in order "
     "into an exact pixel grid"),
    ("replay", "replaying the same ops reproduces the "
     "same grids byte for byte; clipped pixels, "
     "overdraw, ink coverage and frame-to-frame "
     "changed pixels are measured"),
    ("captioned", "caption coverage and reading speed "
     "are measured; captions under half block; sheet, "
     "SVG, chapters and manifest are compiled "
     "deterministically and hashed"),
)
CLAUDEPXL_STATUSES = ("completed", "failed")
CLAUDEPXL_MAX_ITEMS = 65536
CLAUDEPXL_OPS = ("fill", "clear", "rect", "circle",
                 "line", "point")
CLAUDEPXL_OVERDRAW_WARN = 0.35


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


def _int(value, what):
    number = _num(value, what)
    if number != int(number):
        raise ValueError("%s must be an integer" % what)
    return int(number)


def _duplicates(rows, key="id"):
    counts = {}
    for row in rows:
        counts[row[key]] = counts.get(row[key], 0) + 1
    return sorted(k for k, v in counts.items() if v > 1)


def _palette_rows(palette):
    rows, bad = [], []
    for item in palette or []:
        if not isinstance(item, dict):
            raise ValueError("palette entry must be a dict")
        key = str(item.get("key") or "").strip()
        char = str(item.get("char") or "")
        hexv = str(item.get("hex") or "").strip().lower()
        label = str(item.get("label") or "").strip()
        ok_hex = (len(hexv) == 7 and hexv[0] == "#"
                  and all(c in "0123456789abcdef"
                          for c in hexv[1:]))
        if not key or len(char) != 1 or not ok_hex:
            bad.append(key or "?")
        rows.append({"key": key, "label": label,
                     "char": char, "hex": hexv})
    if len(rows) > CLAUDEPXL_MAX_ITEMS:
        raise ValueError("too many palette colours")
    return rows, bad


def _op_pixels(op, width, height):
    """(pixels, invalid_reason) for one op dict."""
    kind = str(op.get("op") or "").strip().lower()
    if kind in ("fill", "clear"):
        return ([(x, y) for y in range(height)
                 for x in range(width)], None)
    if kind == "point":
        return ([(_int(op.get("x"), "x"),
                  _int(op.get("y"), "y"))], None)
    if kind == "rect":
        x = _int(op.get("x"), "x")
        y = _int(op.get("y"), "y")
        w = _int(op.get("w"), "w")
        h = _int(op.get("h"), "h")
        if w <= 0 or h <= 0:
            return ([], "rect needs positive w/h")
        return ([(x + dx, y + dy)
                 for dy in range(h)
                 for dx in range(w)], None)
    if kind == "circle":
        cx = _int(op.get("cx"), "cx")
        cy = _int(op.get("cy"), "cy")
        r = _int(op.get("r"), "r")
        if r < 0:
            return ([], "circle needs r >= 0")
        return ([(cx + dx, cy + dy)
                 for dy in range(-r, r + 1)
                 for dx in range(-r, r + 1)
                 if dx * dx + dy * dy <= r * r], None)
    if kind == "line":
        x1 = _int(op.get("x1"), "x1")
        y1 = _int(op.get("y1"), "y1")
        x2 = _int(op.get("x2"), "x2")
        y2 = _int(op.get("y2"), "y2")
        steps = max(abs(x2 - x1), abs(y2 - y1), 1)
        pts = []
        for i in range(steps + 1):
            px = round(x1 + (x2 - x1) * i / steps)
            py = round(y1 + (y2 - y1) * i / steps)
            if not pts or pts[-1] != (px, py):
                pts.append((px, py))
        return (pts, None)
    return ([], "unknown op")


def _union_seconds(spans):
    covered, current = 0.0, None
    for start, end in spans:
        if end <= start:
            continue
        if current is None or start > current[1]:
            if current is not None:
                covered += current[1] - current[0]
            current = [start, end]
        else:
            current[1] = max(current[1], end)
    if current is not None:
        covered += current[1] - current[0]
    return covered


def claudepxl_compile(title, canvas, palette, frames,
                      duration_s, captions=None):
    """Compile a declared pixel-as-code DSL contract:
    a bounded canvas with a declared background, a
    locked palette (key/label/char/#rrggbb per colour)
    and timed frames of ordered fill/clear/rect/
    circle/line/point ops become exact per-frame pixel
    grids with ink, clipped, painted, overdrawn and
    changed-pixel accounting, a replay proof (same ops
    re-rendered byte for byte) and caption coverage/
    speed. Structural problems raise; contract
    violations are measured in stats for the gate."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("claudepxl title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    if not isinstance(canvas, dict):
        raise ValueError("canvas must be a dict")
    width = _int(canvas.get("width"), "width")
    height = _int(canvas.get("height"), "height")
    if not (1 <= width <= 512 and 1 <= height <= 512):
        raise ValueError("canvas must be 1..512 per side")
    background = str(canvas.get("background") or "").strip()

    palette_rows, bad_palette = _palette_rows(palette)
    by_key = {}
    for row in palette_rows:
        by_key.setdefault(row["key"], row)

    frame_rows = []
    unknown_ops, unknown_colours = [], []
    invalid_ops, invalid_frames = [], []
    used_colours = set()
    total_ops = total_clipped = 0
    total_painted = total_overdrawn = 0
    for item in frames or []:
        if not isinstance(item, dict):
            raise ValueError("frame must be a dict")
        fid = str(item.get("id") or "").strip()
        label = str(item.get("label") or "").strip()
        start = round(_num(item.get("start_s"),
                           "frame start_s"), 6)
        end = round(_num(item.get("end_s"),
                         "frame end_s"), 6)
        if not fid or end <= start or start < 0:
            invalid_frames.append(fid or "?")
        ops = item.get("ops") or []
        if not isinstance(ops, list):
            raise ValueError("frame ops must be a list")
        if len(ops) > CLAUDEPXL_MAX_ITEMS:
            raise ValueError("too many ops in one frame")

        def _render(ops=ops, fid=fid):
            grid = [[background] * width
                    for _ in range(height)]
            painted_here = set()
            clipped = painted = overdrawn = 0
            for op in ops:
                if not isinstance(op, dict):
                    raise ValueError("op must be a dict")
                kind = str(op.get("op") or "").strip().lower()
                colour = str(
                    op.get("color") or op.get("colour")
                    or "").strip()
                if kind == "clear" and not colour:
                    colour = background
                if kind not in CLAUDEPXL_OPS:
                    unknown_ops.append(
                        "%s:%s" % (fid, kind or "?"))
                    continue
                if colour not in by_key:
                    unknown_colours.append(
                        "%s:%s" % (fid, colour or "?"))
                    continue
                try:
                    pixels, invalid = _op_pixels(
                        op, width, height)
                except ValueError as exc:
                    invalid_ops.append(
                        "%s:%s:%s" % (fid, kind, exc))
                    continue
                if invalid:
                    invalid_ops.append(
                        "%s:%s:%s" % (fid, kind, invalid))
                    continue
                used_colours.add(colour)
                for (px, py) in pixels:
                    if not (0 <= px < width
                            and 0 <= py < height):
                        clipped += 1
                        continue
                    if kind not in ("fill", "clear"):
                        painted += 1
                        if (px, py) in painted_here:
                            overdrawn += 1
                        painted_here.add((px, py))
                    grid[py][px] = colour
            return grid, clipped, painted, overdrawn

        grid, clipped, painted, overdrawn = _render()
        replay_grid, _, _, _ = _render()
        total_ops += len(ops)
        total_clipped += clipped
        total_painted += painted
        total_overdrawn += overdrawn
        rows = ["".join(by_key[c]["char"] if c in by_key
                        else "?" for c in row)
                for row in grid]
        ink = sum(1 for row in grid for c in row
                  if c != background)
        frame_rows.append({
            "id": fid, "label": label,
            "start_s": start, "end_s": end,
            "ops": len(ops), "grid": rows,
            "ink": ink,
            "ink_ratio": round(
                ink / float(width * height), 6),
            "clipped": clipped, "painted": painted,
            "overdrawn": overdrawn,
            "replay_ok": replay_grid == grid,
            "sha256": hashlib.sha256(
                "\n".join(rows).encode()).hexdigest()})
    if len(frame_rows) > CLAUDEPXL_MAX_ITEMS:
        raise ValueError("too many frames")

    changed, static_frames = [], []
    for i in range(1, len(frame_rows)):
        prev = frame_rows[i - 1]["grid"]
        cur = frame_rows[i]["grid"]
        diff = sum(1 for y in range(height)
                   for x in range(width)
                   if prev[y][x] != cur[y][x])
        changed.append({"frame": frame_rows[i]["id"],
                        "changed_pixels": diff})
        if diff == 0:
            static_frames.append(frame_rows[i]["id"])

    overlaps = []
    ordered = sorted(frame_rows,
                     key=lambda r: (r["start_s"], r["id"]))
    for i in range(1, len(ordered)):
        if ordered[i]["start_s"] \
                < ordered[i - 1]["end_s"] - 1e-9:
            overlaps.append(ordered[i]["id"])
    covered = _union_seconds(
        [(max(0.0, row["start_s"]),
          min(duration, row["end_s"]))
         for row in ordered])

    caption_rows, cspans, fast_captions = [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"), "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start or start < 0:
            raise ValueError("caption needs 0 <= start < end")
        text = str(item.get("text") or "").strip()
        wps = len(text.split()) / (end - start)
        caption_rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
            "words_per_s": round(wps, 6)})
        cspans.append((max(0.0, start), min(duration, end)))
        if wps > 4.0:
            fast_captions.append(text[:24])
    cap_covered = _union_seconds(sorted(cspans))

    labels = {}
    for row in palette_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["key"])
    for row in frame_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "canvas": {"width": width, "height": height,
                   "background": background},
        "palette": palette_rows, "frames": frame_rows,
        "changed": changed, "captions": caption_rows,
        "stats": {
            "palette": len(palette_rows),
            "frames": len(frame_rows),
            "ops": total_ops,
            "pixels": width * height,
            "bad_palette": sorted(set(bad_palette)),
            "duplicate_colours": _duplicates(
                palette_rows, "key"),
            "duplicate_chars": _duplicates(
                palette_rows, "char"),
            "duplicate_frames": _duplicates(frame_rows),
            "background_unknown": background not in by_key,
            "unknown_ops": sorted(set(unknown_ops)),
            "unknown_colours": sorted(set(unknown_colours)),
            "invalid_ops": sorted(set(invalid_ops)),
            "invalid_frames": sorted(set(invalid_frames)),
            "overlaps": overlaps,
            "timeline_outside": any(
                r["end_s"] > duration + 1e-9
                for r in frame_rows),
            "frame_coverage": round(covered / duration, 6),
            "clipped": total_clipped,
            "painted": total_painted,
            "overdrawn": total_overdrawn,
            "overdraw_ratio": round(
                total_overdrawn / float(total_painted), 6)
            if total_painted else 0.0,
            "empty_frames": [r["id"] for r in frame_rows
                             if r["ink"] == 0],
            "static_frames": static_frames,
            "replay_ok": all(r["replay_ok"]
                             for r in frame_rows),
            "unused_colours": sorted(
                k for k in by_key
                if k not in used_colours
                and k != background),
            "unlabelled": (
                [r["key"] for r in palette_rows
                 if not r["label"]]
                + [r["id"] for r in frame_rows
                   if not r["label"]]),
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": round(
                cap_covered / duration, 6),
            "fast_captions": fast_captions,
            "no_palette": not palette_rows,
            "no_frames": not frame_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def claudepxl_at(title, canvas, palette, frames,
                 duration_s, time_s, **kwargs):
    """Active frame + grid at one time; gaps and
    out-of-range refused."""
    req = claudepxl_compile(title, canvas, palette, frames,
                            duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    for row in req["frames"]:
        if row["start_s"] <= t < row["end_s"] or (
                t == req["duration_s"]
                and row["end_s"] == req["duration_s"]):
            span = row["end_s"] - row["start_s"]
            return {"t": round(t, 6), "frame": row["id"],
                    "progress": round(
                        (t - row["start_s"]) / span, 6)
                    if span else 0.0,
                    "grid": list(row["grid"]),
                    "ink": row["ink"],
                    "sha256": row["sha256"]}
    raise ValueError("time %ss in a frame gap" % t)


def claudepxl_chapters_text(title, canvas, palette, frames,
                            duration_s, **kwargs):
    """One chapter line per frame + changed-pixel rows."""
    req = claudepxl_compile(title, canvas, palette, frames,
                            duration_s, **kwargs)
    rows = []
    for row in req["frames"]:
        rows.append(
            "frame %s %.3f..%.3fs ops %d ink %d "
            "clipped %d sha %s %s"
            % (row["id"], row["start_s"], row["end_s"],
               row["ops"], row["ink"], row["clipped"],
               row["sha256"][:12], row["label"]))
    for row in req["changed"]:
        rows.append("changed %s %d pixels"
                    % (row["frame"],
                       row["changed_pixels"]))
    return "\n".join(rows) + "\n"


def claudepxl_manifest_text(title, canvas, palette, frames,
                            duration_s, **kwargs):
    """Pixel-code manifest with palette/frame counts."""
    req = claudepxl_compile(title, canvas, palette, frames,
                            duration_s, **kwargs)
    st = req["stats"]
    rows = ["# claudepxl %s %.3fs canvas %dx%d "
            "%d colours %d frames %d ops captions %.0f%% "
            "sha %s"
            % (req["title"], req["duration_s"],
               req["canvas"]["width"],
               req["canvas"]["height"], st["palette"],
               st["frames"], st["ops"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["palette"]:
        rows.append("colour %s %s %s %s"
                    % (row["key"], row["char"], row["hex"],
                       row["label"]))
    for row in req["frames"]:
        rows.append(
            "frame %s %.3f..%.3fs ops %d ink %d "
            "overdrawn %d %s"
            % (row["id"], row["start_s"], row["end_s"],
               row["ops"], row["ink"], row["overdrawn"],
               row["label"]))
    rows.append(
        "clipped %d overdraw %.3f replay %s "
        "unknown-ops %s unknown-colours %s"
        % (st["clipped"], st["overdraw_ratio"],
           st["replay_ok"], st["unknown_ops"] or "none",
           st["unknown_colours"] or "none"))
    return "\n".join(rows) + "\n"


def _rgb(hexv):
    return tuple(int(hexv[i:i + 2], 16) for i in (1, 3, 5))


def claudepxl_png_bytes(title, canvas, palette, frames,
                        duration_s, **kwargs):
    """Frame strip sheet: every frame scaled + timeline."""
    from PIL import Image, ImageDraw
    req = claudepxl_compile(title, canvas, palette, frames,
                            duration_s, **kwargs)
    st = req["stats"]
    by_char = {r["char"]: r for r in req["palette"]}
    bg = by_char.get(
        next((r["char"] for r in req["palette"]
              if r["key"] == req["canvas"]["background"]),
             "."), {"hex": "#181820"})
    scale = max(1, min(28, 320 // max(
        req["canvas"]["width"], 1)))
    fw = req["canvas"]["width"] * scale
    fh = req["canvas"]["height"] * scale
    shown = req["frames"][:4]
    img = Image.new(
        "RGB", (max(1100, 60 + len(shown) * (fw + 24)),
                fh + 230), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "claudepxl %s: canvas %dx%d %d colours "
              "%d frames %d ops"
              % (req["title"], req["canvas"]["width"],
                 req["canvas"]["height"], st["palette"],
                 st["frames"], st["ops"]),
              fill=(240, 240, 245))
    for panel, row in enumerate(shown):
        ox = 40 + panel * (fw + 24)
        draw.rectangle([ox - 2, 58, ox + fw + 2, 62 + fh],
                       outline=(200, 200, 215), width=2)
        draw.text((ox, 64 + fh),
                  "%s %.1f..%.1fs ink %d"
                  % (row["id"][:14], row["start_s"],
                     row["end_s"], row["ink"]),
                  fill=(230, 230, 238))
        for y, line in enumerate(row["grid"]):
            for x, char in enumerate(line):
                entry = by_char.get(char, bg)
                draw.rectangle(
                    [ox + x * scale, 60 + y * scale,
                     ox + (x + 1) * scale - 1,
                     60 + (y + 1) * scale - 1],
                    fill=_rgb(entry["hex"]))
    ty = fh + 110
    draw.rectangle([30, ty, img.width - 30, ty + 44],
                   fill=(40, 40, 52))
    notes = [
        "changed %s" % " | ".join(
            "%s %dpx" % (c["frame"], c["changed_pixels"])
            for c in req["changed"])[:74],
        "clipped %d overdraw %.3f replay %s "
        "captions %.0f%%"
        % (st["clipped"], st["overdraw_ratio"],
           st["replay_ok"], 100 * st["caption_coverage"]),
        "claudepxl sha %s" % req["sha256"][:16]]
    y = ty + 58
    for note in notes:
        draw.text((30, y), note[:78],
                  fill=(180, 240, 200))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def claudepxl_svg_text(title, canvas, palette, frames,
                       duration_s, **kwargs):
    """Frames as run-length SVG rects."""
    req = claudepxl_compile(title, canvas, palette, frames,
                            duration_s, **kwargs)
    st = req["stats"]
    by_char = {r["char"]: r for r in req["palette"]}
    scale = 12
    fw = req["canvas"]["width"] * scale
    fh = req["canvas"]["height"] * scale
    shown = req["frames"][:4]
    width = max(1100, 60 + len(shown) * (fw + 24))
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="%d" height="%d">' % (width, fh + 110),
           '<rect width="%d" height="%d" '
           'fill="#181820"/>' % (width, fh + 110)]
    for panel, row in enumerate(shown):
        ox = 40 + panel * (fw + 24)
        out.append(
            '<rect id="panel-%d" x="%d" y="40" '
            'width="%d" height="%d" fill="none" '
            'stroke="#c8c8d7"/>' % (panel, ox, fw, fh))
        for y, line in enumerate(row["grid"]):
            x = 0
            while x < len(line):
                char = line[x]
                run = 1
                while (x + run < len(line)
                       and line[x + run] == char):
                    run += 1
                entry = by_char.get(char)
                if entry is not None:
                    out.append(
                        '<rect id="px-%s-%d-%d" x="%d" '
                        'y="%d" width="%d" height="%d" '
                        'fill="%s"/>'
                        % (row["id"], y, x,
                           ox + x * scale, 40 + y * scale,
                           run * scale, scale,
                           entry["hex"]))
                x += run
        out.append(
            '<text x="%d" y="%d" fill="#e6e6ee" '
            'font-size="11">%s</text>'
            % (ox, 58 + fh, row["id"]))
    out.append(
        '<text x="30" y="%d" fill="#b4f0c8" '
        'font-size="13">claudepxl %s: %d colours, %d '
        'frames, %d ops</text>'
        % (fh + 88, req["title"], st["palette"],
           st["frames"], st["ops"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("claudepxl-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("claudepxl-licence", "error",
            "licence %r is not contract-only "
            "(augusto-scarvalho/claude-pxl licence "
            "unverified; host outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = claudepxl_compile(
            d.get("title"), d.get("canvas"),
            d.get("palette"), d.get("frames"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("claudepxl-invalid-input", "error", str(exc),
            "declare a pixel program the compiler can hold",
            "canvas")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"palette": st["palette"],
                 "frames": st["frames"],
                 "ops": st["ops"],
                 "sha256": proof["sha256"]}
        if st["no_palette"] or st["no_frames"]:
            add("claudepxl-empty-program", "error",
                "colours %d frames %d declared"
                % (st["palette"], st["frames"]),
                "declare a palette and frames", "canvas")
        if st["duplicate_colours"] or st["duplicate_chars"] \
                or st["duplicate_frames"]:
            add("claudepxl-duplicate-id", "error",
                "duplicate colour(s) %s char(s) %s "
                "frame(s) %s"
                % (st["duplicate_colours"],
                   st["duplicate_chars"],
                   st["duplicate_frames"]),
                "one key/char/id per item", "palette")
        if st["bad_palette"] or st["background_unknown"]:
            add("claudepxl-bad-palette", "error",
                "bad palette entr(ies) %s background "
                "unknown %s"
                % (st["bad_palette"],
                   st["background_unknown"]),
                "one char + #rrggbb per colour, declared "
                "background", "palette")
        if st["unknown_ops"]:
            add("claudepxl-unknown-op", "error",
                "unknown DSL op(s): %s"
                % (st["unknown_ops"],),
                "use fill/clear/rect/circle/line/point",
                "ops")
        if st["unknown_colours"]:
            add("claudepxl-unknown-colour", "error",
                "op(s) naming undeclared colours: %s"
                % (st["unknown_colours"],),
                "paint only with declared palette colours",
                "ops")
        if st["invalid_ops"]:
            add("claudepxl-invalid-op", "error",
                "invalid op geometr(ies): %s"
                % (st["invalid_ops"][:8],),
                "integer coords, positive rect/circle size",
                "ops")
        if st["invalid_frames"] or st["overlaps"]:
            add("claudepxl-invalid-frame", "error",
                "invalid frame(s) %s overlapping %s"
                % (st["invalid_frames"], st["overlaps"]),
                "frames need ids, positive spans, no "
                "overlap", "frames")
        if not st["replay_ok"]:
            add("claudepxl-replay-mismatch", "error",
                "replaying the ops changed a grid",
                "ops must replay deterministically",
                "replay")
        if st["timeline_outside"]:
            add("claudepxl-timeline-outside", "error",
                "frames run outside the %.3fs piece"
                % (proof["duration_s"],),
                "keep frames inside the duration", "frames")
        if st["caption_coverage"] < 0.5:
            add("claudepxl-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("claudepxl-unlabelled", "warning",
                "unlabelled id(s) %s" % (st["unlabelled"],),
                "label every colour and frame", "palette")
        if st["unused_colours"]:
            add("claudepxl-unused-colour", "warning",
                "colour(s) never painted: %s"
                % (st["unused_colours"],),
                "use or drop declared colours", "palette")
        if st["empty_frames"]:
            add("claudepxl-empty-frame", "warning",
                "frame(s) with no ink: %s"
                % (st["empty_frames"],),
                "draw something or drop the frame",
                "frames")
        if st["clipped"]:
            add("claudepxl-clipped", "warning",
                "%d painted pixel(s) fell outside the "
                "canvas" % st["clipped"],
                "keep ops inside the canvas or accept "
                "the crop", "replay")
        if st["overdraw_ratio"] > CLAUDEPXL_OVERDRAW_WARN:
            add("claudepxl-overdraw", "warning",
                "overdraw ratio %.3f over %.2f"
                % (st["overdraw_ratio"],
                   CLAUDEPXL_OVERDRAW_WARN),
                "paint each pixel once where possible",
                "replay")
        if st["static_frames"]:
            add("claudepxl-static-frame", "warning",
                "frame(s) identical to the previous: %s"
                % (st["static_frames"],),
                "change something or merge the frames",
                "frames")
        if st["duplicate_labels"]:
            add("claudepxl-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_labels"],),
                "one label per item", "palette")
        if st["frames"] and not st["timeline_outside"] \
                and st["frame_coverage"] < 0.99:
            add("claudepxl-frame-gap", "warning",
                "frames cover only %.0f%% of the piece"
                % (100 * st["frame_coverage"]),
                "fill the duration or accept stillness",
                "frames")
        if st["fast_captions"]:
            add("claudepxl-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("claudepxl-rendered-mismatch",
                    "error",
                    "rendered claudepxl compile "
                    "differs from claudepxl_compile "
                    "output",
                    "ship claudepxl_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CLAUDEPXL_STATUSES:
        add("claudepxl-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("claudepxl-output-failed", "error",
            "claudepxl marked failed",
            "recompile the program; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "claudepxl", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "claudepxl",
        ("board", "licence", "title", "canvas",
         "palette", "frames", "duration_s"),
        _compile_kwargs)


def claudepxl_plan(d):
    """Plan the claudepxl gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "canvas", "palette", "frames", "duration_s",
    "captions", "rendered": <claudepxl_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("claudepxl", _normalise,
                      _evaluate, d)


def claudepxl_check(plan):
    """Validate a :func:`claudepxl_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("claudepxl", "a",
                       _evaluate,
                       claudepxl_coverage, plan)


def claudepxl_report(plan):
    """Gate result + per-code counts for one program."""
    return _gate_report(claudepxl_check,
                        claudepxl_text, plan)


def claudepxl_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("claudepxl",
                      claudepxl_check, plan)


def claudepxl_coverage():
    """The seven claudepxl guarantees, all enforced,
    plus honest pipeline coverage: this module compiles
    the declared pixel DSL itself (palette, ops in
    order, exact grids, clipped/overdraw/ink/changed
    accounting, replay proof, caption coverage); the
    pixel host (augusto-scarvalho/claude-pxl licence
    unverified, contract only), live replay UI, GIF
    encode and host file write stay outside."""
    return _gate_coverage(
        CLAUDEPXL_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("canvas", "covered",
             "bounded canvas, declared background"),
            ("palette", "covered",
             "key, label, char, hex per colour"),
            ("ops", "covered",
             "fill/clear/rect/circle/line/point"),
            ("frames", "covered",
             "timeline tiling, exact pixel grids"),
            ("replay", "covered",
             "replay proof, clipped, overdraw, changed"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    canvas, palette, frames, duration_s}
    فيُجمَّع البرنامج هنا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "claudepxl needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("canvas") is None \
                or bundle.get("palette") is None \
                or bundle.get("frames") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "claudepxl needs rendered, or "
                "title+canvas+palette+frames"
                "+duration_s")
        bundle["rendered"] = claudepxl_compile(
            bundle["title"], bundle["canvas"],
            bundle["palette"], bundle["frames"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = claudepxl_report(claudepxl_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة بكسل-كود معلن: كانفس محدود بخلفية "
        "معلنة ولوحة ألوان مقفلة بمفتاح وعنوان وحرف "
        "وhex وإطارات بعمليات رسم مرتبة "
        "fill/clear/rect/circle/line/point تُجمَّع "
        "إلى شبكات بكسل دقيقة بحبر ومقصوص وإعادة "
        "رسم وبكسلات متغيرة وإثبات إعادة تشغيل، "
        "والمجهول وغير الصالح والمتداخل وخارج الخط "
        "يحظرون، وورقة شريط إطارات PNG ومخطط SVG "
        "وفصول وبيان قبل الشحن "
        "(claudepxl pixel code dsl palette canvas "
        "ops fill rect circle line point frames grid "
        "replay overdraw clipped ink changed)",
        "board{name}, licence, title, canvas, "
        "palette, frames, duration_s, "
        "captions?, rendered? | "
        "title+canvas+palette+frames"
        "+duration_s, accepted?"),
}
