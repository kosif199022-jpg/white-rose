"""بوابة غرفة الفولي (film.foleychamber).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``foleychamber`` في القلم الحي (run142):
مصادر صوت معلنة بنوع وكسب أساسي، وغرفة بعرض
وعمق وصدى وباب ومستمع متمركز على الجدار
القريب، وإشارات بإطارات مفتاحية موقّتة (موضع
وفتحة باب وكسب) تُستكمل خطيًا وتُقاس مسارًا
وسرعة، وكسب مسافة وبان ستيريو متساوي القدرة
ولمعان من فتحة الباب ونبضات صدى من التباعد
والاضمحلال المعلنين، وذروة مكس لكل إطار مع
فحص قصّ، ومسار مكس قابل للتصدير JSON وCSV،
وتغطية تعليقات. نموذج foley-seance مدروس منها
(josepha-mayo/foley-seance رخصة غير موثقة كما
دوّن القلم؛ المضيف نفسه غير مضمّن) — عقد فقط،
لا مضيف ولا كود منسوخ، ولا يُدّعى أن محرك صوت
حقيقي نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): بوابات الترجمة والدبلجة توقّت إشارات
نصية، و``film.audiofeat`` يقيس صوتًا موجودًا؛
لا شيء قبلها جمّع مصدر صوت معلنًا يتحرك في
غرفة بباب وصدى إلى بان ستيريو وكسب مسافة
ولمعان ونبضات صدى لكل إطار مع فحص قصّ.

- :func:`foleychamber_compile` تجميع الغرفة.
- :func:`foleychamber_at` الإشارات النشطة عند زمن.
- :func:`foleychamber_track_json_text` مسار JSON.
- :func:`foleychamber_track_csv_text` مسار CSV.
- :func:`foleychamber_png_bytes` ورقة غرفة PNG.
- :func:`foleychamber_svg_text` مخطط غرفة SVG.
- :func:`foleychamber_chapters_text` فصول الإشارات.
- :func:`foleychamber_manifest_text` بيان التجميع.
- البوابة ``foleychamber_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, sources, cues, duration_s, fps, chamber,
  captions, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف foley-seance (رخصة غير موثقة،
عقد فقط) وتصيير الصوت وكتابة ملفات المضيف
يبقون خارجًا؛ البوابة تجمّع وتقيس وتحكم هنا
محليًا.
"""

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

CAPABILITY = "film.foleychamber"

FOLEYCHAMBER_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(josepha-mayo/foley-seance licence unverified; "
     "host stays outside, no code copied)"),
    ("sources", "every foley source declares an id, a "
     "kind and a base gain; cues name only declared "
     "sources, never guessed sounds"),
    ("chamber", "the chamber declares width, depth, "
     "echo spacing/decay and a door position; the "
     "listener sits centred on the near wall and "
     "every cue position is checked inside it"),
    ("movement", "each cue declares timed keyframes "
     "(x, y, door opening, gain); position, door and "
     "gain interpolate linearly and path length and "
     "max speed are measured"),
    ("stereo", "distance gain and equal-power stereo "
     "pan derive from the interpolated position; "
     "door opening sets brightness and echo taps "
     "derive from the declared spacing and decay"),
    ("mix", "overlapping cues sum per frame; the "
     "estimated peak including echo taps is measured "
     "and clipping blocks; the per-frame mix track "
     "exports as JSON text and CSV text"),
    ("captioned", "caption coverage and reading speed "
     "are measured; captions under half block; sheet, "
     "SVG, chapters and manifest are compiled "
     "deterministically and hashed"),
)
FOLEYCHAMBER_STATUSES = ("completed", "failed")
FOLEYCHAMBER_MAX_ITEMS = 65536
FOLEYCHAMBER_GAIN_RANGE = (0.0, 1.5)
FOLEYCHAMBER_FAST_WARN = 2.0
FOLEYCHAMBER_PAN_WARN = 0.85
FOLEYCHAMBER_QUIET_WARN = 0.05
FOLEYCHAMBER_ECHO_TAPS = 3

_PALETTE_RGB = [(242, 194, 48), (120, 220, 160),
                (240, 130, 160), (130, 180, 250)]
_PALETTE_HEX = ["#f2c230", "#78dca0", "#f082a0",
                "#82b4fa"]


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
            or len(value) > FOLEYCHAMBER_MAX_ITEMS):
        raise ValueError("%s must be a list" % name)


