"""بوابة الباركود اللوني للفيلم (film.moviebarcode).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``moviebarcode`` في القلم الحي (run149):
عينات معلنة بلون متوسط لكل لحظة (معرّف وعنوان
وبداية ونهاية أو مدة ولون hex متوسط ولون غالب
اختياري بوزن) تُجمَّع إلى خط باركود زمني: لكل
عينة RGB وHSL وHSV وإضاءة Rec.709 وعائلة لون
وحرارة دافئ/بارد، وشريط x/عرض متناسب مع المدة،
وفجوات وتداخلات تبليط، ومدرّج لون 12 خانة،
ومتوسطات مرجحة بالمدة للتشبع والإضاءة والقيمة،
وعناقيد عائلات لون بحصة مدة ولون متوسط، وحصص
داكن/ساطع/دافئ، ودلتا انتقالات وقطع مفاجئ
وجريانات تشبع منخفض، وتغطية تعليقات، وتصدير
مسار JSON وCSV. نموذج shreyanbruh/moviesigdb
(PyPI moviesigdb 0.1.0، الرخصة غير موثقة كما
دوّن القلم؛ نمط البيت يبقي المضيف خارجًا) —
عقد فقط، لا مضيف ولا كود منسوخ، ولا يُدّعى أن
ملف مضيف كُتب.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.palette_gate`` يفحص لوحة معلنة،
و``look.palette_lab`` مختبر لوحات؛ لا شيء قبلها
جمّع ألوانًا متوسطة لكل لحظة إلى باركود زمني
بهندسة شريط ومدرّج لون وعناقيد ودلتا انتقالات
مع تغطية تعليقات.

- :func:`moviebarcode_compile` تجميع الباركود.
- :func:`moviebarcode_at` عينة عند لحظة.
- :func:`moviebarcode_track_json_text` مسار JSON.
- :func:`moviebarcode_track_csv_text` مسار CSV.
- :func:`moviebarcode_png_bytes` شريط + قطبي HSV.
- :func:`moviebarcode_svg_text` كتل الشريط SVG.
- :func:`moviebarcode_chapters_text` فصول العينات.
- :func:`moviebarcode_manifest_text` بيان التوقيع.
- البوابة ``moviebarcode_plan/check/report/text/
  coverage`` تحكم على الحزمة {barcode, licence,
  title, samples, duration_s, captions,
  abrupt_delta, low_saturation, strip_width_px,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف moviesigdb (shreyanbruh/moviesigdb،
PyPI moviesigdb 0.1.0، رخصة غير موثقة، عقد فقط
بنمط البيت) وأخذ عينات الإطارات وكتابة ملفات
المضيف يبقون خارجًا؛ البوابة تجمّع وتقيس وتحكم
هنا محليًا.
"""

import colorsys
import csv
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

CAPABILITY = "film.moviebarcode"

MOVIEBARCODE_GUARANTEES = (
    ("declared", "barcode named and licence "
     "contract-only (shreyanbruh/moviesigdb, PyPI "
     "moviesigdb 0.1.0, licence UNVERIFIED, so the "
     "house pattern keeps the host outside, no code "
     "copied, and a claimed non-contract licence "
     "blocks)"),
    ("samples", "every sample declares an id, a "
     "start/end (or start + duration) and an average "
     "hex colour, with an optional dominant hex + "
     "weight; duplicate ids, bad spans, bad weights "
     "and bad colours are measured, never guessed"),
    ("colour", "per-sample RGB, HSL, HSV, Rec.709 "
     "luminance, hue family and warm/cool temperature "
     "are derived deterministically from the declared "
     "average colour"),
    ("barcode", "the barcode strip geometry is "
     "compiled from the timeline: each sample's "
     "strip x/width is proportional to its duration, "
     "and gaps and overlaps in the tiling are "
     "measured"),
    ("signature", "the colour signature is measured: "
     "12-bin hue histogram, duration-weighted "
     "saturation/lightness/value/luminance means, "
     "hue-family clusters with duration share, and "
     "dark/bright shares"),
    ("transitions", "consecutive-sample colour "
     "transitions carry a normalised RGB delta; "
     "abrupt cuts over the declared threshold and "
     "low-saturation runs are measured"),
    ("captioned", "caption coverage and reading speed "
     "are measured; captions under half block; sheet, "
     "SVG, chapters, manifest and track JSON/CSV are "
     "compiled deterministically and hashed"),
)
MOVIEBARCODE_STATUSES = ("completed", "failed")
MOVIEBARCODE_MAX_ITEMS = 65536
MOVIEBARCODE_ABRUPT_DELTA = 0.45
MOVIEBARCODE_LOW_SATURATION = 0.12
MOVIEBARCODE_STRIP_WIDTH = 1000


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


