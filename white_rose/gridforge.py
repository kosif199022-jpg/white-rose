"""بوابة عقد التقاط الشبكة الأصلية (film.gridforge).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``gridforge`` في القلم الحي (run 131،
968dbd5..7df866f): سبرايتات معلنة مفرطة العيّنة —
فن بكسل ناعم أو مكبّر — تُكتشف خليتها الأصلية من
انتظام الكتل أو تُعلن، وتُلتقط كل خلية أصلية
بالأغلبية أو بعينة المركز مع قياس خطأ الالتقاط
وطاقة خارج الشبكة، وتُعتب ألفا المتوسطة، وتُكمَّم
الخلايا المعتمة إلى لوحة ألوان مقفلة بمسافة لكل
لون وتوثيق تدرّج Floyd-Steinberg اختياري. نموذج
isabellagreco1997/sprite-forge مدروس منها (MIT
حسب القائمة فقط، غير موثقة كما دوّن القلم؛
المضيف نفسه غير مضمّن) — عقد فقط، لا مضيف ولا
كود منسوخ، ولا يُدّعى أن استخراج لقطة شاشة أو
إعادة وضعية أو تأليف مشي/خمول حقيقيًا نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـgridforge في الوردة):
``film.pgrid`` شبكة نصية واحدة تُقاس وحدها؛
``film.pixvec`` طبقات بكسل معلنة تُدمج إلى
متجه؛ ``film.cosprite`` عمليات تحرير وكيل على
سبرايت واحد؛ لا شيء قبلها التقط شبكة أصلية من
مصدر مفرط العيّنة بخطأ مقاس وتكميم لوحة مقفلة.

- :func:`gridforge_compile` تجميع الالتقاط وقياسه.
- :func:`gridforge_at` السبرايت النشط عند زمن.
- :func:`gridforge_png_bytes` ورقة اتصال PNG.
- :func:`gridforge_svg_text` الشبكة الأصلية SVG.
- :func:`gridforge_chapters_text` فصول السبرايتات.
- :func:`gridforge_manifest_text` بيان التجميع.
- البوابة ``gridforge_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, sprites, duration_s, captions, palette,
  max_snap_error, max_quantise_distance,
  alpha_threshold, dither, rendered, status,
  accepted} بسبع ضمانات. الإعفاءات بكود دقيق +
  سبب.

حد صريح: مضيف isabellagreco1997/sprite-forge
(رخصة غير موثقة، عقد فقط) واستخراج لقطات
الشاشة وإعادة الوضعية وتأليف المشي/الخمول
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

CAPABILITY = "film.gridforge"

GRIDFORGE_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(isabellagreco1997/sprite-forge MIT per listing "
     "only, unverified; host stays outside, no code "
     "copied)"),
    ("native", "each sprite declares its native cell "
     "size or has it detected from block uniformity; "
     "source size, native size and cropped remainder "
     "measured"),
    ("snapped", "every native cell sampled by majority "
     "or centre; snap error and off-grid energy "
     "measured against the declared ceiling"),
    ("quantised", "opaque native cells quantised to "
     "the locked palette with per-colour distance; "
     "optional Floyd-Steinberg dither accounted"),
    ("alpha", "mean cell alpha thresholded to opaque "
     "or transparent; semi-transparent and "
     "thresholded pixels counted"),
    ("timed", "sprite holds tile the declared "
     "duration and caption coverage and reading "
     "speed are measured; captions under half block"),
    ("rendered", "contact sheet, SVG native grid, "
     "chapters and manifest compiled deterministically "
     "and hashed; tampered blocks"),
)
GRIDFORGE_STATUSES = ("completed", "failed")
GRIDFORGE_MAX_ITEMS = 65536
GRIDFORGE_SNAP_MODES = ("majority", "centre")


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


def _colour(value):
    """One source pixel as an RGBA tuple: None is
    fully transparent, a #rrggbb[aa] string or an
    [r, g, b(, a)] channel list otherwise."""
    if value is None:
        return (0, 0, 0, 0)
    if isinstance(value, str):
        text = value.strip().lstrip("#")
        if len(text) == 6:
            text += "ff"
        if len(text) != 8:
            raise ValueError("colour must be #rrggbb[aa]")
        try:
            return tuple(int(text[i:i + 2], 16)
                         for i in (0, 2, 4, 6))
        except ValueError:
            raise ValueError("colour must be #rrggbb[aa]")
    if isinstance(value, (list, tuple)) \
            and len(value) in (3, 4):
        vals = list(value) + [255] * (4 - len(value))
        for val in vals:
            if not isinstance(val, int) \
                    or isinstance(val, bool) \
                    or not 0 <= val <= 255:
                raise ValueError(
                    "channel must be int 0..255")
        return tuple(vals)
    raise ValueError("pixel must be colour or None")


def _palette_rows(palette):
    rows = []
    for item in palette or []:
        pid = _item_id(item, "palette colour")
        rgba = _colour(item.get("colour"))
        rows.append({
            "id": pid,
            "label": str(item.get("label") or "").strip(),
            "colour": "#%02x%02x%02x" % rgba[:3],
            "rgb": list(rgba[:3])})
    return rows


def _detect_cell(grid, width, height):
    """Largest divisor cell whose blocks are at
    least 90% uniform on average; 1 if none."""
    best = 1
    for cell in range(2, min(width, height) + 1):
        if width % cell or height % cell:
            continue
        shares = []
        for cy in range(height // cell):
            for cx in range(width // cell):
                counts = {}
                for y in range(cy * cell,
                               (cy + 1) * cell):
                    for x in range(cx * cell,
                                   (cx + 1) * cell):
                        px = grid[y][x]
                        counts[px] = counts.get(px, 0) + 1
                shares.append(
                    max(counts.values()) / (cell * cell))
        if shares and sum(shares) / len(shares) >= 0.9:
            best = cell
    return best


def _source_grid(item):
    rows_in = item.get("rows")
    if not isinstance(rows_in, (list, tuple)) \
            or not rows_in \
            or len(rows_in) > GRIDFORGE_MAX_ITEMS:
        raise ValueError("sprite rows must be a list")
    grid = []
    width = None
    for row in rows_in:
        if not isinstance(row, (list, tuple)) or not row:
            raise ValueError("sprite row must be a list")
        if width is None:
            width = len(row)
        elif len(row) != width:
            raise ValueError("sprite rows must align")
        grid.append([_colour(px) for px in row])
    if width * len(grid) > GRIDFORGE_MAX_ITEMS:
        raise ValueError("sprite grid too large")
    return grid, width, len(grid)


def _snap_sprite(grid, width, height, cell, snap,
                 alpha_cap):
    """Snap every native cell by majority or centre
    sample; mean alpha decides opaque/transparent.
    Returns (native_rgb, cell_errors, opaque, semi,
    thresholded)."""
    native = []
    cell_errors = []
    opaque = semi = thresholded = 0
    for cy in range(height // cell):
        native_row = []
        for cx in range(width // cell):
            block = [grid[y][x]
                     for y in range(cy * cell,
                                    (cy + 1) * cell)
                     for x in range(cx * cell,
                                    (cx + 1) * cell)]
            counts = {}
            for px in block:
                counts[px] = counts.get(px, 0) + 1
            majority, hits = max(
                counts.items(),
                key=lambda kv: (kv[1], kv[0]))
            cell_errors.append(1.0 - hits / len(block))
            centre = grid[cy * cell + cell // 2][
                cx * cell + cell // 2]
            chosen = centre if snap == "centre" \
                else majority
            mean_alpha = sum(px[3] for px in block) \
                / len(block)
            semi += sum(1 for px in block
                        if 0 < px[3] < 255)
            if mean_alpha < alpha_cap:
                if mean_alpha > 0:
                    thresholded += 1
                native_row.append(None)
            else:
                opaque += 1
                native_row.append(list(chosen[:3]))
        native.append(native_row)
    return native, cell_errors, opaque, semi, thresholded


def _quantise(native, palette_rows, dither):
    """Nearest locked colour per opaque cell, with
    optional Floyd-Steinberg error diffusion.
    Returns (quantised ids, distances, dithered,
    used palette ids)."""
    native_h = len(native)
    native_w = len(native[0]) if native else 0
    work = [[list(px) if px is not None else None
             for px in row] for row in native]
    quantised = []
    distances = []
    dithered = 0
    used = set()
    for y in range(native_h):
        qrow = []
        for x in range(native_w):
            px = work[y][x]
            if px is None or not palette_rows:
                qrow.append(None)
                continue
            plain = min(
                palette_rows,
                key=lambda r: sum(
                    (px[i] - r["rgb"][i]) ** 2
                    for i in range(3)))
            distances.append(sum(
                (native[y][x][i] - plain["rgb"][i]) ** 2
                for i in range(3)) ** 0.5)
            qrow.append(plain["id"])
            used.add(plain["id"])
            if dither:
                err = [px[i] - plain["rgb"][i]
                       for i in range(3)]
                if any(err):
                    dithered += 1
                for dx, dy, wgt in (
                        (1, 0, 7 / 16), (-1, 1, 3 / 16),
                        (0, 1, 5 / 16), (1, 1, 1 / 16)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < native_w \
                            and 0 <= ny < native_h \
                            and work[ny][nx] is not None:
                        for i in range(3):
                            work[ny][nx][i] += err[i] * wgt
        quantised.append(qrow)
    return quantised, distances, dithered, used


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
        rows.append({
            "start_s": round(start, 6),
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


def gridforge_compile(title, sprites, duration_s,
                      captions=None, palette=None,
                      max_snap_error=0.25,
                      max_quantise_distance=96.0,
                      alpha_threshold=128,
                      dither=False):
    """Compile declared oversampled sprite grids to
    their native grid: declared or detected cell,
    majority/centre snap with error accounting,
    alpha threshold, locked-palette quantise with
    per-colour distance and optional dither.
    Structural problems raise."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("gridforge title required")
    duration = _num(duration_s, "duration_s")
    snap_cap = _num(max_snap_error, "max_snap_error")
    dist_cap = _num(max_quantise_distance,
                    "max_quantise_distance")
    alpha_cap = _num(alpha_threshold, "alpha_threshold")
    if duration <= 0 or not 0 <= snap_cap <= 1 \
            or dist_cap < 0 \
            or not 0 <= alpha_cap <= 255:
        raise ValueError("duration/caps out of range")
    for name, value in (("sprites", sprites),
                        ("captions", captions),
                        ("palette", palette)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > GRIDFORGE_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)
    palette_rows = _palette_rows(palette)
    palette_ids = {r["id"] for r in palette_rows}
    sprite_rows = []
    unknown_snaps = set()
    used_palette = set()
    clock = 0.0
    total_source = total_native = total_opaque = 0
    total_semi = total_thresholded = total_dithered = 0
    snap_errors = []
    quantise_distances = []
    for item in sprites or []:
        sid = _item_id(item, "sprite")
        grid, width, height = _source_grid(item)
        snap = str(item.get("snap") or "majority").strip()
        if snap not in GRIDFORGE_SNAP_MODES:
            unknown_snaps.add(snap or "(empty)")
            snap = "majority"
        declared = item.get("cell")
        detected = declared is None
        if detected:
            cell = _detect_cell(grid, width, height)
        else:
            if not isinstance(declared, int) \
                    or isinstance(declared, bool) \
                    or declared < 1:
                raise ValueError("cell must be int >= 1")
            cell = declared
        if cell > width or cell > height:
            raise ValueError("cell larger than sprite")
        native_w = width // cell
        native_h = height // cell
        remainder = width * height \
            - native_w * cell * native_h * cell
        hold = item.get("hold_s")
        hold = duration / max(len(sprites), 1) \
            if hold is None else _num(hold, "hold_s")
        if hold <= 0:
            raise ValueError("hold_s > 0")
        native, cell_errors, opaque, semi, \
            thresholded = _snap_sprite(
                grid, width, height, cell, snap, alpha_cap)
        quantised, distances, dithered, used = \
            _quantise(native, palette_rows, dither)
        used_palette |= used
        sprite_snap = sum(cell_errors) / len(cell_errors) \
            if cell_errors else 0.0
        snap_errors.extend(cell_errors)
        quantise_distances.extend(distances)
        total_source += width * height
        total_native += native_w * native_h
        total_opaque += opaque
        total_semi += semi
        total_thresholded += thresholded
        total_dithered += dithered
        sprite_rows.append({
            "id": sid,
            "label": str(item.get("label") or "").strip(),
            "snap": snap, "cell": cell,
            "cell_detected": detected,
            "source_w": width, "source_h": height,
            "native_w": native_w, "native_h": native_h,
            "remainder_pixels": remainder,
            "start_s": round(clock, 6),
            "hold_s": round(hold, 6),
            "end_s": round(clock + hold, 6),
            "native_rgb": native,
            "quantised": quantised,
            "opaque_cells": opaque,
            "transparent_cells":
                native_w * native_h - opaque,
            "semi_pixels": semi,
            "thresholded_cells": thresholded,
            "dithered_cells": dithered,
            "snap_error": round(sprite_snap, 6),
            "max_cell_error": round(
                max(cell_errors) if cell_errors else 0.0, 6),
            "mean_quantise_distance": round(
                sum(distances) / len(distances), 6)
            if distances else 0.0,
            "max_quantise_distance": round(
                max(distances), 6) if distances else 0.0})
        clock += hold
    caption_rows, covered, fast_captions = \
        _caption_rows(captions, duration)
    mean_snap = sum(snap_errors) / len(snap_errors) \
        if snap_errors else 0.0
    mean_dist = sum(quantise_distances) \
        / len(quantise_distances) \
        if quantise_distances else 0.0
    max_dist = max(quantise_distances) \
        if quantise_distances else 0.0
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "max_snap_error": round(snap_cap, 6),
        "max_quantise_distance": round(dist_cap, 6),
        "alpha_threshold": int(alpha_cap),
        "dither": bool(dither),
        "sprites": sprite_rows, "palette": palette_rows,
        "captions": caption_rows,
        "stats": {
            "sprites": len(sprite_rows),
            "palette_colours": len(palette_rows),
            "source_pixels": total_source,
            "native_cells": total_native,
            "opaque_cells": total_opaque,
            "transparent_cells":
                total_native - total_opaque,
            "cells": sorted({r["cell"]
                             for r in sprite_rows}),
            "detected_cells": [r["id"] for r in sprite_rows
                               if r["cell_detected"]],
            "snap_error": round(mean_snap, 6),
            "off_grid_energy": round(mean_snap, 6),
            "max_cell_error": round(
                max(snap_errors), 6) if snap_errors else 0.0,
            "over_snap": mean_snap > snap_cap,
            "mean_quantise_distance": round(mean_dist, 6),
            "max_quantise_distance": round(max_dist, 6),
            "over_quantise": max_dist > dist_cap,
            "dithered_cells": total_dithered,
            "semi_pixels": total_semi,
            "thresholded_cells": total_thresholded,
            "timeline_s": round(clock, 6),
            "timeline_coverage": round(
                clock / duration, 6),
            "timeline_outside": clock > duration + 1e-9,
            "unknown_snaps": sorted(unknown_snaps),
            "duplicate_sprites": _dup_ids(sprite_rows),
            "duplicate_palette": _dup_ids(palette_rows),
            "unlabelled": [r["id"] for r in
                           sprite_rows + palette_rows
                           if not r["label"]],
            "empty_sprites": [r["id"] for r in sprite_rows
                              if not r["opaque_cells"]],
            "non_divisible": [r["id"] for r in sprite_rows
                              if r["remainder_pixels"]],
            "unused_palette": sorted(
                palette_ids - used_palette),
            "caption_coverage": round(covered / duration, 6),
            "fast_captions": fast_captions,
            "no_sprites": not sprite_rows,
            "no_palette": not palette_rows
            and total_opaque > 0}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def gridforge_at(title, sprites, duration_s, time_s,
                 **kwargs):
    """Active sprite at one time with hold progress
    and its native size; out-of-range refused."""
    req = gridforge_compile(title, sprites, duration_s,
                            **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    active = None
    for sprite in req["sprites"]:
        if sprite["start_s"] <= t < sprite["end_s"] or (
                t == req["duration_s"]
                and sprite["end_s"] == t):
            active = sprite
    if active is None:
        return {"t": round(t, 6), "sprite": None,
                "cell": None, "native": None,
                "progress": 0.0}
    return {"t": round(t, 6), "sprite": active["id"],
            "cell": active["cell"],
            "native": [active["native_w"],
                       active["native_h"]],
            "progress": round(
                (t - active["start_s"])
                / active["hold_s"], 6)}


def gridforge_chapters_text(title, sprites, duration_s,
                            **kwargs):
    """One chapter line per sprite hold."""
    req = gridforge_compile(title, sprites, duration_s,
                            **kwargs)
    rows = []
    for sprite in req["sprites"]:
        rows.append(
            "sprite %s %.3f..%.3fs cell %d native %dx%d "
            "snap %.4f %s"
            % (sprite["id"], sprite["start_s"],
               sprite["end_s"], sprite["cell"],
               sprite["native_w"], sprite["native_h"],
               sprite["snap_error"], sprite["label"]))
        for row in sprite["quantised"]:
            rows.append("  " + " ".join(
                cell or "." for cell in row))
    return "\n".join(rows) + ("\n" if rows else "")


def gridforge_manifest_text(title, sprites, duration_s,
                            **kwargs):
    """Sprite/palette manifest with snap accounting."""
    req = gridforge_compile(title, sprites, duration_s,
                            **kwargs)
    st = req["stats"]
    rows = ["# gridforge %s %.3fs %d sprites %d native "
            "cells snap %.4f quantise %.2f/%.2f "
            "captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["sprites"], st["native_cells"],
               st["snap_error"],
               st["mean_quantise_distance"],
               st["max_quantise_distance"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for sprite in req["sprites"]:
        rows.append(
            "sprite %s cell %d%s source %dx%d native "
            "%dx%d opaque %d snap %.4f"
            % (sprite["id"], sprite["cell"],
               " detected" if sprite["cell_detected"]
               else "", sprite["source_w"],
               sprite["source_h"], sprite["native_w"],
               sprite["native_h"], sprite["opaque_cells"],
               sprite["snap_error"]))
    for colour in req["palette"]:
        rows.append("palette %s %s %s"
                    % (colour["id"], colour["colour"],
                       colour["label"]))
    rows.append("dither %s dithered %d semi %d "
                "thresholded %d unused %s"
                % (req["dither"], st["dithered_cells"],
                   st["semi_pixels"],
                   st["thresholded_cells"],
                   st["unused_palette"] or "none"))
    return "\n".join(rows) + "\n"


def gridforge_png_bytes(title, sprites, duration_s,
                        **kwargs):
    """Contact sheet: snapped native grids enlarged."""
    from PIL import Image, ImageDraw
    req = gridforge_compile(title, sprites, duration_s,
                            **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "gridforge %s: %d sprites %d native cells "
              "snap %.4f"
              % (req["title"], st["sprites"],
                 st["native_cells"], st["snap_error"]),
              fill=(240, 240, 245))
    palette = {r["id"]: tuple(r["rgb"])
               for r in req["palette"]}
    x_cursor = 30
    for sprite in req["sprites"][:6]:
        scale = max(8, min(36, 300 // max(
            sprite["native_w"], 1)))
        draw.text((x_cursor, 60),
                  "%s cell %d" % (sprite["id"],
                                  sprite["cell"]),
                  fill=(180, 240, 200))
        for y, row in enumerate(sprite["quantised"]):
            for x, cell_id in enumerate(row):
                fill = palette.get(cell_id, (52, 52, 64))
                draw.rectangle(
                    [x_cursor + x * scale,
                     90 + y * scale,
                     x_cursor + (x + 1) * scale - 2,
                     90 + (y + 1) * scale - 2],
                    fill=fill)
        x_cursor += sprite["native_w"] * scale + 40
    notes = [
        "source %d px -> native %d cells, opaque %d"
        % (st["source_pixels"], st["native_cells"],
           st["opaque_cells"]),
        "snap error %.4f max cell %.4f"
        % (st["snap_error"], st["max_cell_error"]),
        "quantise mean %.2f max %.2f dithered %d"
        % (st["mean_quantise_distance"],
           st["max_quantise_distance"],
           st["dithered_cells"]),
        "semi %d thresholded %d captions %.0f%%"
        % (st["semi_pixels"], st["thresholded_cells"],
           100 * st["caption_coverage"]),
        "gridforge sha %s" % req["sha256"][:16]]
    y = 430
    for note in notes:
        draw.text((30, y), note[:78],
                  fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def gridforge_svg_text(title, sprites, duration_s,
                       **kwargs):
    """The snapped native grids as SVG cell blocks."""
    req = gridforge_compile(title, sprites, duration_s,
                            **kwargs)
    st = req["stats"]
    palette = {r["id"]: r["colour"]
               for r in req["palette"]}
    height = 80 + max(
        [r["native_h"] * 24 for r in req["sprites"]]
        or [24])
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="1100" height="%d">' % height,
             '<rect width="1100" height="%d" '
             'fill="#181820"/>' % height]
    x_cursor = 10
    for sprite in req["sprites"]:
        parts.append(
            '<text x="%d" y="24" fill="#b4f0c8" '
            'font-size="13">%s</text>'
            % (x_cursor, sprite["id"]))
        for y, row in enumerate(sprite["quantised"]):
            for x, cell_id in enumerate(row):
                if cell_id is None:
                    continue
                parts.append(
                    '<rect id="%s-%d-%d" x="%d" y="%d" '
                    'width="22" height="22" fill="%s"/>'
                    % (sprite["id"], x, y,
                       x_cursor + x * 24, 36 + y * 24,
                       palette.get(cell_id, "#78788c")))
        x_cursor += sprite["native_w"] * 24 + 30
    parts.append(
        '<text x="10" y="%d" fill="#b4b4c3" '
        'font-size="13">gridforge %s: %d sprites, '
        '%d native cells, snap %.4f</text>'
        % (height - 12, req["title"], st["sprites"],
           st["native_cells"], st["snap_error"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "palette": d.get("palette"),
            "max_snap_error": d.get(
                "max_snap_error", 0.25),
            "max_quantise_distance": d.get(
                "max_quantise_distance", 96.0),
            "alpha_threshold": d.get(
                "alpha_threshold", 128),
            "dither": bool(d.get("dither"))}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("gridforge-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("gridforge-licence", "error",
            "licence %r is not contract-only "
            "(isabellagreco1997/sprite-forge MIT per "
            "listing only, unverified; host outside, "
            "no code copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = gridforge_compile(
            d.get("title"), d.get("sprites"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("gridforge-invalid-input", "error", str(exc),
            "declare sprites the compiler can hold",
            "native")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"sprites": st["sprites"],
                 "native_cells": st["native_cells"],
                 "snap_error": st["snap_error"],
                 "mean_quantise_distance":
                     st["mean_quantise_distance"],
                 "sha256": proof["sha256"]}
        if st["no_sprites"]:
            add("gridforge-no-sprites", "error",
                "no sprites declared",
                "declare the oversampled sprites",
                "native")
        if st["duplicate_sprites"] \
                or st["duplicate_palette"]:
            add("gridforge-duplicate-id", "error",
                "duplicate id(s) sprites %s palette %s"
                % (st["duplicate_sprites"],
                   st["duplicate_palette"]),
                "one id per sprite/palette colour",
                "native")
        if st["no_palette"]:
            add("gridforge-no-palette", "error",
                "opaque cells but no locked palette",
                "declare the locked palette",
                "quantised")
        if st["unknown_snaps"]:
            add("gridforge-unknown-snap", "error",
                "snap mode(s) %s not majority/centre"
                % (st["unknown_snaps"],),
                "use a declared snap mode", "snapped")
        if st["over_snap"]:
            add("gridforge-snap-error", "error",
                "snap error %.4f over ceiling %.4f; "
                "source is off its native grid"
                % (st["snap_error"],
                   proof["max_snap_error"]),
                "re-export on the native grid or "
                "declare the true cell", "snapped")
        if st["over_quantise"]:
            add("gridforge-quantise-distance", "error",
                "quantise distance %.2f over ceiling "
                "%.2f" % (st["max_quantise_distance"],
                          proof["max_quantise_distance"]),
                "extend the locked palette or "
                "recolour the source", "quantised")
        if st["timeline_outside"]:
            add("gridforge-timeline-outside", "error",
                "holds tile %.3fs past the %.3fs piece"
                % (st["timeline_s"], proof["duration_s"]),
                "keep holds inside the duration",
                "timed")
        if st["caption_coverage"] < 0.5:
            add("gridforge-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "timed")
        if st["unlabelled"]:
            add("gridforge-unlabelled", "warning",
                "unlabelled sprite/palette id(s) %s"
                % (st["unlabelled"],),
                "label every sprite and colour",
                "native")
        if st["detected_cells"]:
            add("gridforge-detected-cell", "warning",
                "native cell detected, not declared, "
                "for %s" % (st["detected_cells"],),
                "declare the native cell size",
                "native")
        if st["non_divisible"]:
            add("gridforge-non-divisible", "warning",
                "sprite(s) %s do not divide by their "
                "cell; remainder cropped"
                % (st["non_divisible"],),
                "crop the source to whole cells",
                "native")
        if st["empty_sprites"]:
            add("gridforge-empty-sprite", "warning",
                "sprite(s) %s snap to no opaque cells"
                % (st["empty_sprites"],),
                "drop or repaint empty sprites",
                "alpha")
        if st["semi_pixels"]:
            add("gridforge-semi-alpha", "warning",
                "%d semi-transparent source pixels; "
                "edges will threshold hard"
                % st["semi_pixels"],
                "flatten alpha before snapping",
                "alpha")
        if st["snap_error"] > proof["max_snap_error"] / 2 \
                and not st["over_snap"]:
            add("gridforge-high-snap", "warning",
                "snap error %.4f is over half the "
                "ceiling" % st["snap_error"],
                "check the native cell size",
                "snapped")
        if st["mean_quantise_distance"] > 24.0:
            add("gridforge-far-colour", "warning",
                "mean quantise distance %.2f; palette "
                "is far from the source"
                % st["mean_quantise_distance"],
                "grow the palette toward the source",
                "quantised")
        if st["unused_palette"]:
            add("gridforge-unused-palette", "warning",
                "palette colour(s) never used: %s"
                % st["unused_palette"],
                "drop dead palette colours",
                "quantised")
        if st["sprites"] and not st["timeline_outside"] \
                and st["timeline_coverage"] < 0.99:
            add("gridforge-timeline-gap", "warning",
                "holds tile only %.0f%% of the piece"
                % (100 * st["timeline_coverage"]),
                "tile the whole duration", "timed")
        if st["fast_captions"]:
            add("gridforge-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "timed")
        if complete:
            if rendered != proof:
                add("gridforge-rendered-mismatch", "error",
                    "rendered gridforge compile differs "
                    "from gridforge_compile output",
                    "ship gridforge_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in GRIDFORGE_STATUSES:
        add("gridforge-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("gridforge-output-failed", "error",
            "gridforge marked failed",
            "recompile the sprites; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'gridforge', raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'gridforge',
        ('board', 'licence', 'title', 'sprites',
         'duration_s'),
        _compile_kwargs)


def gridforge_plan(d):
    """Plan the gridforge gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "sprites", "duration_s", "captions", "palette",
    "max_snap_error", "max_quantise_distance",
    "alpha_threshold", "dither",
    "rendered": <gridforge_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("gridforge", _normalise,
                      _evaluate, d)


def gridforge_check(plan):
    """Validate a :func:`gridforge_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("gridforge", "a",
                       _evaluate,
                       gridforge_coverage, plan)


def gridforge_report(plan):
    """Gate result + per-code counts for one sprite set."""
    return _gate_report(gridforge_check, gridforge_text,
                        plan)


def gridforge_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("gridforge", gridforge_check, plan)


def gridforge_coverage():
    """The seven gridforge guarantees, all enforced,
    plus honest pipeline coverage: this module
    compiles the declared oversampled grids itself
    (native cell detection, majority/centre snap
    with error accounting, alpha threshold,
    locked-palette quantise with dither accounting);
    the sprite host (isabellagreco1997/sprite-forge
    MIT per listing only, unverified, contract
    only), screenshot extraction, re-posing,
    walk/idle authoring and host file write stay
    outside."""
    return _gate_coverage(
        GRIDFORGE_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("native", "covered",
             "cell declare/detect, remainder"),
            ("snapped", "covered",
             "majority/centre, snap error"),
            ("quantised", "covered",
             "locked palette, distance, dither"),
            ("alpha", "covered",
             "threshold, semi accounting"),
            ("timed", "covered",
             "holds, caption coverage, speed"),
            ("rendered", "covered",
             "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    sprites, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "gridforge needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("sprites") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "gridforge needs rendered, or title+"
                "sprites+duration_s")
        bundle["rendered"] = gridforge_compile(
            bundle["title"], bundle["sprites"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = gridforge_report(gridforge_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد التقاط الشبكة الأصلية: سبرايتات "
        "معلنة مفرطة العيّنة تُكتشف خليتها الأصلية "
        "من انتظام الكتل أو تُعلن، وتُلتقط كل خلية "
        "بالأغلبية أو بعينة المركز مع قياس خطأ "
        "الالتقاط وطاقة خارج الشبكة، وتُعتب ألفا "
        "المتوسطة، وتُكمَّم الخلايا المعتمة إلى "
        "لوحة ألوان مقفلة بمسافة لكل لون وتدرّج "
        "اختياري، وخارج الشبكة وبعيد اللون وخارج "
        "الخط يحظرون، وتغطية التعليقات تُقاس، "
        "وورقة PNG وشبكة SVG وفصول وبيان قبل "
        "الشحن (gridforge native grid snap majority "
        "centre quantise palette dither alpha "
        "sprite)",
        "board{name}, licence, title, sprites, "
        "duration_s, captions?, palette?, "
        "max_snap_error?, max_quantise_distance?, "
        "alpha_threshold?, dither?, "
        "rendered? | title+sprites+duration_s, "
        "accepted?"),
}