def _duplicates(rows):
    seen = {}
    for row in rows:
        seen[row["id"]] = seen.get(row["id"], 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def _by_id(rows):
    out = {}
    for row in rows:
        out.setdefault(row["id"], row)
    return out


def _chamber(chamber):
    chamber = chamber or {}
    if not isinstance(chamber, dict):
        raise ValueError("chamber must be a dict")
    width = _num(chamber.get("width_m", 6.0),
                 "chamber width_m")
    depth = _num(chamber.get("depth_m", 8.0),
                 "chamber depth_m")
    echo_s = _num(chamber.get("echo_s", 0.18),
                  "chamber echo_s")
    echo_decay = _num(chamber.get("echo_decay", 0.45),
                      "chamber echo_decay")
    door_x = _num(chamber.get("door_x", width / 2.0),
                  "chamber door_x")
    bad = []
    if width <= 0 or depth <= 0:
        bad.append("size")
    if echo_s <= 0 or not (0.0 <= echo_decay < 1.0):
        bad.append("echo")
    if not (0.0 <= door_x <= max(width, 0.0)):
        bad.append("door")
    safe_w = width if width > 0 else 6.0
    safe_d = depth if depth > 0 else 8.0
    return {
        "width_m": width, "depth_m": depth,
        "echo_s": echo_s, "echo_decay": echo_decay,
        "door_x": door_x, "safe_w": safe_w,
        "safe_d": safe_d,
        "listener": [round(safe_w / 2.0, 6), 0.0],
        "bad": bad}


def _source_rows(sources):
    rows, bad = [], []
    for item in sources or []:
        if not isinstance(item, dict):
            raise ValueError("source must be a dict")
        sid = str(item.get("id") or "").strip()
        kind = str(item.get("kind") or "").strip()
        gain = _num(item.get("gain", 0.8), "source gain")
        if not sid or not kind or not (
                FOLEYCHAMBER_GAIN_RANGE[0] < gain
                <= FOLEYCHAMBER_GAIN_RANGE[1]):
            bad.append(sid or "?")
        rows.append({
            "id": sid,
            "label": str(item.get("label") or "").strip(),
            "kind": kind, "gain": round(gain, 6)})
    return rows, bad


def _interp(keys, local):
    """Linear interpolation of x/y/door/gain between
    timed keyframes, clamped at the ends."""
    if local <= keys[0]["t"]:
        return keys[0]
    if local >= keys[-1]["t"]:
        return keys[-1]
    for i in range(1, len(keys)):
        if local <= keys[i]["t"]:
            span = keys[i]["t"] - keys[i - 1]["t"]
            frac = (local - keys[i - 1]["t"]) / span \
                if span else 0.0
            return {
                "t": local,
                "x": keys[i - 1]["x"] + frac * (
                    keys[i]["x"] - keys[i - 1]["x"]),
                "y": keys[i - 1]["y"] + frac * (
                    keys[i]["y"] - keys[i - 1]["y"]),
                "door": keys[i - 1]["door"] + frac * (
                    keys[i]["door"] - keys[i - 1]["door"]),
                "gain": keys[i - 1]["gain"] + frac * (
                    keys[i]["gain"] - keys[i - 1]["gain"])}
    return keys[-1]


def _sample(chamber, source_gain, key):
    """Stereo/distance/echo measurement of one
    interpolated cue position."""
    listener = chamber["listener"]
    dx = key["x"] - listener[0]
    dy = key["y"] - listener[1]
    dist = math.hypot(dx, dy)
    pan = max(-1.0, min(1.0, dx / max(
        chamber["safe_w"] / 2.0, 0.001)))
    angle = (pan + 1.0) * math.pi / 4.0
    dist_gain = 1.0 / (1.0 + 0.35 * dist)
    door_factor = 0.35 + 0.65 * max(
        0.0, min(1.0, key["door"]))
    level = (source_gain * key["gain"] * dist_gain
             * door_factor)
    echo_decay = chamber["echo_decay"]
    echo_gain = sum(
        (echo_decay ** k) * (1.0 - 0.5 * max(
            0.0, min(1.0, key["door"])))
        for k in range(1, FOLEYCHAMBER_ECHO_TAPS + 1)) \
        if 0.0 <= echo_decay < 1.0 else 0.0
    return {
        "x": round(key["x"], 6),
        "y": round(key["y"], 6),
        "door": round(key["door"], 6),
        "distance_m": round(dist, 6),
        "pan": round(pan, 6),
        "left": round(level * math.cos(angle), 6),
        "right": round(level * math.sin(angle), 6),
        "level": round(level, 6),
        "brightness": round(door_factor, 6),
        "echo_gain": round(echo_gain, 6),
        "peak": round(level * (1.0 + echo_gain), 6)}


def _cue_rows(cues, sources_by_id, chamber, duration,
              fps, issues):
    rows = []
    for item in cues or []:
        if not isinstance(item, dict):
            raise ValueError("cue must be a dict")
        cid = str(item.get("id") or "").strip()
        source = str(item.get("source") or "").strip()
        start = _num(item.get("start_s", 0.0),
                     "cue start_s")
        span = _num(item.get("duration_s"),
                    "cue duration_s")
        end = start + span
        if source not in sources_by_id:
            issues["unknown_sources"].append(
                "%s:%s" % (cid or "?", source or "?"))
        if not cid or span <= 0 or start < 0:
            issues["invalid_cues"].append(cid or "?")
        if start < 0 or end > duration + 1e-9:
            issues["timeline_outside"].append(cid or "?")
        raw_keys = item.get("keyframes") or []
        if not isinstance(raw_keys, (list, tuple)):
            raise ValueError("keyframes must be a list")
        keys, prev_t = [], None
        for raw in raw_keys:
            if not isinstance(raw, dict):
                raise ValueError("keyframe must be a dict")
            key = {
                "t": _num(raw.get("t"), "keyframe t"),
                "x": _num(raw.get("x"), "keyframe x"),
                "y": _num(raw.get("y"), "keyframe y"),
                "door": _num(raw.get("door", 1.0),
                             "keyframe door"),
                "gain": _num(raw.get("gain", 1.0),
                             "keyframe gain")}
            if prev_t is not None and key["t"] <= prev_t:
                issues["bad_keyframes"].append(cid or "?")
            if key["t"] < 0 or key["t"] > span + 1e-9:
                issues["bad_keyframes"].append(cid or "?")
            if not (0.0 <= key["door"] <= 1.0) or not (
                    0.0 <= key["gain"]
                    <= FOLEYCHAMBER_GAIN_RANGE[1]):
                issues["bad_keyframes"].append(cid or "?")
            if not (0.0 <= key["x"]
                    <= chamber["safe_w"]) or not (
                    0.0 <= key["y"] <= chamber["safe_d"]):
                issues["out_of_chamber"].append(
                    cid or "?")
            prev_t = key["t"]
            keys.append({k: round(v, 6)
                         for k, v in key.items()})
        if not keys:
            issues["bad_keyframes"].append(cid or "?")
            keys = [{"t": 0.0,
                     "x": chamber["listener"][0],
                     "y": chamber["safe_d"] / 2.0,
                     "door": 1.0, "gain": 1.0}]
        path, max_speed = 0.0, 0.0
        for i in range(1, len(keys)):
            seg = math.hypot(
                keys[i]["x"] - keys[i - 1]["x"],
                keys[i]["y"] - keys[i - 1]["y"])
            path += seg
            dt = keys[i]["t"] - keys[i - 1]["t"]
            if dt > 0:
                max_speed = max(max_speed, seg / dt)
        source_gain = sources_by_id.get(
            source, {"gain": 0.0})["gain"]
        steps = max(1, int(round(span * fps))) \
            if span > 0 else 1
        samples = []
        for index in range(steps + 1):
            local = span * index / steps \
                if span > 0 else 0.0
            hit = _sample(chamber, source_gain,
                          _interp(keys, local))
            hit["t"] = round(start + local, 6)
            samples.append(hit)
        peak = max((s["peak"] for s in samples),
                   default=0.0)
        issues["max_peak"] = max(issues["max_peak"],
                                 peak)
        if peak > 1.0:
            issues["clipping"].append(cid or "?")
        if max_speed > FOLEYCHAMBER_FAST_WARN:
            issues["fast_move"].append(cid or "?")
        if any(abs(s["pan"]) > FOLEYCHAMBER_PAN_WARN
               for s in samples):
            issues["hard_pan"].append(cid or "?")
        if samples and max(s["level"] for s in samples) \
                < FOLEYCHAMBER_QUIET_WARN:
            issues["quiet"].append(cid or "?")
        if max(k["door"] for k in keys) < 0.1:
            issues["muffled"].append(cid or "?")
        tail = end + FOLEYCHAMBER_ECHO_TAPS * max(
            chamber["echo_s"], 0.0)
        if tail > duration + 1e-9:
            issues["echo_tail"].append(cid or "?")
        rows.append({
            "id": cid,
            "label": str(item.get("label") or "").strip(),
            "source": source,
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "duration_s": round(span, 6),
            "start_frame": int(round(start * fps)),
            "end_frame": int(round(end * fps)),
            "frames": int(round(span * fps))
            if span > 0 else 0,
            "keyframes": keys,
            "path_m": round(path, 6),
            "max_speed": round(max_speed, 6),
            "pan_range": [
                round(min(s["pan"] for s in samples), 6),
                round(max(s["pan"] for s in samples), 6)],
            "min_distance_m": round(min(
                s["distance_m"] for s in samples), 6),
            "max_level": round(max(
                s["level"] for s in samples), 6),
            "peak": round(peak, 6),
            "echo_taps": [{
                "delay_s": round(
                    k * chamber["echo_s"], 6),
                "gain": round(
                    chamber["echo_decay"] ** k, 6)}
                for k in range(
                    1, FOLEYCHAMBER_ECHO_TAPS + 1)],
            "samples": samples})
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
    covered, current = 0.0, None
    for start, end in sorted(spans):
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
    return rows, covered, fast


def foleychamber_compile(title, sources, cues,
                         duration_s, fps=24,
                         chamber=None, captions=None):
    """Compile a declared foley-chamber contract:
    sources moving through a chamber with a door
    and echo into per-frame stereo pan, distance
    gain, brightness and echo taps with a clipping
    check, measured deterministically. Structural
    problems raise; contract violations are
    measured in stats."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("foleychamber title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    fps_value = _num(fps, "fps")
    if fps_value != int(fps_value) \
            or not (1 <= fps_value <= 120):
        raise ValueError("fps must be an integer 1..120")
    fps_value = int(fps_value)
    for name, value in (("sources", sources),
                        ("cues", cues),
                        ("captions", captions)):
        _check_list(name, value)
    room = _chamber(chamber)
    source_rows, bad_sources = _source_rows(sources)
    sources_by_id = _by_id(source_rows)
    issues = {
        "bad_keyframes": [], "unknown_sources": [],
        "invalid_cues": [], "timeline_outside": [],
        "out_of_chamber": [], "clipping": [],
        "fast_move": [], "hard_pan": [], "quiet": [],
        "muffled": [], "echo_tail": [],
        "max_peak": 0.0}
    cue_rows = _cue_rows(cues, sources_by_id, room,
                         duration, fps_value, issues)
    total_frames = int(round(duration * fps_value))
    mix_peak, max_active = 0.0, 0
    for frame in range(total_frames):
        when = frame / fps_value
        active = [r for r in cue_rows
                  if r["start_s"] <= when < r["end_s"]]
        max_active = max(max_active, len(active))
        total = 0.0
        for row in active:
            local = when - row["start_s"]
            hit = _sample(
                room,
                sources_by_id.get(
                    row["source"], {"gain": 0.0})["gain"],
                _interp(row["keyframes"], local))
            total += hit["peak"]
        mix_peak = max(mix_peak, total)
    if mix_peak > 1.0 and not issues["clipping"]:
        issues["clipping"].append("mix")
    caption_rows, cap_covered, fast_captions = \
        _caption_rows(captions, duration)
    used_sources = {r["source"] for r in cue_rows}
    labels = {}
    for row in source_rows + cue_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps_value,
        "chamber": {
            "width_m": round(room["width_m"], 6),
            "depth_m": round(room["depth_m"], 6),
            "echo_s": round(room["echo_s"], 6),
            "echo_decay": round(room["echo_decay"], 6),
            "door_x": round(room["door_x"], 6),
            "listener": room["listener"]},
        "sources": source_rows, "cues": cue_rows,
        "captions": caption_rows,
        "stats": {
            "sources": len(source_rows),
            "cues": len(cue_rows),
            "keyframes": sum(len(r["keyframes"])
                             for r in cue_rows),
            "total_frames": total_frames,
            "max_active": max_active,
            "max_peak": round(issues["max_peak"], 6),
            "mix_peak": round(mix_peak, 6),
            "bad_chamber": sorted(set(room["bad"])),
            "bad_sources": sorted(set(bad_sources)),
            "bad_keyframes": sorted(
                set(issues["bad_keyframes"])),
            "duplicate_sources": _duplicates(source_rows),
            "duplicate_cues": _duplicates(cue_rows),
            "unknown_sources": sorted(
                set(issues["unknown_sources"])),
            "invalid_cues": sorted(
                set(issues["invalid_cues"])),
            "timeline_outside": sorted(
                set(issues["timeline_outside"])),
            "out_of_chamber": sorted(
                set(issues["out_of_chamber"])),
            "clipping": sorted(set(issues["clipping"])),
            "fast_move": sorted(set(issues["fast_move"])),
            "hard_pan": sorted(set(issues["hard_pan"])),
            "quiet": sorted(set(issues["quiet"])),
            "muffled": sorted(set(issues["muffled"])),
            "echo_tail": sorted(set(issues["echo_tail"])),
            "unused": sorted(
                r["id"] for r in source_rows
                if r["id"] not in used_sources),
            "unlabelled": [r["id"] for r in
                           source_rows + cue_rows
                           if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "caption_coverage": round(
                cap_covered / duration, 6),
            "fast_captions": fast_captions,
            "no_sources": not source_rows,
            "no_cues": not cue_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def _active_at(req, when):
    active = []
    for row in req["cues"]:
        if row["start_s"] <= when < row["end_s"] or (
                when == req["duration_s"]
                and row["end_s"] == req["duration_s"]):
            local = min(when - row["start_s"],
                        row["duration_s"])
            samples = row["samples"]
            nearest = min(
                samples,
                key=lambda s: abs(s["t"] - when)) \
                if samples else {}
            active.append({
                "cue": row["id"], "source": row["source"],
                "progress": round(
                    local / row["duration_s"], 6)
                if row["duration_s"] else 0.0,
                "x": nearest.get("x"),
                "y": nearest.get("y"),
                "door": nearest.get("door"),
                "pan": nearest.get("pan"),
                "left": nearest.get("left"),
                "right": nearest.get("right"),
                "level": nearest.get("level"),
                "brightness": nearest.get("brightness"),
                "peak": nearest.get("peak")})
    return active


def foleychamber_at(title, sources, cues, duration_s,
                    time_s, **kwargs):
    """Active cues with interpolated pan/level/door
    at one time; out-of-range refused."""
    req = foleychamber_compile(title, sources, cues,
                               duration_s, **kwargs)
    when = _num(time_s, "time")
    if when < 0 or when > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (when, req["duration_s"]))
    return {"t": round(when, 6),
            "active": _active_at(req, when),
            "frame": min(
                req["stats"]["total_frames"] - 1,
                int(when * req["fps"]))}


def foleychamber_track_json_text(
        title, sources, cues, duration_s, **kwargs):
    """Per-frame stereo mix track as JSON text."""
    req = foleychamber_compile(title, sources, cues,
                               duration_s, **kwargs)
    frames = []
    for frame in range(req["stats"]["total_frames"]):
        when = frame / req["fps"]
        active = _active_at(req, when)
        frames.append({
            "frame": frame, "t": round(when, 6),
            "active": [a["cue"] for a in active],
            "left": round(sum(a["left"] or 0.0
                              for a in active), 6),
            "right": round(sum(a["right"] or 0.0
                               for a in active), 6),
            "peak": round(sum(a["peak"] or 0.0
                              for a in active), 6)})
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "fps": req["fps"],
               "total_frames": req["stats"]["total_frames"],
               "sha256": req["sha256"],
               "frames": frames}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def foleychamber_track_csv_text(
        title, sources, cues, duration_s, **kwargs):
    """Per-frame stereo mix track as CSV text."""
    payload = json.loads(foleychamber_track_json_text(
        title, sources, cues, duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["frame", "t", "active", "left",
                     "right", "peak"])
    for row in payload["frames"]:
        writer.writerow([
            row["frame"], "%.3f" % row["t"],
            "+".join(row["active"]),
            row["left"], row["right"], row["peak"]])
    return buffer.getvalue()


def foleychamber_chapters_text(title, sources, cues,
                               duration_s, **kwargs):
    """One chapter line per cue + source rows."""
    req = foleychamber_compile(title, sources, cues,
                               duration_s, **kwargs)
    rows = []
    for row in req["cues"]:
        rows.append(
            "cue %s %.3f..%.3fs source %s pan %.2f..%.2f "
            "path %.2fm peak %.3f frames %d %s"
            % (row["id"], row["start_s"], row["end_s"],
               row["source"], row["pan_range"][0],
               row["pan_range"][1], row["path_m"],
               row["peak"], row["frames"], row["label"]))
    for row in req["sources"]:
        rows.append(
            "source %s kind %s gain %.2f %s"
            % (row["id"], row["kind"], row["gain"],
               row["label"]))
    return "\n".join(rows) + "\n"


def foleychamber_manifest_text(title, sources, cues,
                               duration_s, **kwargs):
    """Foley manifest with chamber/mix counts."""
    req = foleychamber_compile(title, sources, cues,
                               duration_s, **kwargs)
    st = req["stats"]
    ch = req["chamber"]
    rows = ["# foleychamber %s %.3fs %dfps %d frames "
            "%d sources %d cues chamber %.1fx%.1fm "
            "echo %.2fs/%.2f captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               req["fps"], st["total_frames"],
               st["sources"], st["cues"],
               ch["width_m"], ch["depth_m"],
               ch["echo_s"], ch["echo_decay"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for row in req["cues"]:
        rows.append(
            "cue %s %.3f..%.3fs source %s pan %.2f..%.2f "
            "peak %.3f frames %d %s"
            % (row["id"], row["start_s"], row["end_s"],
               row["source"], row["pan_range"][0],
               row["pan_range"][1], row["peak"],
               row["frames"], row["label"]))
    rows.append(
        "mix-peak %.3f max-active %d clipping %s "
        "out-of-chamber %s"
        % (st["mix_peak"], st["max_active"],
           st["clipping"] or "none",
           st["out_of_chamber"] or "none"))
    return "\n".join(rows) + "\n"


def foleychamber_png_bytes(title, sources, cues,
                           duration_s, **kwargs):
    """Top-down chamber paths + cue timeline sheet."""
    from PIL import Image, ImageDraw
    req = foleychamber_compile(title, sources, cues,
                               duration_s, **kwargs)
    st = req["stats"]
    ch = req["chamber"]
    img = Image.new("RGB", (1100, 760), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "foleychamber %s: %d sources %d cues "
              "%d frames @%dfps mix-peak %.3f"
              % (req["title"], st["sources"],
                 st["cues"], st["total_frames"],
                 req["fps"], st["mix_peak"]),
              fill=(240, 240, 245))

    def _xy(x, y):
        return (60 + x / max(ch["width_m"], 0.001) * 600,
                500 - y / max(ch["depth_m"], 0.001) * 420)

    draw.rectangle([50, 60, 670, 510],
                   outline=(200, 200, 215), width=2)
    door_px, _ = _xy(ch["door_x"], ch["depth_m"])
    draw.line([door_px - 30, 60, door_px + 30, 60],
              fill=(242, 194, 48), width=6)
    draw.text((door_px - 24, 66), "door",
              fill=(242, 194, 48))
    lx, ly = _xy(ch["listener"][0], ch["listener"][1])
    draw.ellipse([lx - 9, ly - 9, lx + 9, ly + 9],
                 fill=(255, 255, 255))
    draw.text((lx + 14, ly - 8), "listener",
              fill=(255, 255, 255))
    for index, cue in enumerate(req["cues"]):
        colour = _PALETTE_RGB[index % len(_PALETTE_RGB)]
        pts = [_xy(k["x"], k["y"])
               for k in cue["keyframes"]]
        if len(pts) > 1:
            draw.line(pts, fill=colour, width=4)
        for key in cue["keyframes"]:
            px, py = _xy(key["x"], key["y"])
            draw.ellipse([px - 7, py - 7, px + 7, py + 7],
                         fill=colour)
            draw.text((px + 10, py - 8),
                      "%s door %.1f" % (cue["id"],
                                        key["door"]),
                      fill=colour)
    draw.text((710, 60), "stereo pan / peak",
              fill=(240, 240, 245))
    for index, cue in enumerate(req["cues"]):
        colour = _PALETTE_RGB[index % len(_PALETTE_RGB)]
        y = 100 + index * 64
        draw.text((710, y),
                  "%s %s pan %.2f..%.2f"
                  % (cue["id"], cue["source"],
                     cue["pan_range"][0],
                     cue["pan_range"][1]),
                  fill=colour)
        draw.rectangle([710, y + 22, 1060, y + 40],
                       outline=(200, 200, 215))
        mid = 710 + 175
        draw.line([mid, y + 22, mid, y + 40],
                  fill=(200, 200, 215))
        for pan in cue["pan_range"]:
            px = mid + pan * 175
            draw.ellipse([px - 5, y + 26, px + 5, y + 36],
                         fill=colour)
        draw.text((710, y + 44),
                  "peak %.3f path %.2fm frames %d"
                  % (cue["peak"], cue["path_m"],
                     cue["frames"]),
                  fill=(180, 200, 255))
    total = max(req["duration_s"], 0.001)
    for index, row in enumerate(req["cues"]):
        x0 = 30 + row["start_s"] / total * 1040
        x1 = 30 + row["end_s"] / total * 1040
        y = 540 + index * 34
        draw.rectangle([x0, y, x1, y + 24],
                       fill=(52, 72, 110),
                       outline=(200, 200, 215))
        draw.text((x0 + 8, y + 5),
                  "%s source %s peak %.3f %d frames"
                  % (row["id"], row["source"],
                     row["peak"], row["frames"]),
                  fill=(240, 240, 245))
    notes = [
        "mix-peak %.3f max-active %d clipping %s"
        % (st["mix_peak"], st["max_active"],
           st["clipping"] or "none"),
        "chamber %.1fx%.1fm echo %.2fs decay %.2f "
        "captions %.0f%%"
        % (ch["width_m"], ch["depth_m"], ch["echo_s"],
           ch["echo_decay"],
           100 * st["caption_coverage"]),
        "foleychamber sha %s" % req["sha256"][:16]]
    y = 540 + len(req["cues"]) * 34 + 16
    for note in notes:
        draw.text((30, y), note[:82],
                  fill=(180, 240, 200))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def foleychamber_svg_text(title, sources, cues,
                          duration_s, **kwargs):
    """Chamber paths + door/listener as SVG."""
    req = foleychamber_compile(title, sources, cues,
                               duration_s, **kwargs)
    ch = req["chamber"]

    def _xy(x, y):
        return (60 + x / max(ch["width_m"], 0.001) * 600,
                460 - y / max(ch["depth_m"], 0.001) * 400)

    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="640">',
           '<rect width="1100" height="640" '
           'fill="#181820"/>',
           '<rect id="chamber" x="50" y="50" width="620" '
           'height="420" fill="none" stroke="#c8c8d7" '
           'stroke-width="2"/>']
    door_px, _ = _xy(ch["door_x"], ch["depth_m"])
    out.append(
        '<line id="door" x1="%.1f" y1="50" x2="%.1f" '
        'y2="50" stroke="#f2c230" stroke-width="6"/>'
        % (door_px - 30, door_px + 30))
    lx, ly = _xy(ch["listener"][0], ch["listener"][1])
    out.append(
        '<circle id="listener" cx="%.1f" cy="%.1f" '
        'r="9" fill="#ffffff"/>' % (lx, ly))
    for index, cue in enumerate(req["cues"]):
        pts = " ".join(
            "%.1f,%.1f" % _xy(k["x"], k["y"])
            for k in cue["keyframes"])
        out.append(
            '<polyline id="cue-%s" points="%s" '
            'fill="none" stroke="%s" stroke-width="4"/>'
            % (cue["id"], pts,
               _PALETTE_HEX[index % len(_PALETTE_HEX)]))
        for key in cue["keyframes"]:
            px, py = _xy(key["x"], key["y"])
            out.append(
                '<text x="%.1f" y="%.1f" fill="#b4c8ff" '
                'font-size="12">%s door %.1f</text>'
                % (px + 10, py, cue["id"], key["door"]))
    total = max(req["duration_s"], 0.001)
    for index, row in enumerate(req["cues"]):
        x0 = 30 + row["start_s"] / total * 1040
        width = (row["end_s"] - row["start_s"]) \
            / total * 1040
        y = 490 + index * 34
        out.append(
            '<rect id="bar-%s" x="%.1f" y="%d" '
            'width="%.1f" height="24" fill="#34486e"/>'
            % (row["id"], x0, y, width))
        out.append(
            '<text x="%.1f" y="%d" fill="#f0f0f5" '
            'font-size="12">%s source %s peak %.3f '
            '%d frames</text>'
            % (x0 + 8, y + 16, row["id"], row["source"],
               row["peak"], row["frames"]))
    out.append(
        '<text x="30" y="620" fill="#b4f0c8" '
        'font-size="13">foleychamber %s: %d sources, '
        '%d cues, %d frames, mix-peak %.3f</text>'
        % (req["title"], req["stats"]["sources"],
           req["stats"]["cues"],
           req["stats"]["total_frames"],
           req["stats"]["mix_peak"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 24),
            "chamber": d.get("chamber"),
            "captions": d.get("captions")}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("foleychamber-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("foleychamber-licence", "error",
            "licence %r is not contract-only "
            "(josepha-mayo/foley-seance licence "
            "unverified; host outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = foleychamber_compile(
            d.get("title"), d.get("sources"),
            d.get("cues"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("foleychamber-invalid-input", "error",
            str(exc),
            "declare foley the compiler can hold",
            "sources")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"sources": st["sources"],
                 "cues": st["cues"],
                 "total_frames": st["total_frames"],
                 "sha256": proof["sha256"]}
        if st["no_sources"] or st["no_cues"]:
            add("foleychamber-empty-chamber", "error",
                "sources %d cues %d declared"
                % (st["sources"], st["cues"]),
                "declare sources and cues", "sources")
        if st["duplicate_sources"] \
                or st["duplicate_cues"]:
            add("foleychamber-duplicate-id", "error",
                "duplicate source(s) %s cue(s) %s"
                % (st["duplicate_sources"],
                   st["duplicate_cues"]),
                "one id per item", "sources")
        if st["bad_chamber"] or st["bad_sources"]:
            add("foleychamber-bad-chamber", "error",
                "bad chamber %s bad source(s) %s"
                % (st["bad_chamber"], st["bad_sources"]),
                "positive chamber, echo decay under 1, "
                "door inside, source kind and gain",
                "chamber")
        if st["bad_keyframes"]:
            add("foleychamber-bad-keyframe", "error",
                "bad cue keyframe(s) %s"
                % (st["bad_keyframes"][:8],),
                "increasing timed keyframes with door "
                "and gain in range", "movement")
        if st["unknown_sources"]:
            add("foleychamber-unknown-source", "error",
                "cue source(s) undeclared: %s"
                % (st["unknown_sources"],),
                "cue only declared sources", "sources")
        if st["out_of_chamber"]:
            add("foleychamber-out-of-chamber", "error",
                "cue position(s) outside the chamber: %s"
                % (st["out_of_chamber"],),
                "keep movement inside the chamber",
                "chamber")
        if st["invalid_cues"] or st["timeline_outside"]:
            add("foleychamber-timeline-outside", "error",
                "invalid cue(s) %s outside the %.3fs "
                "piece: %s"
                % (st["invalid_cues"],
                   proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep cues inside the duration", "mix")
        if st["clipping"]:
            add("foleychamber-clipping", "error",
                "estimated peak over 1.0 (mix %.3f): %s"
                % (st["mix_peak"], st["clipping"]),
                "lower gains or echo decay", "mix")
        if st["caption_coverage"] < 0.5:
            add("foleychamber-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("foleychamber-unlabelled", "warning",
                "unlabelled id(s) %s" % (st["unlabelled"],),
                "label every source and cue", "sources")
        if st["fast_move"]:
            add("foleychamber-fast-move", "warning",
                "source over %.1fm/s in cue(s): %s"
                % (FOLEYCHAMBER_FAST_WARN,
                   st["fast_move"]),
                "slow the movement or accept the rush",
                "movement")
        if st["hard_pan"]:
            add("foleychamber-hard-pan", "warning",
                "pan beyond %.2f in cue(s): %s"
                % (FOLEYCHAMBER_PAN_WARN, st["hard_pan"]),
                "centre the source or accept hard pan",
                "stereo")
        if st["quiet"]:
            add("foleychamber-quiet", "warning",
                "cue level under %.2f: %s"
                % (FOLEYCHAMBER_QUIET_WARN, st["quiet"]),
                "raise gain or move closer", "stereo")
        if st["muffled"]:
            add("foleychamber-muffled", "warning",
                "door never opens in cue(s): %s"
                % (st["muffled"],),
                "open the door or accept the muffle",
                "chamber")
        if st["echo_tail"]:
            add("foleychamber-echo-tail", "warning",
                "echo tail runs past the end: %s"
                % (st["echo_tail"],),
                "end cues earlier or shorten echo",
                "mix")
        if st["unused"]:
            add("foleychamber-unused", "warning",
                "declared but never cued: %s"
                % (st["unused"],),
                "use or drop declared sources", "mix")
        if st["duplicate_labels"]:
            add("foleychamber-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_labels"],),
                "one label per item", "sources")
        if st["fast_captions"]:
            add("foleychamber-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("foleychamber-rendered-mismatch",
                    "error",
                    "rendered foleychamber compile "
                    "differs from foleychamber_compile "
                    "output",
                    "ship foleychamber_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in FOLEYCHAMBER_STATUSES:
        add("foleychamber-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("foleychamber-output-failed", "error",
            "foleychamber marked failed",
            "recompile the foley; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "foleychamber", raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "foleychamber",
        ("board", "licence", "title", "sources",
         "cues", "duration_s"),
        _compile_kwargs)


def foleychamber_plan(d):
    """Plan the foleychamber gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "sources", "cues", "duration_s", "fps",
    "chamber", "captions", "rendered":
    <foleychamber_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("foleychamber", _normalise,
                      _evaluate, d)


def foleychamber_check(plan):
    """Validate a :func:`foleychamber_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("foleychamber", "a",
                       _evaluate,
                       foleychamber_coverage, plan)


def foleychamber_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(foleychamber_check,
                        foleychamber_text, plan)


def foleychamber_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("foleychamber",
                      foleychamber_check, plan)


def foleychamber_coverage():
    """The seven foleychamber guarantees, all
    enforced, plus honest pipeline coverage: this
    module compiles the declared foley itself
    (sources, chamber with door and echo, keyframed
    movement interpolation, distance gain,
    equal-power stereo pan, door brightness, echo
    taps, per-frame mix peak and clipping check,
    mix-track JSON/CSV export, caption coverage);
    the foley host (josepha-mayo/foley-seance
    licence unverified, contract only), audio
    rendering and host file write stay outside."""
    return _gate_coverage(
        FOLEYCHAMBER_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("sources", "covered",
             "declared kinds, base gains"),
            ("chamber", "covered",
             "size, door, echo, containment"),
            ("movement", "covered",
             "keyframe interpolation, path, speed"),
            ("stereo", "covered",
             "distance gain, pan, brightness, echo"),
            ("mix", "covered",
             "per-frame peak, clipping, JSON/CSV"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    sources, cues, duration_s} فيُجمَّع الفولي
    هنا (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "foleychamber needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("sources") is None \
                or bundle.get("cues") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "foleychamber needs rendered, or "
                "title+sources+cues+duration_s")
        bundle["rendered"] = foleychamber_compile(
            bundle["title"], bundle["sources"],
            bundle["cues"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = foleychamber_report(
        foleychamber_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة غرفة الفولي: مصادر صوت معلنة بنوع "
        "وكسب وغرفة بعرض وعمق وصدى وباب ومستمع "
        "وإشارات بإطارات مفتاحية موقّتة لموضع "
        "وفتحة باب وكسب تُستكمل خطيًا وتُقاس مسارًا "
        "وسرعة، وكسب مسافة وبان ستيريو متساوي "
        "القدرة ولمعان باب ونبضات صدى، وذروة مكس "
        "لكل إطار ومسار مكس JSON وCSV، والقصّ "
        "وخارج الغرفة والمجهول وخارج الخط يحظرون، "
        "وورقة غرفة PNG ومخطط SVG وفصول وبيان "
        "قبل الشحن (foleychamber foley chamber "
        "sources cues door echo stereo pan "
        "distance gain brightness clipping mix)",
        "board{name}, licence, title, sources, "
        "cues, duration_s, fps?, chamber?, "
        "captions?, rendered? | "
        "title+sources+cues+duration_s, accepted?"),
}