def _check_list(name, value):
    if value is not None and (
            not isinstance(value, (list, tuple))
            or len(value) > MOVIEBARCODE_MAX_ITEMS):
        raise ValueError("%s must be a list" % name)


def _text(item, key):
    return str(item.get(key) or "").strip()


def _dups(values):
    seen = {}
    for value in values:
        if value:
            seen[value] = seen.get(value, 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _union(spans, duration):
    covered, cur = 0.0, None
    for start, end in sorted(spans):
        start, end = max(0.0, start), min(duration, end)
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
    return covered


def _parse_hex(value):
    text = str(value or "").strip().lstrip("#")
    if len(text) != 6:
        return None
    try:
        return tuple(int(text[i:i + 2], 16)
                     for i in (0, 2, 4))
    except ValueError:
        return None


def _family(hue, sat):
    if sat < 0.08:
        return "neutral"
    names = ("red", "orange", "yellow", "green",
             "cyan", "blue", "violet", "magenta")
    return names[int(((hue + 22.5) % 360) // 45)]


def _sample_rows(samples, duration, strip_w):
    rows, bad, bad_colours, outside = [], [], [], []
    for item in samples or []:
        if not isinstance(item, dict):
            raise ValueError("sample must be a dict")
        sid = _text(item, "id")
        start = _num(item.get("start_s",
                              item.get("start", 0)),
                     "sample start_s")
        if item.get("end_s", item.get("end")) is not None:
            end = _num(item.get("end_s",
                                item.get("end")),
                       "sample end_s")
        elif item.get("duration_s",
                      item.get("duration")) is not None:
            end = start + _num(
                item.get("duration_s",
                         item.get("duration")),
                "sample duration_s")
        else:
            raise ValueError(
                "sample needs end_s or duration_s")
        colour_raw = item.get(
            "color", item.get("colour",
                              item.get("average")))
        rgb = _parse_hex(colour_raw)
        dominant_raw = item.get("dominant")
        dominant_rgb = (_parse_hex(dominant_raw)
                        if dominant_raw else None)
        weight = item.get("dominant_weight",
                          item.get("weight"))
        weight_value = (_num(weight, "dominant weight")
                        if weight is not None else None)
        if (not sid or end <= start
                or (weight_value is not None
                    and not (0 <= weight_value <= 1))
                or (weight_value is not None
                    and not dominant_raw)):
            bad.append(sid or "?")
        if rgb is None or (dominant_raw
                           and dominant_rgb is None):
            bad_colours.append(sid or "?")
        if start < 0 or end > duration + 1e-9:
            outside.append(sid or "?")
        span = max(0.0, end - start)
        if rgb is None:
            rgb = (0, 0, 0)
        r, g, b = (c / 255.0 for c in rgb)
        hue_hls, lightness, sat_hls = \
            colorsys.rgb_to_hls(r, g, b)
        hue_hsv, sat_hsv, value = \
            colorsys.rgb_to_hsv(r, g, b)
        hue = round(hue_hls * 360.0, 6)
        luminance = 0.2126 * r + 0.7152 * g + 0.0722 * b
        rows.append({
            "id": sid, "label": _text(item, "label"),
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "duration_s": round(span, 6),
            "color": "#%02X%02X%02X" % rgb,
            "rgb": list(rgb),
            "dominant": ("#%02X%02X%02X" % dominant_rgb
                         if dominant_rgb else None),
            "dominant_weight": (
                round(weight_value, 6)
                if weight_value is not None else None),
            "hue_deg": hue,
            "hsl": [hue, round(sat_hls, 6),
                    round(lightness, 6)],
            "hsv": [round(hue_hsv * 360.0, 6),
                    round(sat_hsv, 6), round(value, 6)],
            "saturation": round(sat_hsv, 6),
            "lightness": round(lightness, 6),
            "value": round(value, 6),
            "luminance": round(luminance, 6),
            "family": _family(hue, sat_hsv),
            "temperature": ("warm" if rgb[0] >= rgb[2]
                            else "cool"),
            "strip_x_px": round(
                strip_w * max(0.0, start) / duration, 6),
            "strip_width_px": round(
                strip_w * span / duration, 6)})
    return rows, bad, bad_colours, outside


def _tiling(rows, duration):
    ordered = sorted(rows, key=lambda r: (
        r["start_s"], r["end_s"], r["id"]))
    gaps, overlaps, covered_end = [], [], 0.0
    for row in ordered:
        if row["start_s"] > covered_end + 1e-9:
            gaps.append([round(covered_end, 6),
                         row["start_s"]])
        elif row["start_s"] < covered_end - 1e-9:
            overlaps.append(row["id"] or "?")
        covered_end = max(covered_end, row["end_s"])
    if ordered and covered_end < duration - 1e-9:
        gaps.append([round(covered_end, 6),
                     round(duration, 6)])
    return ordered, gaps, overlaps


def _signature(rows, total_span):
    histogram = [0.0] * 12
    for row in rows:
        if row["saturation"] >= 0.08:
            histogram[int(row["hue_deg"] // 30) % 12] += \
                row["duration_s"]
    histogram = [round(v / total_span, 6)
                 for v in histogram]
    clusters = {}
    for row in rows:
        slot = clusters.setdefault(
            row["family"],
            {"family": row["family"], "samples": 0,
             "duration_s": 0.0, "_rgb": [0.0, 0.0, 0.0]})
        slot["samples"] += 1
        slot["duration_s"] += row["duration_s"]
        for i in range(3):
            slot["_rgb"][i] += (row["rgb"][i]
                                * row["duration_s"])
    cluster_rows = []
    for slot in sorted(clusters.values(), key=lambda s: (
            -s["duration_s"], s["family"])):
        span = slot["duration_s"] or 1.0
        mean_rgb = tuple(int(round(v / span))
                         for v in slot.pop("_rgb"))
        slot["duration_s"] = round(slot["duration_s"], 6)
        slot["share"] = round(slot["duration_s"]
                              / total_span, 6)
        slot["mean_color"] = "#%02X%02X%02X" % mean_rgb
        cluster_rows.append(slot)
    return histogram, cluster_rows


def _transitions(ordered, abrupt, low_sat, duration):
    transitions, abrupt_cuts = [], []
    for prev, nxt in zip(ordered, ordered[1:]):
        delta = (sum((a - b) ** 2 for a, b in
                     zip(prev["rgb"], nxt["rgb"]))
                 ** 0.5) / 255.0
        is_abrupt = delta > abrupt
        transitions.append({
            "from": prev["id"], "to": nxt["id"],
            "at_s": nxt["start_s"],
            "delta": round(delta, 6),
            "abrupt": is_abrupt})
        if is_abrupt:
            abrupt_cuts.append(
                "%s->%s" % (prev["id"], nxt["id"]))
    low_runs, run = [], []
    for row in ordered + [None]:
        if row is not None \
                and row["saturation"] < low_sat:
            run.append(row)
        else:
            if len(run) >= 2 or (
                    run and sum(r["duration_s"]
                                for r in run)
                    >= 0.25 * duration):
                low_runs.append([r["id"] for r in run])
            run = []
    return transitions, abrupt_cuts, low_runs


def _caption_rows(captions, duration, outside):
    rows, spans, fast = [], [], []
    for item in captions or []:
        if not isinstance(item, dict):
            raise ValueError("caption must be a dict")
        start = _num(item.get("start_s"),
                     "caption start_s")
        end = _num(item.get("end_s"), "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = _text(item, "text")
        if start < 0 or end > duration + 1e-9:
            outside.append(text[:24] or "?")
        wps = len(text.split()) / (end - start)
        rows.append({"start_s": round(start, 6),
                     "end_s": round(end, 6), "text": text,
                     "words_per_s": round(wps, 6)})
        spans.append((start, end))
        if wps > 4.0:
            fast.append(text[:24])
    return rows, _union(spans, duration), fast


def moviebarcode_compile(
        title, samples, duration_s, captions=None,
        abrupt_delta=MOVIEBARCODE_ABRUPT_DELTA,
        low_saturation=MOVIEBARCODE_LOW_SATURATION,
        strip_width_px=MOVIEBARCODE_STRIP_WIDTH):
    """Compile a declared movie-barcode contract.

    Structural problems raise; contract violations are
    measured in stats."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("moviebarcode title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    abrupt = _num(abrupt_delta, "abrupt_delta")
    if not (0 < abrupt <= 2):
        raise ValueError("abrupt_delta must be in (0, 2]")
    low_sat = _num(low_saturation, "low_saturation")
    if not (0 <= low_sat <= 1):
        raise ValueError("low_saturation must be 0..1")
    strip_w = _num(strip_width_px, "strip_width_px")
    if strip_w != int(strip_w) or strip_w < 10:
        raise ValueError("strip_width_px must be >= 10")
    strip_w = int(strip_w)
    _check_list("samples", samples)
    _check_list("captions", captions)

    rows, bad, bad_colours, outside = _sample_rows(
        samples, duration, strip_w)
    ordered, gaps, overlaps = _tiling(rows, duration)
    tiling = _union([(r["start_s"], r["end_s"])
                     for r in rows], duration)
    total_span = sum(r["duration_s"] for r in rows) or 1.0

    def wmean(key):
        return round(sum(r[key] * r["duration_s"]
                         for r in rows) / total_span, 6) \
            if rows else 0.0

    histogram, cluster_rows = _signature(rows, total_span)
    transitions, abrupt_cuts, low_runs = _transitions(
        ordered, abrupt, low_sat, duration)
    dark = sum(r["duration_s"] for r in rows
               if r["luminance"] < 0.18)
    bright = sum(r["duration_s"] for r in rows
                 if r["luminance"] > 0.75)
    warm = sum(r["duration_s"] for r in rows
               if r["temperature"] == "warm")
    caption_rows, cap_covered, fast = _caption_rows(
        captions, duration, outside)
    labels = {}
    for row in rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "abrupt_delta": round(abrupt, 6),
        "low_saturation": round(low_sat, 6),
        "strip_width_px": strip_w,
        "samples": rows,
        "transitions": transitions,
        "clusters": cluster_rows,
        "captions": caption_rows,
        "stats": {
            "samples": len(rows),
            "tiling_coverage": round(
                tiling / duration, 6),
            "gaps": gaps,
            "overlaps": sorted(set(overlaps)),
            "hue_histogram": histogram,
            "mean_saturation": wmean("saturation"),
            "mean_lightness": wmean("lightness"),
            "mean_value": wmean("value"),
            "mean_luminance": wmean("luminance"),
            "dark_share": round(dark / total_span, 6)
            if rows else 0.0,
            "bright_share": round(bright / total_span, 6)
            if rows else 0.0,
            "warm_share": round(warm / total_span, 6)
            if rows else 0.0,
            "abrupt_cuts": abrupt_cuts,
            "max_delta": max(
                (t["delta"] for t in transitions),
                default=0.0),
            "low_saturation_runs": low_runs,
            "bad_samples": sorted(set(bad)),
            "bad_colours": sorted(set(bad_colours)),
            "duplicate_samples": _dups(
                [r["id"] for r in rows]),
            "timeline_outside": sorted(set(outside)),
            "unlabelled": [r["id"] for r in rows
                           if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": round(
                cap_covered / duration, 6),
            "fast_captions": fast,
            "no_samples": not rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def moviebarcode_at(title, samples, duration_s, time_s,
                    **kwargs):
    """Sample under one time; out-of-range refused,
    a tiling gap reports no sample."""
    req = moviebarcode_compile(title, samples,
                               duration_s, **kwargs)
    when = _num(time_s, "time")
    if when < 0 or when > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (when, req["duration_s"]))
    hit = None
    for row in req["samples"]:
        if row["start_s"] <= when < row["end_s"] or (
                when == req["duration_s"]
                and row["end_s"] == req["duration_s"]):
            hit = row
            break
    return {"t": round(when, 6),
            "sample": dict(hit) if hit else None}


def moviebarcode_track_json_text(title, samples,
                                 duration_s, **kwargs):
    """Exportable barcode track as JSON text."""
    req = moviebarcode_compile(title, samples,
                               duration_s, **kwargs)
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "strip_width_px": req["strip_width_px"],
               "samples": req["stats"]["samples"],
               "mean_saturation":
                   req["stats"]["mean_saturation"],
               "abrupt_cuts":
                   req["stats"]["abrupt_cuts"],
               "sha256": req["sha256"],
               "track": req["samples"],
               "transitions": req["transitions"],
               "clusters": req["clusters"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def moviebarcode_track_csv_text(title, samples,
                                duration_s, **kwargs):
    """Per-sample barcode rows as CSV text."""
    payload = json.loads(moviebarcode_track_json_text(
        title, samples, duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["id", "label", "start_s", "end_s",
                     "color", "dominant", "hue_deg",
                     "saturation", "lightness",
                     "luminance", "family",
                     "temperature", "strip_x_px",
                     "strip_width_px"])
    for row in payload["track"]:
        writer.writerow(
            [row["id"], row["label"], row["start_s"],
             row["end_s"], row["color"],
             row["dominant"] or "", row["hue_deg"],
             row["saturation"], row["lightness"],
             row["luminance"], row["family"],
             row["temperature"], row["strip_x_px"],
             row["strip_width_px"]])
    return buffer.getvalue()


def moviebarcode_chapters_text(title, samples,
                               duration_s, **kwargs):
    """One chapter line per sample + signature line."""
    req = moviebarcode_compile(title, samples,
                               duration_s, **kwargs)
    rows = []
    for row in req["samples"]:
        rows.append(
            "sample %s %.2f-%.2f %s hue %.0f sat %.2f "
            "lum %.2f %s %s %s"
            % (row["id"], row["start_s"], row["end_s"],
               row["color"], row["hue_deg"],
               row["saturation"], row["luminance"],
               row["family"], row["temperature"],
               row["label"]))
    st = req["stats"]
    rows.append("samples %d tiling %.0f%% mean-sat %.2f "
                "mean-lum %.2f abrupt %s dark %.0f%% "
                "bright %.0f%%"
                % (st["samples"],
                   100 * st["tiling_coverage"],
                   st["mean_saturation"],
                   st["mean_luminance"],
                   st["abrupt_cuts"] or "none",
                   100 * st["dark_share"],
                   100 * st["bright_share"]))
    return "\n".join(rows) + "\n"


def moviebarcode_manifest_text(title, samples,
                               duration_s, **kwargs):
    """Movie-barcode manifest with signature counts."""
    req = moviebarcode_compile(title, samples,
                               duration_s, **kwargs)
    st = req["stats"]
    rows = ["# moviebarcode %s %.3fs %d samples "
            "tiling %.0f%% mean-sat %.2f mean-light %.2f "
            "abrupt %d captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["samples"],
               100 * st["tiling_coverage"],
               st["mean_saturation"],
               st["mean_lightness"],
               len(st["abrupt_cuts"]),
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["samples"]:
        rows.append(
            "sample %s %.2f-%.2f %s dominant %s "
            "strip %.0f+%.0fpx %s"
            % (row["id"], row["start_s"], row["end_s"],
               row["color"], row["dominant"] or "none",
               row["strip_x_px"], row["strip_width_px"],
               row["label"]))
    for slot in req["clusters"]:
        rows.append(
            "cluster %s share %.0f%% mean %s samples %d"
            % (slot["family"], 100 * slot["share"],
               slot["mean_color"], slot["samples"]))
    rows.append(
        "bad %s bad-colours %s gaps %s overlaps %s"
        % (st["bad_samples"] or "none",
           st["bad_colours"] or "none",
           st["gaps"] or "none",
           st["overlaps"] or "none"))
    return "\n".join(rows) + "\n"


def moviebarcode_png_bytes(title, samples, duration_s,
                           **kwargs):
    """Barcode strip + HSV polar + hue histogram."""
    from PIL import Image, ImageDraw
    req = moviebarcode_compile(title, samples,
                               duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "moviebarcode %s: %d samples tiling %.0f%% "
              "mean-sat %.2f mean-lum %.2f abrupt %d"
              % (req["title"], st["samples"],
                 100 * st["tiling_coverage"],
                 st["mean_saturation"],
                 st["mean_luminance"],
                 len(st["abrupt_cuts"])),
              fill=(240, 240, 245))
    x0, x1 = 50, 1050
    for row in req["samples"]:
        sx = x0 + int((x1 - x0) * row["strip_x_px"]
                      / req["strip_width_px"])
        sw = max(2, int((x1 - x0) * row["strip_width_px"]
                        / req["strip_width_px"]))
        draw.rectangle([sx, 60, sx + sw, 210],
                       fill=tuple(row["rgb"]))
        if sw > 44:
            draw.text((sx + 4, 216),
                      "%s %s" % (row["id"], row["color"]),
                      fill=(200, 200, 215))
            draw.text((sx + 4, 234), row["label"][:18],
                      fill=(160, 160, 175))
    draw.rectangle([x0, 60, x1, 210],
                   outline=(240, 240, 245), width=1)
    cx, cy, radius = 260, 400, 110
    draw.ellipse([cx - radius, cy - radius,
                  cx + radius, cy + radius],
                 outline=(200, 200, 215), width=1)
    draw.text((cx - radius, cy - radius - 22),
              "HSV polar (hue/saturation)",
              fill=(200, 200, 215))
    for row in req["samples"]:
        angle = math.radians(row["hue_deg"] - 90)
        dist = radius * row["saturation"]
        px = cx + int(dist * math.cos(angle))
        py = cy + int(dist * math.sin(angle))
        draw.ellipse([px - 7, py - 7, px + 7, py + 7],
                     fill=tuple(row["rgb"]),
                     outline=(240, 240, 245))
    hx, hy = 520, 510
    draw.text((hx, 268), "hue histogram (12 bins)",
              fill=(200, 200, 215))
    peak = max(st["hue_histogram"] + [0.001])
    for index, share in enumerate(st["hue_histogram"]):
        bx = hx + index * 42
        bh = int(200 * share / peak)
        draw.rectangle([bx, hy - bh, bx + 34, hy],
                       fill=(242, 194, 48))
        draw.text((bx, hy + 6), str(index * 30),
                  fill=(160, 160, 175))
    notes = [
        "clusters %s dark %.0f%% bright %.0f%% "
        "warm %.0f%% captions %.0f%%"
        % (", ".join("%s %.0f%%" % (c["family"],
                                     100 * c["share"])
                     for c in req["clusters"]) or "none",
           100 * st["dark_share"],
           100 * st["bright_share"],
           100 * st["warm_share"],
           100 * st["caption_coverage"]),
        "moviebarcode sha %s" % req["sha256"][:16]]
    y = 524
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def moviebarcode_svg_text(title, samples, duration_s,
                          **kwargs):
    """Barcode strip blocks as SVG."""
    req = moviebarcode_compile(title, samples,
                               duration_s, **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="320">',
           '<rect width="1100" height="320" '
           'fill="#181820"/>']
    for row in req["samples"]:
        sx = 50 + int(1000 * row["strip_x_px"]
                      / req["strip_width_px"])
        sw = max(2, int(1000 * row["strip_width_px"]
                        / req["strip_width_px"]))
        out.append(
            '<rect id="sample-%s" x="%d" y="60" '
            'width="%d" height="150" fill="%s"/>'
            % (row["id"], sx, sw, row["color"]))
        out.append(
            '<text x="%d" y="232" fill="#f0f0f5" '
            'font-size="12">%s %s</text>'
            % (sx + 4, row["id"], row["label"][:18]))
    out.append(
        '<text x="30" y="292" fill="#b4f0c8" '
        'font-size="13">moviebarcode %s: %d samples, '
        'tiling %.0f%%, mean saturation %.2f, '
        'abrupt %d</text>'
        % (req["title"], req["stats"]["samples"],
           100 * req["stats"]["tiling_coverage"],
           req["stats"]["mean_saturation"],
           len(req["stats"]["abrupt_cuts"])))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "abrupt_delta": d.get(
                "abrupt_delta",
                MOVIEBARCODE_ABRUPT_DELTA),
            "low_saturation": d.get(
                "low_saturation",
                MOVIEBARCODE_LOW_SATURATION),
            "strip_width_px": d.get(
                "strip_width_px",
                MOVIEBARCODE_STRIP_WIDTH)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    barcode = d.get("barcode") if isinstance(d, dict) \
        else None
    if not isinstance(barcode, dict) \
            or not str(barcode.get("name") or "").strip():
        add("moviebarcode-barcode-undeclared", "error",
            "barcode name not declared",
            "declare barcode {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("moviebarcode-licence", "error",
            "licence %r is not contract-only "
            "(shreyanbruh/moviesigdb, PyPI moviesigdb "
            "0.1.0, licence UNVERIFIED; house pattern "
            "keeps the host outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = moviebarcode_compile(
            d.get("title"), d.get("samples"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("moviebarcode-invalid-input", "error",
            str(exc),
            "declare samples the compiler can hold",
            "samples")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"samples": st["samples"],
                 "tiling_coverage": st["tiling_coverage"],
                 "mean_saturation": st["mean_saturation"],
                 "abrupt_cuts": len(st["abrupt_cuts"]),
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_samples"], "moviebarcode-empty",
             "error", "no samples declared",
             "declare per-moment samples", "samples"),
            (st["duplicate_samples"],
             "moviebarcode-duplicate-id", "error",
             "duplicate sample %s"
             % (st["duplicate_samples"],),
             "one id per sample", "samples"),
            (st["bad_samples"], "moviebarcode-bad-sample",
             "error", "bad sample(s) %s"
             % (st["bad_samples"],),
             "id, start<end, dominant weight 0..1",
             "samples"),
            (st["bad_colours"], "moviebarcode-bad-color",
             "error", "bad hex colour(s) %s"
             % (st["bad_colours"],),
             "average/dominant as #RRGGBB", "colour"),
            (st["timeline_outside"],
             "moviebarcode-timeline-outside", "error",
             "sample/caption outside the %.3fs "
             "piece: %s" % (proof["duration_s"],
                            st["timeline_outside"][:8]),
             "keep samples inside the duration",
             "captioned"),
            (st["caption_coverage"] < 0.5,
             "moviebarcode-caption-coverage", "error",
             "captions cover only %.0f%% of the "
             "timeline"
             % (100 * st["caption_coverage"]),
             "caption at least half the timeline",
             "captioned"),
            (st["unlabelled"], "moviebarcode-unlabelled",
             "warning", "unlabelled id(s) %s"
             % (st["unlabelled"],),
             "label every sample", "samples"),
            (st["gaps"], "moviebarcode-gap", "warning",
             "barcode gap(s) %s" % (st["gaps"],),
             "tile the whole timeline", "barcode"),
            (st["overlaps"], "moviebarcode-overlap",
             "warning", "sample overlap(s) %s"
             % (st["overlaps"],),
             "one sample per moment", "barcode"),
            (st["abrupt_cuts"],
             "moviebarcode-abrupt-transition", "warning",
             "abrupt colour cut(s) %s max delta %.2f"
             % (st["abrupt_cuts"], st["max_delta"]),
             "grade or accept the hard cut",
             "transitions"),
            (st["low_saturation_runs"],
             "moviebarcode-low-saturation-run",
             "warning", "low-saturation run(s) %s"
             % (st["low_saturation_runs"],),
             "check the muted stretch is intended",
             "transitions"),
            (st["duplicate_labels"],
             "moviebarcode-duplicate-label", "warning",
             "label(s) shared: %s"
             % (st["duplicate_labels"],),
             "one label per sample", "samples"),
            (st["fast_captions"],
             "moviebarcode-fast-caption", "warning",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "captioned"),
        ]
        for flag, code, severity, message, hint, guarantee \
                in checks:
            if flag:
                add(code, severity, message, hint, guarantee)
        if complete:
            if rendered != proof:
                add("moviebarcode-rendered-mismatch",
                    "error",
                    "rendered moviebarcode compile "
                    "differs from moviebarcode_compile "
                    "output",
                    "ship moviebarcode_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in MOVIEBARCODE_STATUSES:
        add("moviebarcode-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("moviebarcode-output-failed", "error",
            "moviebarcode marked failed",
            "recompile the barcode; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "moviebarcode", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "moviebarcode",
        ("barcode", "licence", "title", "samples",
         "duration_s"),
        _compile_kwargs)


def moviebarcode_plan(d):
    """Plan the moviebarcode gate. ``d`` is
    {"barcode": {"name"}, "licence": "contract-only",
    "title", "samples", "duration_s", "captions",
    "abrupt_delta", "low_saturation",
    "strip_width_px", "rendered":
    <moviebarcode_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("moviebarcode", _normalise,
                      _evaluate, d)


def moviebarcode_check(plan):
    """Validate a :func:`moviebarcode_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("moviebarcode", "a", _evaluate,
                       moviebarcode_coverage, plan)


def moviebarcode_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(moviebarcode_check,
                        moviebarcode_text, plan)


def moviebarcode_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("moviebarcode",
                      moviebarcode_check, plan)


def moviebarcode_coverage():
    """The seven moviebarcode guarantees, all
    enforced, plus honest pipeline coverage: this
    module compiles the declared barcode itself
    (per-sample HSL/HSV/luminance/temperature, strip
    geometry, hue histogram, hue-family clusters,
    transition deltas, dark/bright shares, track
    JSON/CSV, caption coverage); the moviesigdb host
    (shreyanbruh/moviesigdb, PyPI moviesigdb 0.1.0,
    licence UNVERIFIED, contract only by house
    pattern), frame sampling and host file write
    stay outside."""
    return _gate_coverage(
        MOVIEBARCODE_GUARANTEES, [
            ("declared", "covered",
             "barcode, contract-only licence"),
            ("samples", "covered",
             "ids, spans, dominant weight measured"),
            ("colour", "covered",
             "HSL/HSV, luminance, family, temperature"),
            ("barcode", "covered",
             "strip geometry, gaps, overlaps"),
            ("signature", "covered",
             "hue histogram, weighted means, clusters"),
            ("transitions", "covered",
             "deltas, abrupt cuts, low-sat runs"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {barcode, licence, title,
    samples, duration_s} فيُجمَّع هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "moviebarcode needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("samples") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "moviebarcode needs rendered, or "
                "title+samples+duration_s")
        bundle["rendered"] = moviebarcode_compile(
            bundle["title"], bundle["samples"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = moviebarcode_report(moviebarcode_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة الباركود اللوني للفيلم: عينات معلنة "
        "بلون متوسط لكل لحظة ولون غالب بوزن تُجمَّع "
        "إلى شريط باركود متناسب مع المدة مع RGB "
        "وHSL وHSV وإضاءة Rec.709 وعائلة لون وحرارة "
        "ومدرّج لون 12 خانة ومتوسطات مرجحة بالمدة "
        "وعناقيد عائلات وحصص داكن/ساطع/دافئ ودلتا "
        "انتقالات وقطع مفاجئ وجريانات تشبع منخفض "
        "ومسار JSON وCSV، والمكرر والسيئ وخارج "
        "الخط يحظرون، وشريط PNG بقطبي HSV ومخطط "
        "SVG وفصول وبيان قبل الشحن (moviebarcode "
        "colour barcode samples average dominant hue "
        "histogram clusters transitions strip "
        "signature tiling)",
        "barcode{name}, licence, title, samples, "
        "duration_s, captions?, abrupt_delta?, "
        "low_saturation?, strip_width_px?, rendered? | "
        "title+samples+duration_s, accepted?"),
}
