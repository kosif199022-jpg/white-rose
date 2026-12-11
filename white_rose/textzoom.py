"""بوابة التكبير العالي للنص الصغير
(film.textzoom).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``textzoom`` في القلم الحي (run 116):
الوحدة هنا هي كتلة النص الصغير المعلنة نفسها —
كتل بمعرّف وامتداد وعنوان ومستطيل وحجم خط
``font_px`` يُشتقّ منها التكبير الذي تحتاجه كل
كتلة ليبلغ خطها الهدف المقروء ``target_px``،
محصورًا بسقف ``max_zoom`` ومحدودًا بأن تتسع
الكتلة زائد الحشوة ``pad_px`` داخل قصّ مقفل
النسبة، وتُجمَّع لكل إطار قيم التكبير والمركز
والقصّ والحجم الفعّال بتخفيف smoothstep دخولًا
وخروجًا والقصّ محصور داخل الإطار. الحجم الفعّال
قبل التكبير وعند الإبقاء يُقاس لكل كتلة، والكتل
الباقية دون الهدف عند الإبقاء تحظر وإطارات ما
دون العتبة تُعدّ، وترتيب القراءة (البداية ثم
أعلى-يسار) وزمن الإبقاء مقابل زمن قراءة العنوان
يُقاسان، وتغطية التعليقات وسرعة قراءتها
تُقاسان، وورقة PNG وخريطة SVG وفصول وبيان
تُجمَّع حتميًا وتُهشَّم. نموذج OhMyShot مدروس
منها (GPL-3.0 كما دوّنه القلم: تسجيل فقط
DO-NOT-EMBED، المضيف نفسه غير مضمّن ولا أي
رندر MP4) — عقد فقط، لا مضيف ولا كود منسوخ،
وادّعاء ترخيص قابل للتضمين يُحظر.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.elemzoom`` تكبير مفتوت على
مستطيل عنصر مكتشف حول نقرة، و``film.caretzoom``
مناطق تكبير تلقائية تتبع مؤشر النص أثناء
الكتابة، و``film.settlezoom`` إطارات مفتاحية
عند استقرار المؤشر، و``film.suggestzoom``
مقاطع تكبير مقترحة بانتظار قرار؛ لا شيء قبلها
اشتقّ التكبير المطلوب من حجم خط معلن ليبلغ
هدفًا مقروءًا مع قياس الوضوح قبل/بعد وترتيب
القراءة والإبقاء.

- :func:`textzoom_compile` تجميع الكتل إلى
  تكبير/قصّ لكل إطار وقياس الوضوح.
- :func:`textzoom_at` التكبير والقصّ عند زمن.
- :func:`textzoom_png_bytes` ورقة اتصال PNG.
- :func:`textzoom_svg_text` خريطة المستطيلات
  والخط الزمني SVG.
- :func:`textzoom_chapters_text` فصول الكتل.
- :func:`textzoom_manifest_text` بيان التكبير.
- البوابة ``textzoom_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, blocks, duration_s, fps, width, height,
  target_px, max_zoom, ease_s, pad_px, captions,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف OhMyShot (GPL-3.0، تسجيل فقط)
وأي رندر MP4 يبقون خارجًا، وكتل النص معلنة
فقط (لا كشف نص ولا تسجيل شاشة هنا)؛ البوابة
تجمّع وتربط وتحكم هنا محليًا.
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

CAPABILITY = "film.textzoom"

TEXTZOOM_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (OhMyShot is GPL-3.0, "
     "record-only; recorder host stays outside, "
     "no code copied)"),
    ("tracked", "text blocks carry id, span, "
     "label, rect and font_px; unlabelled, "
     "outside, duplicate-id, out-of-order, "
     "duplicate-start and overlapping blocks named"),
    ("magnified", "required magnification to reach "
     "the readable target px compiled per block, "
     "capped at max_zoom and limited so the block "
     "plus padding fits the aspect-locked crop; "
     "smoothstep in/out, crop clamped in frame"),
    ("legible", "effective px before and at hold "
     "measured per block; blocks still below the "
     "target at hold block, below-threshold frames "
     "counted"),
    ("read", "reading order (start, then top-left) "
     "and dwell per block measured against label "
     "reading time; mismatches and short dwell warn"),
    ("captioned", "caption coverage of the "
     "timeline and reading speed measured; "
     "captions under half the timeline block"),
    ("rendered", "contact sheet, SVG map, chapters "
     "and manifest compiled deterministically and "
     "hashed; tampered blocks"),
)
TEXTZOOM_STATUSES = ("completed", "failed")
TEXTZOOM_MAX_BLOCKS = 65536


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


def _parse_blocks(blocks, duration, width, height,
                  target, cap, pad):
    if blocks is None:
        blocks = []
    if not isinstance(blocks, (list, tuple)) \
            or len(blocks) > TEXTZOOM_MAX_BLOCKS:
        raise ValueError("blocks must be a list")
    parsed, seen, duplicate_ids = [], set(), []
    for raw in blocks:
        if not isinstance(raw, dict):
            raise ValueError("block must be a dict")
        bid = str(raw.get("id") or "").strip()
        if not bid:
            raise ValueError("block id required")
        if bid in seen and bid not in duplicate_ids:
            duplicate_ids.append(bid)
        seen.add(bid)
        start = _num(raw.get("start_s"), "start_s")
        end = _num(raw.get("end_s"), "end_s")
        if end <= start:
            raise ValueError("block span invalid")
        x = _num(raw.get("x"), "block x")
        y = _num(raw.get("y"), "block y")
        w = _num(raw.get("w"), "block w")
        h = _num(raw.get("h"), "block h")
        font = _num(raw.get("font_px"), "font_px")
        if w <= 0 or h <= 0 or font <= 0:
            raise ValueError("block w/h/font_px > 0")
        label = str(raw.get("label") or "").strip()
        required = target / font
        fit = min(width / (w + 2 * pad),
                  height / (h + 2 * pad))
        applied = max(min(max(required, 1.0), cap, fit),
                      0.05)
        dwell = end - start
        words = len(label.split())
        parsed.append({
            "id": bid, "start_s": round(start, 6),
            "end_s": round(end, 6), "label": label,
            "x": round(x, 6), "y": round(y, 6),
            "w": round(w, 6), "h": round(h, 6),
            "font_px": round(font, 6),
            "centre": [round(x + w / 2, 6),
                       round(y + h / 2, 6)],
            "required_zoom": round(required, 6),
            "fit_zoom": round(fit, 6),
            "applied_zoom": round(applied, 6),
            "capped": required > cap + 1e-9,
            "fit_limited":
                fit < min(required, cap) - 1e-9,
            "effective_px": round(font * applied, 6),
            "readable": font * applied >= target - 1e-9,
            "already_readable": required <= 1.0 + 1e-9,
            "dwell_s": round(dwell, 6),
            "dwell_needed_s": round(1.0 + 0.3 * words, 6),
            "short_dwell":
                dwell < 1.0 + 0.3 * words - 1e-9,
            "outside": start < 0 or end > duration,
            "outside_frame": x < 0 or y < 0
                or x + w > width or y + h > height})
    return parsed, duplicate_ids


def _envelope(blk, local, ease):
    """Smoothstep in/out envelope of one block."""
    span = blk["end_s"] - blk["start_s"]
    e = min(ease, span / 2) if ease > 0 else 0.0
    if e <= 0:
        return 1.0
    if local < e:
        u = local / e
    elif local > span - e:
        u = (span - local) / e
    else:
        return 1.0
    return u * u * (3 - 2 * u)


def _compile_frames(parsed, duration, fps, width,
                    height, target, ease):
    frame_count = int(round(duration * fps))
    if frame_count < 1 or frame_count > 10000000:
        raise ValueError("frame count out of range")
    frames, idle_frames, below = [], 0, 0
    clamped = set()
    for index in range(frame_count):
        t = index / fps
        blk = None
        for cand in parsed:
            if cand["start_s"] <= t < cand["end_s"]:
                blk = cand
                break
        if blk is None:
            idle_frames += 1
            frames.append({"frame": index,
                           "t": round(t, 6),
                           "block": None, "zoom": 1.0,
                           "centre": [width / 2,
                                      height / 2],
                           "crop": [0.0, 0.0,
                                    width, height],
                           "effective_px": None,
                           "readable": None})
            continue
        env = _envelope(blk, t - blk["start_s"], ease)
        zoom = max(1.0 + (blk["applied_zoom"] - 1.0)
                   * env, 0.05)
        cx = width / 2 + env * (blk["centre"][0]
                                - width / 2)
        cy = height / 2 + env * (blk["centre"][1]
                                 - height / 2)
        crop_w, crop_h = width / zoom, height / zoom
        ccx = min(max(cx, crop_w / 2),
                  width - crop_w / 2) \
            if crop_w <= width else width / 2
        ccy = min(max(cy, crop_h / 2),
                  height - crop_h / 2) \
            if crop_h <= height else height / 2
        if abs(ccx - cx) > 1e-9 \
                or abs(ccy - cy) > 1e-9:
            clamped.add(blk["id"])
        eff = blk["font_px"] * zoom
        readable = eff >= target - 1e-9
        if not readable:
            below += 1
        frames.append({
            "frame": index, "t": round(t, 6),
            "block": blk["id"], "zoom": round(zoom, 6),
            "centre": [round(ccx, 6), round(ccy, 6)],
            "crop": [round(ccx - crop_w / 2, 6),
                     round(ccy - crop_h / 2, 6),
                     round(crop_w, 6),
                     round(crop_h, 6)],
            "effective_px": round(eff, 6),
            "readable": readable})
    return frames, frame_count, idle_frames, below, \
        clamped


def _parse_captions(captions, duration):
    caption_spans = []
    for raw in captions or []:
        if not isinstance(raw, dict):
            raise ValueError("caption must be a dict")
        start = _num(raw.get("start_s"), "cap start")
        end = _num(raw.get("end_s"), "cap end")
        if start < 0 or end <= start or end > duration:
            raise ValueError("caption span invalid")
        caption_spans.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "text": str(raw.get("text") or "").strip()})
    cursor_t = covered = 0.0
    for cap_item in sorted(caption_spans,
                           key=lambda c: c["start_s"]):
        if cap_item["end_s"] > cursor_t:
            covered += cap_item["end_s"] - max(
                cursor_t, cap_item["start_s"])
            cursor_t = cap_item["end_s"]
    fast_captions = [
        c["text"][:24] for c in caption_spans
        if c["text"] and len(c["text"].split())
        / max(c["end_s"] - c["start_s"], 1e-9) > 4.0]
    return caption_spans, covered, fast_captions


def textzoom_compile(title, blocks, duration_s, fps=30,
                     width=1920, height=1080,
                     target_px=28.0, max_zoom=4.0,
                     ease_s=0.6, pad_px=24.0,
                     captions=None):
    """Compile declared small-text blocks to per-frame
    magnification: each block's required zoom to reach
    ``target_px`` effective px, capped at ``max_zoom``
    and fit-limited so block plus ``pad_px`` fits the
    aspect-locked crop, smoothstep in/out, crop clamped
    in frame. Legibility before/at hold, below-threshold
    frames, reading order, dwell and captions measured.
    Structural problems raise."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("textzoom title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    target = _num(target_px, "target_px")
    cap = _num(max_zoom, "max_zoom")
    ease = _num(ease_s, "ease_s")
    pad = _num(pad_px, "pad_px")
    if min(duration, fps, width, height, target) <= 0 \
            or cap < 1.0 or ease < 0 or pad < 0:
        raise ValueError("duration/fps/frame/target > 0, "
                         "max_zoom >= 1, ease/pad >= 0")
    parsed, duplicate_ids = _parse_blocks(
        blocks, duration, width, height, target, cap, pad)
    starts = [b["start_s"] for b in parsed]
    out_of_order = sum(1 for a, b in zip(starts,
                                         starts[1:])
                       if b < a)
    duplicate_starts = len(starts) - len(set(starts))
    overlaps = []
    ordered = sorted(parsed, key=lambda b: b["start_s"])
    for a, b in zip(ordered, ordered[1:]):
        if b["start_s"] < a["end_s"] - 1e-9:
            overlaps.append(b["id"])
    reading = [b["id"] for b in sorted(
        parsed, key=lambda b: (b["start_s"], b["y"],
                               b["x"], b["id"]))]
    declared = [b["id"] for b in parsed]
    order_mismatch = sum(1 for a, b in zip(declared,
                                           reading)
                         if a != b)
    frames, frame_count, idle_frames, below, clamped = \
        _compile_frames(parsed, duration, fps, width,
                        height, target, ease)
    caption_spans, covered, fast_captions = \
        _parse_captions(captions, duration)
    fonts = [b["font_px"] for b in parsed]
    effs = [b["effective_px"] for b in parsed]
    out = {
        "title": title, "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "target_px": round(target, 6),
        "max_zoom": round(cap, 6),
        "blocks": parsed, "frames": frames,
        "captions": caption_spans,
        "stats": {
            "blocks": len(parsed), "frames": frame_count,
            "active_frames": frame_count - idle_frames,
            "idle_frames": idle_frames,
            "idle_gap_s": round(idle_frames / fps, 6),
            "duration_s": round(duration, 6),
            "target_px": round(target, 6),
            "max_zoom": round(cap, 6),
            "required_zoom_max": max(
                [b["required_zoom"] for b in parsed]
                or [0.0]),
            "applied_zoom_max": max(
                [b["applied_zoom"] for b in parsed]
                or [0.0]),
            "capped": [b["id"] for b in parsed
                       if b["capped"]],
            "fit_limited": [b["id"] for b in parsed
                            if b["fit_limited"]],
            "unreadable": [b["id"] for b in parsed
                           if not b["readable"]],
            "already_readable": [
                b["id"] for b in parsed
                if b["already_readable"]],
            "high_zoom": [b["id"] for b in parsed
                          if b["applied_zoom"] > 3.5],
            "effective_before_min_px":
                min(fonts or [0.0]),
            "effective_before_mean_px": round(
                sum(fonts) / len(fonts), 6)
                if fonts else 0.0,
            "effective_after_min_px": min(effs or [0.0]),
            "effective_after_mean_px": round(
                sum(effs) / len(effs), 6) if effs else 0.0,
            "below_threshold_frames": below,
            "reading_order": reading,
            "order_mismatch": order_mismatch,
            "dwell_min_s": min(
                [b["dwell_s"] for b in parsed] or [0.0]),
            "short_dwell": [b["id"] for b in parsed
                            if b["short_dwell"]],
            "centre_clamped": sorted(clamped),
            "captions": len(caption_spans),
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "unlabelled": [b["id"] for b in parsed
                           if not b["label"]],
            "outside_blocks": [b["id"] for b in parsed
                               if b["outside"]],
            "outside_frame": [b["id"] for b in parsed
                              if b["outside_frame"]],
            "duplicate_ids": duplicate_ids,
            "duplicate_starts": duplicate_starts,
            "out_of_order": out_of_order,
            "overlaps": overlaps,
            "no_blocks": not parsed}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def textzoom_at(title, blocks, duration_s, time_s,
                **kwargs):
    """Zoom/crop/effective-px at one time; out-of-range
    times are refused, idle times name no block."""
    req = textzoom_compile(title, blocks, duration_s,
                           **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    index = min(int(t * req["fps"]),
                len(req["frames"]) - 1)
    frame = req["frames"][index]
    return {"t": round(t, 6), "frame": frame["frame"],
            "block": frame["block"], "zoom": frame["zoom"],
            "centre": frame["centre"],
            "crop": frame["crop"],
            "effective_px": frame["effective_px"],
            "readable": frame["readable"],
            "idle": frame["block"] is None}


def textzoom_chapters_text(title, blocks, duration_s,
                           **kwargs):
    """One chapter line per text block."""
    req = textzoom_compile(title, blocks, duration_s,
                           **kwargs)
    lines = [
        "%s %.3f..%.3f font %.1fpx zoom %.2fx/%.2fx "
        "effective %.1fpx dwell %.1fs %s"
        % (b["id"], b["start_s"], b["end_s"],
           b["font_px"], b["applied_zoom"],
           b["required_zoom"], b["effective_px"],
           b["dwell_s"], b["label"])
        for b in req["blocks"]]
    return "\n".join(lines) + ("\n" if lines else "")


def textzoom_manifest_text(title, blocks, duration_s,
                           **kwargs):
    """Text-zoom compile manifest."""
    req = textzoom_compile(title, blocks, duration_s,
                           **kwargs)
    st = req["stats"]
    lines = ["# textzoom %s %.3fs %d blocks %d frames "
             "target %.0fpx zoom max %.2fx effective "
             "%.1f->%.1fpx below %d captions %.0f%% "
             "sha %s"
             % (req["title"], st["duration_s"],
                st["blocks"], st["frames"],
                st["target_px"], st["applied_zoom_max"],
                st["effective_before_min_px"],
                st["effective_after_min_px"],
                st["below_threshold_frames"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for blk in req["blocks"]:
        lines.append(
            "block %s %.3f..%.3f rect %.0f,%.0f "
            "%.0fx%.0f font %.1fpx required %.2fx "
            "applied %.2fx effective %.1fpx "
            "readable %s %s"
            % (blk["id"], blk["start_s"], blk["end_s"],
               blk["x"], blk["y"], blk["w"], blk["h"],
               blk["font_px"], blk["required_zoom"],
               blk["applied_zoom"], blk["effective_px"],
               blk["readable"], blk["label"]))
    for cap_item in req["captions"]:
        lines.append("caption %.3f..%.3f %s"
                     % (cap_item["start_s"],
                        cap_item["end_s"],
                        cap_item["text"]))
    lines.append("reading order %s idle %.3fs"
                 % (",".join(st["reading_order"]),
                    st["idle_gap_s"]))
    return "\n".join(lines) + "\n"


_COLOURS_RGB = [(95, 209, 201), (150, 190, 255),
                (232, 179, 75), (200, 120, 220),
                (120, 220, 140), (240, 140, 140)]
_COLOURS_HEX = ["#5fd1c9", "#96beff", "#e8b34b",
                "#c878dc", "#78dc8c", "#f08c8c"]


def _hold_frame(req, blk):
    """Frame at a block's midpoint (its hold crop)."""
    index = min(int((blk["start_s"] + blk["end_s"]) / 2
                    * req["fps"]),
                len(req["frames"]) - 1)
    return req["frames"][index]


def textzoom_png_bytes(title, blocks, duration_s,
                       **kwargs):
    """Contact sheet: text rects, crops + timeline."""
    from PIL import Image, ImageDraw
    req = textzoom_compile(title, blocks, duration_s,
                           **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "textzoom %s: %.1fs %d blocks target "
              "%.0fpx zoom max %.2fx effective "
              "%.1f->%.1fpx"
              % (req["title"], st["duration_s"],
                 st["blocks"], st["target_px"],
                 st["applied_zoom_max"],
                 st["effective_before_min_px"],
                 st["effective_after_min_px"]),
              fill=(240, 240, 245))
    sx, sy = 920 / req["width"], 320 / req["height"]
    draw.rectangle([90, 60, 1010, 380], fill=(38, 44, 66),
                   outline=(90, 100, 130))
    for i, blk in enumerate(req["blocks"]):
        colour = _COLOURS_RGB[i % len(_COLOURS_RGB)]
        x0, y0 = 90 + blk["x"] * sx, 60 + blk["y"] * sy
        x1 = 90 + (blk["x"] + blk["w"]) * sx
        y1 = 60 + (blk["y"] + blk["h"]) * sy
        draw.rectangle([x0, y0, x1, y1], outline=colour,
                       width=3)
        draw.text((x0 + 4, y0 + 4),
                  "%s %.0fpx x%.2f" % (blk["id"],
                                        blk["font_px"],
                                        blk["applied_zoom"]),
                  fill=colour)
        cx, cy, cw, ch = _hold_frame(req, blk)["crop"]
        draw.rectangle([90 + cx * sx, 60 + cy * sy,
                        90 + (cx + cw) * sx,
                        60 + (cy + ch) * sy],
                       outline=colour, width=1)
    total = max(st["duration_s"], 1e-9)
    draw.text((90, 410), "timeline",
              fill=(180, 180, 195))
    draw.rectangle([90, 434, 1010, 500], fill=(38, 44, 66),
                   outline=(90, 100, 130))
    for i, blk in enumerate(req["blocks"]):
        x0 = 90 + blk["start_s"] / total * 920
        x1 = 90 + blk["end_s"] / total * 920
        draw.rectangle([x0, 434, x1, 500],
                       fill=_COLOURS_RGB[
                           i % len(_COLOURS_RGB)])
        draw.text((x0 + 4, 442),
                  "%s x%.2f" % (blk["id"],
                                 blk["applied_zoom"]),
                  fill=(20, 20, 28))
    for cap_item in req["captions"]:
        x0 = 90 + cap_item["start_s"] / total * 920
        x1 = 90 + cap_item["end_s"] / total * 920
        draw.rectangle([x0, 514, x1, 534],
                       outline=(150, 190, 255), width=1)
        draw.text((x0 + 3, 518), cap_item["text"][:18],
                  fill=(180, 210, 255))
    lines = [
        "below-threshold %d frames, dwell min %.1fs, "
        "reading %s" % (st["below_threshold_frames"],
                        st["dwell_min_s"],
                        ",".join(st["reading_order"])),
        "captions %.0f%% of timeline, cap %.1fx"
        % (100 * st["caption_coverage"], st["max_zoom"]),
        "rect = text block, thin rect = hold crop",
        "textzoom sha %s" % req["sha256"][:16]]
    y = 556
    for line in lines:
        draw.text((90, y), line, fill=(180, 240, 200))
        y += 22
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def textzoom_svg_text(title, blocks, duration_s,
                      **kwargs):
    """Text rects, hold crops + timeline as SVG."""
    req = textzoom_compile(title, blocks, duration_s,
                           **kwargs)
    st = req["stats"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="420">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>']
    sx, sy = 880 / req["width"], 240 / req["height"]
    parts.append('<rect x="40" y="40" width="880" '
                 'height="240" fill="#262c42"/>')
    for i, blk in enumerate(req["blocks"]):
        colour = _COLOURS_HEX[i % len(_COLOURS_HEX)]
        parts.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" '
            'height="%.1f" fill="none" stroke="%s" '
            'stroke-width="3"/><text x="%.1f" y="%.1f" '
            'fill="%s" font-size="12">%s %.0fpx x%.2f'
            '</text>' % (40 + blk["x"] * sx,
                         40 + blk["y"] * sy,
                         blk["w"] * sx, blk["h"] * sy,
                         colour, 44 + blk["x"] * sx,
                         56 + blk["y"] * sy, colour,
                         blk["id"], blk["font_px"],
                         blk["applied_zoom"]))
    total = max(st["duration_s"], 1e-9)
    parts.append('<rect x="40" y="310" width="880" '
                 'height="50" fill="#262c42"/>')
    for i, blk in enumerate(req["blocks"]):
        x = 40 + blk["start_s"] / total * 880
        w = (blk["end_s"] - blk["start_s"]) / total * 880
        parts.append(
            '<rect x="%.1f" y="310" width="%.1f" '
            'height="50" fill="%s"/><text x="%.1f" '
            'y="334" fill="#14141c" font-size="12">'
            '%s x%.2f</text>'
            % (x, w, _COLOURS_HEX[i % len(_COLOURS_HEX)],
               x + 4, blk["id"], blk["applied_zoom"]))
    parts.append(
        '<text x="40" y="395" fill="#b4b4c3" '
        'font-size="13">textzoom %s: %.1fs, target '
        '%.0fpx, zoom max %.2fx, effective %.1f-&gt;'
        '%.1fpx, below %d, captions %.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["target_px"], st["applied_zoom_max"],
           st["effective_before_min_px"],
           st["effective_after_min_px"],
           st["below_threshold_frames"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "target_px": d.get("target_px", 28.0),
            "max_zoom": d.get("max_zoom", 4.0),
            "ease_s": d.get("ease_s", 0.6),
            "pad_px": d.get("pad_px", 24.0),
            "captions": d.get("captions")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("textzoom-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("textzoom-licence", "error",
            "licence %r is not contract-only (OhMyShot "
            "is GPL-3.0, record-only; contract only, "
            "host outside)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = textzoom_compile(
            d.get("title"), d.get("blocks"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("textzoom-invalid-input", "error", str(exc),
            "declare blocks the compiler can hold",
            "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"blocks": st["blocks"],
                 "frames": st["frames"],
                 "applied_zoom_max":
                     st["applied_zoom_max"],
                 "effective_after_min_px":
                     st["effective_after_min_px"],
                 "below_threshold_frames":
                     st["below_threshold_frames"],
                 "sha256": proof["sha256"]}
        if st["no_blocks"]:
            add("textzoom-no-blocks", "error",
                "no text blocks declared",
                "declare the small-text blocks",
                "tracked")
        if st["duplicate_ids"]:
            add("textzoom-duplicate-id", "error",
                "duplicate block id(s) %s"
                % (st["duplicate_ids"],),
                "one id per block", "tracked")
        if st["outside_blocks"]:
            add("textzoom-block-outside", "error",
                "block(s) %s outside the timeline"
                % (st["outside_blocks"],),
                "keep blocks inside the duration",
                "tracked")
        if st["unreadable"]:
            add("textzoom-unreadable", "error",
                "block(s) %s still below %.0fpx at hold "
                "(min effective %.1fpx, cap %.1fx)"
                % (st["unreadable"], st["target_px"],
                   st["effective_after_min_px"],
                   st["max_zoom"]),
                "raise the cap, split the block, or "
                "enlarge the source text", "legible")
        if st["caption_coverage"] < 0.5:
            add("textzoom-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("textzoom-unlabelled", "warning",
                "unlabelled block(s) %s"
                % (st["unlabelled"],),
                "label every block", "tracked")
        if st["fit_limited"]:
            add("textzoom-fit-limited", "warning",
                "block(s) %s too wide/tall for the crop "
                "at the needed zoom"
                % (st["fit_limited"],),
                "split wide text into narrower blocks",
                "magnified")
        if st["high_zoom"]:
            add("textzoom-high-zoom", "warning",
                "applied zoom over 3.5x: %s"
                % (st["high_zoom"],),
                "check sharpness at high magnification",
                "magnified")
        if st["already_readable"]:
            add("textzoom-already-readable", "warning",
                "block(s) %s already at target px, zoom "
                "unnecessary" % (st["already_readable"],),
                "drop the zoom or lower the target",
                "legible")
        if st["short_dwell"]:
            add("textzoom-short-dwell", "warning",
                "dwell under label reading time: %s"
                % (st["short_dwell"],),
                "hold each block longer", "read")
        if st["order_mismatch"]:
            add("textzoom-reading-order", "warning",
                "%d block(s) out of reading order %s"
                % (st["order_mismatch"],
                   st["reading_order"]),
                "declare blocks in reading order",
                "read")
        if st["outside_frame"]:
            add("textzoom-outside-frame", "warning",
                "block rect(s) %s outside the frame"
                % (st["outside_frame"],),
                "keep text rects inside the frame",
                "tracked")
        if st["centre_clamped"]:
            add("textzoom-centre-clamped", "warning",
                "crop centre clamped for %s"
                % (st["centre_clamped"],),
                "move edge text inward", "magnified")
        if st["fast_captions"]:
            add("textzoom-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["idle_gap_s"] > 0:
            add("textzoom-idle-gap", "warning",
                "%.2fs with no text block"
                % st["idle_gap_s"],
                "cover the timeline or accept idle",
                "magnified")
        if st["overlaps"]:
            add("textzoom-overlap", "warning",
                "block(s) overlapping the previous: %s"
                % (st["overlaps"],),
                "one text block at a time", "tracked")
        if st["out_of_order"]:
            add("textzoom-out-of-order", "warning",
                "%d block(s) out of start order"
                % st["out_of_order"],
                "sort the block list", "tracked")
        if st["duplicate_starts"]:
            add("textzoom-duplicate-start", "warning",
                "%d duplicate block start(s)"
                % st["duplicate_starts"],
                "one block per time", "tracked")
        if complete:
            if rendered != proof:
                add("textzoom-rendered-mismatch", "error",
                    "rendered text zoom differs from "
                    "textzoom_compile output",
                    "ship textzoom_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in TEXTZOOM_STATUSES:
        add("textzoom-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("textzoom-output-failed", "error",
            "textzoom marked failed",
            "recompile the text zoom; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "textzoom", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'textzoom',
        ('board', 'licence', 'title', 'blocks',
         'duration_s'), _compile_kwargs)


def textzoom_plan(d):
    """Plan the text-zoom gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "blocks", "duration_s", "fps", "width", "height",
    "target_px", "max_zoom", "ease_s", "pad_px",
    "captions", "rendered": <textzoom_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("textzoom", _normalise,
                      _evaluate, d)


def textzoom_check(plan):
    """Validate a :func:`textzoom_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("textzoom", "a", _evaluate,
                       textzoom_coverage, plan)


def textzoom_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(textzoom_check,
                        textzoom_text, plan)


def textzoom_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("textzoom", textzoom_check,
                      plan)


def textzoom_coverage():
    """The seven text-zoom guarantees, all enforced,
    plus honest pipeline coverage: this module derives
    required magnification from declared font sizes,
    compiles per-frame zoom/crop/effective-px and
    measures legibility, reading order and dwell
    itself; the OhMyShot recorder host (GPL-3.0,
    record-only, contract only) and any MP4 render
    stay outside."""
    return _gate_coverage(TEXTZOOM_GUARANTEES, [
        ("declared", "covered",
         "board, contract-only licence"),
        ("tracked", "covered", "text blocks declared"),
        ("magnified", "covered",
         "required/capped/fit zoom per frame"),
        ("legible", "covered",
         "effective px before/after, below frames"),
        ("read", "covered", "reading order, dwell"),
        ("captioned", "covered",
         "coverage, reading speed"),
        ("rendered", "covered",
         "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    blocks, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما
    هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "textzoom needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("blocks") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "textzoom needs rendered, or "
                "title+blocks+duration_s")
        bundle["rendered"] = textzoom_compile(
            bundle["title"], bundle["blocks"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = textzoom_report(
        textzoom_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة التكبير العالي للنص الصغير: كتل "
        "نص معلنة بمستطيل وحجم خط يُشتقّ منها "
        "التكبير المطلوب ليبلغ الخط الهدف المقروء "
        "محصورًا بسقف ومحدودًا باتساع الكتلة "
        "والحشوة داخل قصّ مقفل النسبة، وتُجمَّع "
        "لكل إطار قيم التكبير والمركز والقصّ "
        "والحجم الفعّال بتخفيف smoothstep، والوضوح "
        "قبل/بعد وإطارات دون العتبة وترتيب "
        "القراءة وزمن الإبقاء وتغطية التعليقات "
        "تُقاس، وورقة PNG وخريطة SVG وفصول وبيان "
        "قبل الشحن",
        "board{name}, licence, title, blocks, "
        "duration_s, fps?, width?, height?, "
        "target_px?, max_zoom?, ease_s?, pad_px?, "
        "captions?, rendered? | "
        "title+blocks+duration_s, accepted?"),
}
