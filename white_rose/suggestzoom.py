"""بوابة التكبير المقترح والإطار
(film.suggestzoom).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``suggestzoom`` في القلم الحي (run 109):
النقرات ودفعات الكتابة لا تكبّر فورًا، بل تقترح
مقاطع تكبير تبدأ قبل الفعل بمهلة دخول (lead-in)
وتثبت بعده، والمقترحات المتداخلة تُدمج مع حفظ
كل عضو. كل مقترح يحمل قرارًا معلنًا — معلّق
(suggested) أو مقبول أو مرفوض أو محرَّر بتجاوزات
معلنة للتكبير والهدف والامتداد — والمقبول
والمحرَّر وحدهما يقودان الكاميرا، والمرفوض
والمعلّق لا يحرّكانها أبدًا. الناتج مؤطَّر على
لوحة preset ‏(16:9 أو 9:16 أو 1:1 أو 4:5):
المصدر يُلاءَم داخل الحشوة وباقي اللوحة خلفية
معلنة (تدرّج أو لون أو صورة)، ومستطيل المحتوى
ومساحة الخلفية يُقاسان. المركز والتكبير
اللوغاريتمي ينعمان (smoothstep) دخولًا إلى كل
مقطع نشط وخروجًا منه، والقصّ محصور داخل
الإطار، وتغطية المقاطع والمسار وذروة السرعة
واحتواء الهدف وتغطية التعليقات وسرعتها تُقاس،
وورقة PNG وخريطة SVG وفصول وبيان تُجمَّع حتميًا
وتُهشَّم. نموذج aidankmcalister/OpenTape مدروس
منها (MIT per listing كما دوّنه القلم؛ المضيف
نفسه غير مضمّن ولا أي رندر MP4) — عقد فقط، لا
مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.clickblock`` يجعل كل نقرة كتلة تكبير
قابلة للتحرير تنطلق دائمًا، و``film.clickcluster``
يشترط عتبة عنقود مكانية-زمنية مع تهدئة،
و``film.openscreen`` لوحة محشوة واحدة؛ لا شيء
قبلها اقترح مقاطع تنتظر قرار قبول/رفض/تحرير
معلنًا قبل أن تقود الكاميرا داخل إطار preset
بخلفية معلنة.

- :func:`suggestzoom_compile` اقتراح المقاطع
  وتطبيق القرارات والإطار وقياس الكاميرا.
- :func:`suggestzoom_at` الكاميرا والإطار عند زمن.
- :func:`suggestzoom_png_bytes` ورقة اتصال PNG.
- :func:`suggestzoom_svg_text` خريطة المقترحات
  والقرارات SVG.
- :func:`suggestzoom_chapters_text` فصول
  المقترحات وقراراتها.
- :func:`suggestzoom_manifest_text` بيان
  الأحداث والمقترحات والإطار والكاميرا.
- البوابة ``suggestzoom_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, events, duration_s, fps, width, height,
  zoom, max_zoom, lead_in_s, hold_s,
  typing_burst_keys, typing_gap_s, transition_s,
  decisions, preset, padding_px, background,
  captions, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف aidankmcalister/OpenTape وأي رندر
MP4 يبقون خارجًا؛ البوابة تقترح المقاطع وتطبّق
القرارات وتؤطّر اللوحة وتنعّم الكاميرا هنا
محليًا وتحكم عليها.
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

CAPABILITY = "film.suggestzoom"

SUGGESTZOOM_GUARANTEES = (
    ("declared", "board named and licence MIT "
     "(aidankmcalister/OpenTape MIT per listing; "
     "recorder host stays outside, no code copied)"),
    ("tracked", "events carry time, position, kind "
     "(move/click/key/scroll) and label; unlabelled "
     "actions, out-of-order and duplicate-time "
     "events named"),
    ("suggested", "clicks and typing bursts become "
     "suggested zoom segments (lead-in before the "
     "action, hold after it, overlapping suggestions "
     "merged keeping every member); each suggestion "
     "carries a decision status — suggested "
     "(pending), accepted, rejected or edited with "
     "declared overrides — and only accepted/edited "
     "suggestions drive the camera"),
    ("framed", "framing preset 16:9, 9:16, 1:1 or "
     "4:5 fixes the canvas; the source is fitted "
     "inside the padding and the remaining canvas "
     "is a declared gradient, colour or image "
     "background; content rect, background area "
     "and letterbox measured"),
    ("eased", "centre and log-zoom ease (smoothstep) "
     "into each accepted segment and back out, crop "
     "clamped in frame; segment coverage, travel, "
     "peak speed and target containment measured"),
    ("captioned", "caption coverage and reading "
     "speed measured"),
    ("rendered", "contact sheet, SVG map, chapters "
     "and manifest compiled deterministically and "
     "hashed; tampered blocks"),
)
SUGGESTZOOM_STATUSES = ("completed", "failed")
SUGGESTZOOM_MAX_EVENTS = 65536
SUGGESTZOOM_KINDS = ("move", "click", "key", "scroll")
SUGGESTZOOM_PRESETS = {
    "16:9": (1920, 1080), "9:16": (1080, 1920),
    "1:1": (1080, 1080), "4:5": (1080, 1350)}
SUGGESTZOOM_BACKGROUNDS = ("gradient", "colour", "image")
SUGGESTZOOM_DECISIONS = ("suggested", "accepted",
                         "rejected", "edited")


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


def _parse_events(events, duration, width, height):
    if not isinstance(events, list):
        raise ValueError("events must be a list")
    if len(events) > SUGGESTZOOM_MAX_EVENTS:
        raise ValueError("too many events")
    parsed, out_of_order, prev_t = [], 0, None
    last_pos = [width / 2.0, height / 2.0]
    for index, raw in enumerate(events):
        if not isinstance(raw, dict):
            raise ValueError("event must be a dict")
        t = _num(raw.get("t_s", raw.get("t")),
                 "event t_s")
        if t < 0 or t > duration:
            raise ValueError("event time invalid")
        if prev_t is not None and t < prev_t:
            out_of_order += 1
        prev_t = t
        kind = str(raw.get("kind")
                   or "move").strip().lower()
        if kind not in SUGGESTZOOM_KINDS:
            raise ValueError(
                "event kind %r unknown" % kind)
        pos = raw.get("pos", raw.get("position"))
        if pos is None and raw.get("x") is not None:
            pos = [raw.get("x"), raw.get("y")]
        if pos is None:
            if kind in ("move", "click"):
                raise ValueError("event pos [x, y]")
            pos = list(last_pos)
        if not isinstance(pos, (list, tuple)) \
                or len(pos) != 2:
            raise ValueError("event pos [x, y]")
        x = _num(pos[0], "event x")
        y = _num(pos[1], "event y")
        last_pos = [x, y]
        parsed.append({
            "id": "ev-%d" % (index + 1),
            "index": index,
            "t_s": round(t, 6),
            "pos": [round(x, 3), round(y, 3)],
            "kind": kind,
            "label": str(raw.get("label")
                         or "").strip(),
            "inside": 0 <= x <= width
            and 0 <= y <= height})
    return parsed, out_of_order


def _background(background):
    """Declared canvas background; gradient needs two
    colours, colour one, image a name."""
    bg = background if isinstance(background, dict) else {}
    kind = str(bg.get("kind")
               or "gradient").strip().lower()
    if kind not in SUGGESTZOOM_BACKGROUNDS:
        raise ValueError(
            "background kind %r unknown" % kind)
    colours = [str(c).strip()
               for c in (bg.get("colours") or [])
               if str(c).strip()]
    image = str(bg.get("image") or "").strip()
    if kind == "gradient" and len(colours) < 2:
        raise ValueError("gradient background needs "
                         "two colours")
    if kind == "colour" and not colours:
        raise ValueError(
            "colour background needs a colour")
    if kind == "image" and not image:
        raise ValueError("image background needs an "
                         "image name")
    return {"kind": kind, "colours": colours,
            "image": image}


def _suggestions(ordered, duration, lead_in, hold,
                 eff_zoom, keys_needed, gap):
    """One raw suggestion per click and per typing
    burst; overlapping spans merge, members kept."""
    raw_list = [{
        "t_s": ev["t_s"], "reason": "click",
        "target": list(ev["pos"]),
        "label": ev["label"],
        "member_ids": [ev["id"]]}
        for ev in ordered if ev["kind"] == "click"]
    key_buffer = []
    for ev in ordered:
        if ev["kind"] != "key":
            continue
        if key_buffer and ev["t_s"] \
                - key_buffer[-1]["t_s"] > gap:
            key_buffer = []
        key_buffer.append(ev)
        if len(key_buffer) >= keys_needed:
            raw_list.append({
                "t_s": key_buffer[0]["t_s"],
                "reason": "typing",
                "target": list(key_buffer[-1]["pos"]),
                "label": key_buffer[-1]["label"]
                or "typing",
                "member_ids": [b["id"]
                               for b in key_buffer]})
            key_buffer = []
    raw_list.sort(key=lambda s: s["t_s"])
    suggestions = []
    for raw in raw_list:
        start = max(0.0, raw["t_s"] - lead_in)
        end = min(duration, raw["t_s"] + hold)
        if suggestions and start < suggestions[-1]["end_s"]:
            prev = suggestions[-1]
            prev["end_s"] = round(
                max(prev["end_s"], end), 6)
            prev["member_ids"] += raw["member_ids"]
            prev["reasons"] = sorted(set(
                prev["reasons"] + [raw["reason"]]))
            if not prev["label"]:
                prev["label"] = raw["label"]
            prev["merged"] += 1
            continue
        suggestions.append({
            "id": "sg-%d" % (len(suggestions) + 1),
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "anchor_s": round(raw["t_s"], 6),
            "target": raw["target"],
            "zoom": round(eff_zoom, 6),
            "label": raw["label"],
            "reasons": [raw["reason"]],
            "member_ids": list(raw["member_ids"]),
            "merged": 0, "status": "suggested",
            "edited": False})
    return suggestions


def _decide(suggestions, decisions, duration, max_zoom):
    """Apply declared accept/reject/edit decisions;
    returns the sorted unknown decision ids."""
    decision_map = {}
    if isinstance(decisions, dict):
        decision_map = decisions
    elif isinstance(decisions, list):
        for entry in decisions:
            if isinstance(entry, dict) and entry.get("id"):
                decision_map[str(entry["id"])] = entry
    elif decisions is not None:
        raise ValueError("decisions must be dict or list")
    for sg in suggestions:
        entry = decision_map.get(sg["id"])
        if entry is None:
            continue
        if not isinstance(entry, dict):
            raise ValueError("decision must be a dict")
        status = str(entry.get("status")
                     or "accepted").strip().lower()
        if status not in SUGGESTZOOM_DECISIONS:
            raise ValueError(
                "decision status %r unknown" % status)
        sg["status"] = status
        if status != "edited":
            continue
        sg["edited"] = True
        if entry.get("zoom") is not None:
            sg["zoom"] = round(min(
                _num(entry["zoom"], "edited zoom"),
                max_zoom), 6)
            if sg["zoom"] < 1.0:
                raise ValueError("edited zoom >= 1")
        if entry.get("target") is not None:
            tgt = entry["target"]
            if not isinstance(tgt, (list, tuple)) \
                    or len(tgt) != 2:
                raise ValueError("edited target [x, y]")
            sg["target"] = [
                round(_num(tgt[0], "edited x"), 3),
                round(_num(tgt[1], "edited y"), 3)]
        if entry.get("start_s") is not None:
            sg["start_s"] = round(max(0.0, _num(
                entry["start_s"], "edited start_s")), 6)
        if entry.get("end_s") is not None:
            sg["end_s"] = round(min(duration, _num(
                entry["end_s"], "edited end_s")), 6)
        if sg["end_s"] <= sg["start_s"]:
            raise ValueError("edited span invalid")
    known_ids = {sg["id"] for sg in suggestions}
    return sorted(k for k in decision_map
                  if k not in known_ids)


def _framing(preset, padding, width, height):
    """Fit the source aspect inside the padded preset
    canvas; content rect + background fraction."""
    canvas_w, canvas_h = SUGGESTZOOM_PRESETS[preset]
    if 2 * padding >= min(canvas_w, canvas_h):
        raise ValueError("padding_px eats the canvas")
    scale = min((canvas_w - 2 * padding) / width,
                (canvas_h - 2 * padding) / height)
    content_w = width * scale
    content_h = height * scale
    content = [round((canvas_w - content_w) / 2.0, 3),
               round((canvas_h - content_h) / 2.0, 3),
               round(content_w, 3), round(content_h, 3)]
    fraction = 1.0 - (content_w * content_h) \
        / (canvas_w * canvas_h)
    return [canvas_w, canvas_h], content, fraction


def _captions(captions, duration):
    spans = []
    for raw in captions or []:
        if not isinstance(raw, dict):
            raise ValueError("caption must be a dict")
        start = _num(raw.get("start_s"),
                     "caption start_s")
        end = _num(raw.get("end_s"), "caption end_s")
        if start < 0 or end <= start \
                or end > duration:
            raise ValueError("caption span invalid")
        spans.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "text": str(raw.get("text")
                        or "").strip()})
    cursor_t = covered = 0.0
    for span in sorted(spans,
                       key=lambda s: s["start_s"]):
        if span["end_s"] > cursor_t:
            covered += span["end_s"] - max(
                cursor_t, span["start_s"])
            cursor_t = span["end_s"]
    fast = [s["text"][:24] for s in spans
            if s["text"] and len(s["text"].split())
            / (s["end_s"] - s["start_s"]) > 4.0]
    return spans, round(covered / duration, 6), fast


class _Camera:
    """Smoothstep centre + log-zoom sampled per frame;
    only accepted/edited segments move it and the
    crop stays in frame."""

    def __init__(self, ordered, active, width, height,
                 transition):
        self.ordered = ordered
        self.active = active
        self.width = width
        self.height = height
        self.transition = transition

    def cursor_at(self, t):
        ordered = self.ordered
        if not ordered:
            return (self.width / 2.0, self.height / 2.0)
        if t <= ordered[0]["t_s"]:
            return tuple(ordered[0]["pos"])
        for pos in range(1, len(ordered)):
            b = ordered[pos]
            if t <= b["t_s"]:
                a = ordered[pos - 1]
                span = max(b["t_s"] - a["t_s"], 1e-9)
                u = (t - a["t_s"]) / span
                return (a["pos"][0] + (b["pos"][0]
                                       - a["pos"][0]) * u,
                        a["pos"][1] + (b["pos"][1]
                                       - a["pos"][1]) * u)
        return tuple(ordered[-1]["pos"])

    @staticmethod
    def _smooth(u):
        u = min(max(u, 0.0), 1.0)
        return u * u * (3.0 - 2.0 * u)

    def _pose(self, segment, t):
        width, height = self.width, self.height
        if segment is None:
            return 1.0, [width / 2.0, height / 2.0]
        span = segment["end_s"] - segment["start_s"]
        edge = min(self.transition, span / 2.0) \
            if self.transition > 0 else 0.0
        u = self._smooth(min(
            (t - segment["start_s"]) / edge,
            (segment["end_s"] - t) / edge)) \
            if edge > 0 else 1.0
        zoom = math.exp(u * math.log(segment["zoom"]))
        centre = [
            width / 2.0 + u * (segment["target"][0]
                               - width / 2.0),
            height / 2.0 + u * (segment["target"][1]
                                - height / 2.0)]
        return zoom, centre

    def sample(self, duration, fps):
        width, height = self.width, self.height
        aspect = width / height
        frames = int(round(duration * fps))
        track, crop_ratios = [], []
        travel = peak_speed = 0.0
        prev_centre = None
        clamped = active_frames = contained = 0
        for frame in range(frames + 1):
            t = min(frame / fps, duration)
            cursor = self.cursor_at(t)
            segment = next(
                (s for s in self.active
                 if s["start_s"] <= t < s["end_s"]),
                None)
            cur_zoom, centre = self._pose(segment, t)
            crop_w = width / cur_zoom
            crop_h = crop_w / aspect
            left = min(max(centre[0] - crop_w / 2.0, 0.0),
                       width - crop_w)
            top = min(max(centre[1] - crop_h / 2.0, 0.0),
                      height - crop_h)
            if abs(left + crop_w / 2.0 - centre[0]) > 0.01 \
                    or abs(top + crop_h / 2.0
                           - centre[1]) > 0.01:
                clamped += 1
            if segment is not None:
                active_frames += 1
                tx, ty = segment["target"]
                if left <= tx <= left + crop_w \
                        and top <= ty <= top + crop_h:
                    contained += 1
            crop_ratios.append(crop_w * crop_h
                               / (width * height))
            if prev_centre is not None:
                step = math.hypot(
                    centre[0] - prev_centre[0],
                    centre[1] - prev_centre[1])
                travel += step
                peak_speed = max(peak_speed, step * fps)
            prev_centre = tuple(centre)
            track.append({
                "frame": frame,
                "t": round(frame / fps, 6),
                "zoom": round(cur_zoom, 6),
                "centre": [round(centre[0], 3),
                           round(centre[1], 3)],
                "crop": [round(left, 3), round(top, 3),
                         round(crop_w, 3),
                         round(crop_h, 3)],
                "cursor": [round(cursor[0], 3),
                           round(cursor[1], 3)],
                "segment_id": segment["id"]
                if segment else None,
                "status": segment["status"]
                if segment else None})
        return {"frames": frames, "track": track,
                "crop_ratios": crop_ratios,
                "travel": travel,
                "peak_speed": peak_speed,
                "clamped_frames": clamped,
                "active_frames": active_frames,
                "contained_frames": contained}


def suggestzoom_compile(title, events, duration_s,
                        fps=30, width=1920, height=1080,
                        zoom=1.8, max_zoom=4.0,
                        lead_in_s=0.4, hold_s=2.2,
                        typing_burst_keys=5,
                        typing_gap_s=0.6,
                        transition_s=0.35,
                        decisions=None, preset="16:9",
                        padding_px=48, background=None,
                        captions=None):
    """Compile suggested zooms + framing preset;
    structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("suggestzoom title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    zoom = _num(zoom, "zoom")
    max_zoom = _num(max_zoom, "max_zoom")
    lead_in = _num(lead_in_s, "lead_in_s")
    hold = _num(hold_s, "hold_s")
    gap = _num(typing_gap_s, "typing_gap_s")
    transition = _num(transition_s, "transition_s")
    padding = _num(padding_px, "padding_px")
    if duration <= 0 or fps <= 0 or width <= 0 \
            or height <= 0:
        raise ValueError("duration/fps/width/height > 0")
    if zoom < 1.0 or max_zoom < 1.0:
        raise ValueError("zoom/max_zoom >= 1")
    if lead_in < 0 or hold <= 0 or gap <= 0:
        raise ValueError("lead_in_s >= 0, hold/gap > 0")
    if transition < 0 or padding < 0:
        raise ValueError("transition_s/padding_px >= 0")
    keys_needed = _num(typing_burst_keys,
                       "typing_burst_keys")
    if keys_needed != int(keys_needed) \
            or keys_needed < 2:
        raise ValueError("typing_burst_keys integer >= 2")
    keys_needed = int(keys_needed)
    preset = str(preset or "").strip()
    if preset not in SUGGESTZOOM_PRESETS:
        raise ValueError("preset %r unknown" % preset)
    canvas, content, bg_fraction = _framing(
        preset, padding, width, height)
    bg = _background(background)
    parsed, out_of_order = _parse_events(
        events, duration, width, height)
    ordered = sorted(parsed, key=lambda e: (
        e["t_s"], e["index"]))
    duplicate_times = sum(
        1 for a, b in zip(ordered, ordered[1:])
        if abs(a["t_s"] - b["t_s"]) < 1e-9)
    suggestions = _suggestions(
        ordered, duration, lead_in, hold,
        min(zoom, max_zoom), keys_needed, gap)
    unknown_decisions = _decide(
        suggestions, decisions, duration, max_zoom)
    active = [sg for sg in suggestions
              if sg["status"] in ("accepted", "edited")]
    sampled = _Camera(
        ordered, active, width, height,
        transition).sample(duration, fps)
    frames, track = sampled["frames"], sampled["track"]
    longest_gap = 0.0
    for pos in range(1, len(ordered)):
        longest_gap = max(
            longest_gap,
            ordered[pos]["t_s"] - ordered[pos - 1]["t_s"])
    spans, caption_coverage, fast = _captions(
        captions, duration)
    active_frames = sampled["active_frames"]
    contained = sampled["contained_frames"]
    by_status = {name: sum(1 for s in suggestions
                           if s["status"] == name)
                 for name in SUGGESTZOOM_DECISIONS}
    stats = {
        "events": len(parsed),
        "clicks": sum(1 for e in parsed
                      if e["kind"] == "click"),
        "keys": sum(1 for e in parsed
                    if e["kind"] == "key"),
        "suggestions": len(suggestions),
        "pending": by_status["suggested"],
        "accepted": by_status["accepted"],
        "rejected": by_status["rejected"],
        "edited": by_status["edited"],
        "active_segments": len(active),
        "merged_suggestions": sum(
            s["merged"] for s in suggestions),
        "unknown_decisions": unknown_decisions,
        "acceptance_rate": round(
            (by_status["accepted"] + by_status["edited"])
            / len(suggestions), 6) if suggestions else 0.0,
        "preset": preset,
        "canvas": canvas,
        "content_rect": content,
        "background_kind": bg["kind"],
        "background_fraction": round(bg_fraction, 6),
        "unlabelled": [e["id"] for e in parsed
                       if e["kind"] in ("click", "key")
                       and not e["label"]],
        "outside_events": [e["id"] for e in parsed
                           if not e["inside"]],
        "duplicate_times": duplicate_times,
        "out_of_order": out_of_order,
        "duration_s": round(duration, 6),
        "frames": frames,
        "containment": round(contained / active_frames, 6)
        if active_frames else 1.0,
        "contained_frames": contained,
        "active_frames": active_frames,
        "zoom_coverage": round(
            active_frames / len(track), 6)
        if track else 0.0,
        "clamped_frames": sampled["clamped_frames"],
        "crop_area_ratio": round(
            sum(sampled["crop_ratios"])
            / len(sampled["crop_ratios"]), 6)
        if sampled["crop_ratios"] else 1.0,
        "max_zoom_used": round(max(
            (s["zoom"] for s in track), default=1.0), 6),
        "mean_zoom": round(sum(
            s["zoom"] for s in track) / len(track), 6)
        if track else 1.0,
        "path_length_px": round(sampled["travel"], 3),
        "peak_speed_px_s": round(
            sampled["peak_speed"], 3),
        "longest_gap_s": round(longest_gap, 6),
        "caption_coverage": caption_coverage,
        "fast_captions": fast,
        "no_events": not parsed,
        "no_suggestions": not suggestions,
        "no_active": not active}
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "zoom": zoom, "max_zoom": max_zoom,
        "lead_in_s": lead_in, "hold_s": hold,
        "typing_burst_keys": keys_needed,
        "typing_gap_s": gap,
        "transition_s": transition,
        "preset": preset, "padding_px": padding,
        "canvas": canvas, "content_rect": content,
        "background": bg,
        "frames": frames, "declared_events": parsed,
        "suggestions": suggestions,
        "samples": track, "captions": spans,
        "stats": stats}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def suggestzoom_at(title, events, duration_s, time_s,
                   **kwargs):
    """Camera/framing state at ``time_s``."""
    req = suggestzoom_compile(title, events,
                              duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError(
            "time %ss outside 0..%ss"
            % (t, req["duration_s"]))
    frame = int(round(t * req["fps"]))
    sample = req["samples"][min(frame, req["frames"])]
    return {"time_s": round(t, 6), "frame": frame,
            "zoom": sample["zoom"],
            "centre": sample["centre"],
            "crop": sample["crop"],
            "cursor": sample["cursor"],
            "segment_id": sample["segment_id"],
            "status": sample["status"],
            "preset": req["preset"],
            "canvas": req["canvas"],
            "content_rect": req["content_rect"],
            "background": req["background"]}


def suggestzoom_chapters_text(title, events,
                              duration_s, **kwargs):
    """One chapter line per suggestion + decision."""
    req = suggestzoom_compile(title, events,
                              duration_s, **kwargs)
    lines = [
        "%s %.3f..%.3f %s %s %s zoom %.2fx target %g,%g"
        % (s["id"], s["start_s"], s["end_s"],
           "+".join(s["reasons"]),
           s["label"] or "unlabelled", s["status"],
           s["zoom"], s["target"][0], s["target"][1])
        for s in req["suggestions"]]
    return "\n".join(lines) + ("\n" if lines else "")


def suggestzoom_manifest_text(title, events,
                              duration_s, **kwargs):
    """Suggested-zoom/framing manifest."""
    req = suggestzoom_compile(title, events,
                              duration_s, **kwargs)
    st = req["stats"]
    lines = ["# suggestzoom %s %.3fs %d frames %d events "
             "%d suggestions accepted %d edited %d "
             "rejected %d pending %d preset %s canvas "
             "%dx%d background %s %.0f%% contained %.0f%% "
             "max %.2fx captions %.0f%% sha %s"
             % (req["title"], st["duration_s"],
                st["frames"], st["events"],
                st["suggestions"], st["accepted"],
                st["edited"], st["rejected"],
                st["pending"], st["preset"],
                st["canvas"][0], st["canvas"][1],
                st["background_kind"],
                100 * st["background_fraction"],
                100 * st["containment"],
                st["max_zoom_used"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for ev in req["declared_events"]:
        lines.append(
            "event %s %.3fs %s %g,%g %s"
            % (ev["id"], ev["t_s"], ev["kind"],
               ev["pos"][0], ev["pos"][1],
               ev["label"] or "unlabelled"))
    for sg in req["suggestions"]:
        lines.append(
            "suggestion %s %.3f..%.3f %s %s %s zoom "
            "%.2fx target %g,%g members %s"
            % (sg["id"], sg["start_s"], sg["end_s"],
               "+".join(sg["reasons"]),
               sg["label"] or "unlabelled", sg["status"],
               sg["zoom"], sg["target"][0],
               sg["target"][1],
               ",".join(sg["member_ids"])))
    lines.append(
        "framing preset %s canvas %dx%d content "
        "%g,%g %gx%g padding %gpx background %s %s"
        % (req["preset"], req["canvas"][0],
           req["canvas"][1], req["content_rect"][0],
           req["content_rect"][1], req["content_rect"][2],
           req["content_rect"][3], req["padding_px"],
           req["background"]["kind"],
           ",".join(req["background"]["colours"])
           or req["background"]["image"]))
    lines.append(
        "camera path %.0fpx peak %.0fpx/s zoom-coverage "
        "%.0f%% acceptance %.0f%% clamped %df "
        "duplicate-times %d out-of-order %d"
        % (st["path_length_px"], st["peak_speed_px_s"],
           100 * st["zoom_coverage"],
           100 * st["acceptance_rate"],
           st["clamped_frames"],
           st["duplicate_times"], st["out_of_order"]))
    return "\n".join(lines) + "\n"


_STATUS_COLOURS = {
    "accepted": (95, 209, 201),
    "edited": (232, 179, 75),
    "rejected": (232, 120, 120),
    "suggested": (150, 150, 170)}
_STATUS_HEX = {
    "accepted": "#5fd1c9", "edited": "#e8b34b",
    "rejected": "#e87878", "suggested": "#9696aa"}


def suggestzoom_png_bytes(title, events, duration_s,
                          **kwargs):
    """Contact sheet: suggestions, decisions, framing."""
    from PIL import Image, ImageDraw
    req = suggestzoom_compile(title, events,
                              duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "suggestzoom %s: %.1fs %d events %d "
              "suggestions accepted %d edited %d "
              "rejected %d pending %d preset %s"
              % (req["title"], st["duration_s"],
                 st["events"], st["suggestions"],
                 st["accepted"], st["edited"],
                 st["rejected"], st["pending"],
                 st["preset"]),
              fill=(240, 240, 245))
    sx, sy = 920.0 / req["width"], 360.0 / req["height"]
    draw.rectangle([90, 60, 1010, 420],
                   fill=(38, 44, 66),
                   outline=(90, 100, 130))
    for key, colour, width_px in (
            ("cursor", (150, 150, 170), 1),
            ("centre", (240, 240, 245), 2)):
        path = [(90 + s[key][0] * sx,
                 60 + s[key][1] * sy)
                for s in req["samples"][::5]]
        if len(path) > 1:
            draw.line(path, fill=colour, width=width_px)
    for sg in req["suggestions"]:
        colour = _STATUS_COLOURS[sg["status"]]
        x = 90 + sg["target"][0] * sx
        y = 60 + sg["target"][1] * sy
        draw.ellipse([x - 8, y - 8, x + 8, y + 8],
                     outline=colour, width=2)
        if sg["status"] == "rejected":
            draw.line([x - 8, y - 8, x + 8, y + 8],
                      fill=colour, width=2)
        draw.text((x + 11, y - 6),
                  "%s %s %s" % (sg["id"], sg["label"],
                                 sg["status"]),
                  fill=colour)
    for sample in req["samples"][::30]:
        left, top, w, h = sample["crop"]
        draw.rectangle([90 + left * sx, 60 + top * sy,
                        90 + (left + w) * sx,
                        60 + (top + h) * sy],
                       outline=(120, 130, 160), width=1)
    total = max(st["duration_s"], 1e-9)
    for sg in req["suggestions"]:
        x0 = 90 + sg["start_s"] / total * 920
        x1 = 90 + sg["end_s"] / total * 920
        draw.rectangle([x0, 440, x1, 472],
                       fill=_STATUS_COLOURS[sg["status"]])
    # Framing preset thumbnail at right of the strip.
    fx, fy = 90, 492
    fw = 120.0
    fh = fw * req["canvas"][1] / req["canvas"][0]
    fh = min(fh, 110.0)
    fw = fh * req["canvas"][0] / req["canvas"][1]
    draw.rectangle([fx, fy, fx + fw, fy + fh],
                   fill=(70, 60, 110),
                   outline=(180, 180, 200))
    cx, cy, cw, ch = req["content_rect"]
    draw.rectangle([
        fx + cx / req["canvas"][0] * fw,
        fy + cy / req["canvas"][1] * fh,
        fx + (cx + cw) / req["canvas"][0] * fw,
        fy + (cy + ch) / req["canvas"][1] * fh],
        fill=(38, 44, 66), outline=(240, 240, 245))
    lines = [
        "preset %s canvas %dx%d content %gx%g "
        "background %s %.0f%% padding %gpx"
        % (req["preset"], req["canvas"][0],
           req["canvas"][1], cw, ch,
           st["background_kind"],
           100 * st["background_fraction"],
           req["padding_px"]),
        "zoom-coverage %.0f%% contained %.0f%% captions "
        "%.0f%% max %.2fx mean %.2fx acceptance %.0f%%"
        % (100 * st["zoom_coverage"],
           100 * st["containment"],
           100 * st["caption_coverage"],
           st["max_zoom_used"], st["mean_zoom"],
           100 * st["acceptance_rate"]),
        "teal accepted, amber edited, red rejected, "
        "grey pending; camera white, cursor grey",
        "suggestzoom sha %s" % req["sha256"][:16]]
    y = 500
    for line in lines:
        draw.text((250, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def suggestzoom_svg_text(title, events, duration_s,
                         **kwargs):
    """Suggestions/decisions/framing as SVG."""
    req = suggestzoom_compile(title, events,
                              duration_s, **kwargs)
    st = req["stats"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="560">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>',
             '<rect x="40" y="40" width="880" '
             'height="360" fill="#262c42"/>']
    sx, sy = 880.0 / req["width"], 360.0 / req["height"]
    for key, colour in (("cursor", "#9696aa"),
                        ("centre", "#f0f0f5")):
        points = " ".join(
            "%.1f,%.1f" % (40 + s[key][0] * sx,
                           40 + s[key][1] * sy)
            for s in req["samples"][::5])
        parts.append(
            '<polyline points="%s" fill="none" '
            'stroke="%s" stroke-width="2"/>'
            % (points, colour))
    for sg in req["suggestions"]:
        colour = _STATUS_HEX[sg["status"]]
        parts.append(
            '<circle cx="%.1f" cy="%.1f" r="8" '
            'fill="none" stroke="%s" stroke-width="2"/>'
            % (40 + sg["target"][0] * sx,
               40 + sg["target"][1] * sy, colour))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="%s" '
            'font-size="12">%s %s %s</text>'
            % (40 + sg["target"][0] * sx + 11,
               40 + sg["target"][1] * sy + 4,
               colour, sg["id"], sg["label"],
               sg["status"]))
    total = max(st["duration_s"], 1e-9)
    for sg in req["suggestions"]:
        x = 40 + sg["start_s"] / total * 880
        w = (sg["end_s"] - sg["start_s"]) / total * 880
        parts.append(
            '<rect x="%.1f" y="430" width="%.1f" '
            'height="26" fill="%s"/>'
            % (x, w, _STATUS_HEX[sg["status"]]))
    parts.append(
        '<text x="40" y="520" fill="#b4b4c3" '
        'font-size="13">suggestzoom %s: %.1fs, '
        '%d suggestions, accepted %d, edited %d, '
        'rejected %d, pending %d, preset %s, '
        'background %s %.0f%%, contained %.0f%%, '
        'captions %.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["suggestions"], st["accepted"],
           st["edited"], st["rejected"], st["pending"],
           st["preset"], st["background_kind"],
           100 * st["background_fraction"],
           100 * st["containment"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "zoom": d.get("zoom", 1.8),
            "max_zoom": d.get("max_zoom", 4.0),
            "lead_in_s": d.get("lead_in_s", 0.4),
            "hold_s": d.get("hold_s", 2.2),
            "typing_burst_keys": d.get(
                "typing_burst_keys", 5),
            "typing_gap_s": d.get("typing_gap_s", 0.6),
            "transition_s": d.get("transition_s", 0.35),
            "decisions": d.get("decisions"),
            "preset": d.get("preset", "16:9"),
            "padding_px": d.get("padding_px", 48),
            "background": d.get("background"),
            "captions": d.get("captions")}


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not str(board.get("name")
                       or "").strip():
        add("suggestzoom-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("suggestzoom-licence", "error",
            "licence %r is not MIT" % (d.get("licence"),),
            "declare MIT (OpenTape per listing); "
            "host stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = suggestzoom_compile(
            d.get("title"), d.get("events"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("suggestzoom-invalid-input", "error",
            str(exc),
            "declare events/decisions/framing the "
            "compiler can hold", "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"events": st["events"],
                 "suggestions": st["suggestions"],
                 "accepted": st["accepted"],
                 "edited": st["edited"],
                 "rejected": st["rejected"],
                 "pending": st["pending"],
                 "preset": st["preset"],
                 "duration_s": st["duration_s"],
                 "frames": st["frames"],
                 "sha256": proof["sha256"]}
        if st["no_events"]:
            add("suggestzoom-no-events", "error",
                "no events declared",
                "declare the event log", "tracked")
        elif st["no_suggestions"]:
            add("suggestzoom-no-suggestions", "error",
                "no click or typing burst suggested "
                "a zoom",
                "declare clicks/typing to suggest from",
                "suggested")
        elif st["no_active"]:
            add("suggestzoom-no-accepted", "error",
                "no suggestion accepted or edited; "
                "nothing zooms",
                "accept or edit at least one suggestion",
                "suggested")
        if st["unknown_decisions"]:
            add("suggestzoom-unknown-decision", "error",
                "decision(s) %s name no suggestion"
                % (st["unknown_decisions"],),
                "decide only suggested ids", "suggested")
        if st["outside_events"]:
            add("suggestzoom-event-outside", "error",
                "event(s) %s outside the frame"
                % (st["outside_events"],),
                "keep event positions in frame",
                "tracked")
        if st["active_frames"] \
                and st["containment"] < 0.9:
            add("suggestzoom-containment", "error",
                "segment target inside crop only %.0f%% "
                "of active frames"
                % (100 * st["containment"]),
                "lower the zoom or edit the target",
                "eased")
        if st["caption_coverage"] < 0.5:
            add("suggestzoom-caption-coverage", "error",
                "captions cover only %.0f%%"
                % (100 * st["caption_coverage"]),
                "caption at least half the clip",
                "captioned")
        if st["unlabelled"]:
            add("suggestzoom-unlabelled", "warning",
                "unlabelled action(s) %s"
                % (st["unlabelled"],),
                "label every click/key", "tracked")
        if st["pending"] >= 2:
            add("suggestzoom-pending-many", "warning",
                "%d suggestion(s) still pending a "
                "decision" % st["pending"],
                "accept, reject or edit every suggestion",
                "suggested")
        if st["suggestions"] and st["rejected"] \
                > st["accepted"] + st["edited"]:
            add("suggestzoom-rejected-most", "warning",
                "more suggestions rejected (%d) than "
                "kept (%d)"
                % (st["rejected"],
                   st["accepted"] + st["edited"]),
                "tune lead-in/hold or accept more",
                "suggested")
        if proof["zoom"] > 2.8:
            add("suggestzoom-excessive-zoom", "warning",
                "declared zoom reaches %.2fx"
                % proof["zoom"],
                "crop is very tight; pull back", "eased")
        if st["peak_speed_px_s"] > 2400:
            add("suggestzoom-fast-camera", "warning",
                "camera peak %.0fpx/s"
                % st["peak_speed_px_s"],
                "lengthen the transition", "eased")
        if proof["padding_px"] \
                > 0.12 * min(proof["canvas"]):
            add("suggestzoom-heavy-padding", "warning",
                "padding %.0fpx eats the %s canvas"
                % (proof["padding_px"], proof["preset"]),
                "shrink padding; show the screen",
                "framed")
        if st["background_fraction"] > 0.8:
            add("suggestzoom-background-dominant",
                "warning",
                "background is %.0f%% of the %s canvas"
                % (100 * st["background_fraction"],
                   proof["preset"]),
                "pick a preset closer to the source",
                "framed")
        if st["clamped_frames"]:
            add("suggestzoom-clamped-centre", "warning",
                "crop clamped off camera centre on "
                "%d frame(s)" % st["clamped_frames"],
                "keep targets in from the edges",
                "eased")
        if st["fast_captions"]:
            add("suggestzoom-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["longest_gap_s"] > 4.0:
            add("suggestzoom-idle-gap", "warning",
                "longest event gap %.2fs"
                % st["longest_gap_s"],
                "sample events or trim the stretch",
                "captioned")
        if st["out_of_order"]:
            add("suggestzoom-out-of-order", "warning",
                "%d event(s) out of time order"
                % st["out_of_order"],
                "sort the event list", "tracked")
        if st["duplicate_times"]:
            add("suggestzoom-duplicate-time", "warning",
                "%d duplicate event time(s)"
                % st["duplicate_times"],
                "one event per time", "tracked")
        if complete:
            if rendered != proof:
                add("suggestzoom-rendered-mismatch",
                    "error",
                    "rendered track differs from "
                    "suggestzoom_compile output",
                    "ship suggestzoom_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SUGGESTZOOM_STATUSES:
        add("suggestzoom-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("suggestzoom-output-failed", "error",
            "suggestzoom marked failed",
            "recompile the track; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "suggestzoom", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError(
            "suggestzoom bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "events": d.get("events"),
           "duration_s": d.get("duration_s")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def suggestzoom_plan(d):
    """Plan the suggested-zoom/framing gate. ``d`` is
    {"board": {"name"}, "licence": "MIT", "title",
    "events", "duration_s", "fps", "width", "height",
    "zoom", "max_zoom", "lead_in_s", "hold_s",
    "typing_burst_keys", "typing_gap_s",
    "transition_s", "decisions", "preset",
    "padding_px", "background", "captions",
    "rendered": <suggestzoom_compile output>,
    "status", "accepted": [...]}. Ready needs zero
    errors AND completeness AND verification."""
    return _gate_plan("suggestzoom", _normalise,
                      _evaluate, d)


def suggestzoom_check(plan):
    """Validate a :func:`suggestzoom_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("suggestzoom", "a", _evaluate,
                       suggestzoom_coverage, plan)


def suggestzoom_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(suggestzoom_check,
                        suggestzoom_text, plan)


def suggestzoom_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("suggestzoom",
                      suggestzoom_check, plan)


def suggestzoom_coverage():
    """The seven suggested-zoom/framing guarantees,
    all enforced, plus honest pipeline coverage: this
    module suggests segments from clicks/typing,
    applies accept/reject/edit decisions, frames the
    preset canvas with its background, eases the
    camera, clamps the crop and compiles
    chapters/manifest itself; the OpenTape recorder
    host that inspired the shape and any MP4 render
    stay outside."""
    return _gate_coverage(SUGGESTZOOM_GUARANTEES, [
        ("declared", "covered", "board, MIT licence"),
        ("tracked", "covered", "event log declared"),
        ("suggested", "covered",
         "accept/reject/edit decisions"),
        ("framed", "covered",
         "preset canvas, padding, background"),
        ("eased", "covered",
         "smoothstep camera, clamped crop"),
        ("captioned", "covered",
         "coverage, reading speed"),
        ("rendered", "covered",
         "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    events, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة كما
    هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "suggestzoom needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("events") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "suggestzoom needs rendered, or "
                "title+events+duration_s")
        bundle["rendered"] = suggestzoom_compile(
            bundle["title"], bundle["events"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = suggestzoom_report(
        suggestzoom_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة التكبير المقترح والإطار: النقرات "
        "ودفعات الكتابة تقترح مقاطع تكبير بمهلة "
        "دخول وثبات وتُدمج المتداخلة، وكل مقترح "
        "ينتظر قرار قبول أو رفض أو تحرير معلن "
        "والمقبول والمحرَّر وحدهما يقودان الكاميرا، "
        "والناتج مؤطَّر على لوحة preset بحشوة "
        "وخلفية معلنة (تدرّج أو لون أو صورة) "
        "والمركز والتكبير ينعمان والقصّ محصور، "
        "والمقاطع والمسار والاحتواء وتغطية "
        "التعليقات تُقاس، وورقة PNG وخريطة SVG "
        "وفصول وبيان قبل الشحن",
        "board{name}, licence, title, events, "
        "duration_s, fps?, width?, height?, zoom?, "
        "max_zoom?, lead_in_s?, hold_s?, "
        "typing_burst_keys?, typing_gap_s?, "
        "transition_s?, decisions?, preset?, "
        "padding_px?, background?, captions?, "
        "rendered? | title+events+duration_s, "
        "accepted?"),
}
