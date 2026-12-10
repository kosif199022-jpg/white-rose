"""بوابة الأهداف المسمّاة بإمكانية الوصول
(film.a11ytarget).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``a11ytarget`` في القلم الحي (run 104):
النيّات (نقر/كتابة/تمرير) تشير إلى هدفها باسم
إمكانية الوصول (+ دور اختياري) مقابل شجرة عناصر
معلنة تحمل الاسم والدور والمستطيل والتفعيل
والظهور ومصدر العنوان؛ المطابقة الدقيقة الواحدة
تُحلّ، وتعددها غموض، وانعدامها بلا حل، والأهداف
المعطّلة/المخفية والأسماء المكررة عبر الأدوار
والأهداف دون حد WCAG 2.5.8 ‏(24px) تُسمّى.
قصّ الكاميرا يُفتّ على الهدف المحلول زائد الحشو
محصورًا بسقف التكبير وداخل الإطار، وينتقل
بتنعيم smoothstep بين النيّات ويخرج للإطار
الكامل في الفجوات، واحتواء الهدف أثناء الثبات
ومسافة الكاميرا وذروة سرعتها وتغطية التعليقات
تُقاس، وورقة PNG وخريطة SVG وفصول وبيان
تُجمَّع حتميًا وتُهشَّم. نموذج agentcut مدروس
منها (رخصته للتحقق كما دوّنها القلم: العقد
``contract-only`` فقط؛ المضيف نفسه غير مضمّن
ولا أي رندر MP4) — عقد فقط، لا مضيف ولا كود
منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.elemzoom`` نقاط النقر تُحلّ لأصغر عنصر
مكتشف حاوٍ لها، و``film.clickblock`` كتل تكبير
من النقرات، و``film.settlezoom`` استقرارات
المؤشر تصير مفتاحية؛ لا شيء قبلها أشار إلى
الهدف باسم إمكانية الوصول ودوره مقابل شجرة
معلنة مع تسمية الغامض وغير المحلول والمعطّل.

- :func:`a11ytarget_compile` حلّ النيّات بالأسماء
  وكاميرا الهدف وقياس الاحتواء.
- :func:`a11ytarget_at` الكاميرا والهدف عند زمن.
- :func:`a11ytarget_png_bytes` ورقة اتصال PNG.
- :func:`a11ytarget_svg_text` خريطة العناصر SVG.
- :func:`a11ytarget_chapters_text` فصول النيّات.
- :func:`a11ytarget_manifest_text` بيان الحلّ
  والكاميرا.
- البوابة ``a11ytarget_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, elements, intents, duration_s, fps,
  width, height, pad_px, max_zoom, transition_s,
  hold_s, min_target_px, captions, rendered,
  status, accepted} بست ضمانات. الإعفاءات بكود
  دقيق + سبب.

حد صريح: مضيف agentcut وأي رندر MP4 يبقون
خارجًا؛ البوابة تحلّ على الشجرة المعلنة هنا
محليًا وتحكم عليها، ولا تقرأ شجرة نظام حقيقية.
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

CAPABILITY = "film.a11ytarget"

A11YTARGET_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (agentcut licence-to-verify; "
     "host stays outside, no code copied)"),
    ("named", "declared accessibility-tree elements "
     "carry name, role, rect, enabled/visible and "
     "label source; unlabelled, duplicate-name and "
     "small-target elements named"),
    ("resolved", "each click/type/hover intent "
     "references its target BY accessibility name "
     "(+ optional role): exact match resolves, "
     "multiple matches are ambiguous, none is "
     "unresolved, disabled/hidden targets named"),
    ("framed", "camera crop fits the resolved "
     "target plus padding, clamped in frame, "
     "smoothstep transitions between intents and "
     "zoom-out in gaps; per-frame target "
     "containment, travel/peak measured"),
    ("captioned", "caption coverage and reading "
     "speed measured; unlabelled intents named"),
    ("rendered", "contact sheet, SVG map, "
     "chapters and manifest compiled "
     "deterministically and hashed; tampered "
     "blocks"),
)
A11YTARGET_STATUSES = ("completed", "failed")
A11YTARGET_MAX_ELEMENTS = 16384
A11YTARGET_MAX_INTENTS = 16384
A11YTARGET_ACTIONS = ("click", "type", "hover")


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


def _parse_elements(elements, width, height,
                    min_target_px):
    if not isinstance(elements, list):
        raise ValueError("elements must be a list")
    if len(elements) > A11YTARGET_MAX_ELEMENTS:
        raise ValueError("too many elements")
    parsed = []
    for index, raw in enumerate(elements):
        if not isinstance(raw, dict):
            raise ValueError("element must be a dict")
        rect = raw.get("rect")
        if rect is None:
            rect = [raw.get("x"), raw.get("y"),
                    raw.get("w", raw.get("width")),
                    raw.get("h", raw.get("height"))]
        if not isinstance(rect, (list, tuple)) \
                or len(rect) != 4:
            raise ValueError(
                "element rect must be [x, y, w, h]")
        x, y, w, h = (_num(v, "element rect")
                      for v in rect)
        if w <= 0 or h <= 0:
            raise ValueError("element rect w/h > 0")
        parsed.append({
            "id": "el-%d" % (index + 1),
            "index": index,
            "name": str(raw.get("name") or "").strip(),
            "role": str(raw.get("role") or "")
            .strip().lower(),
            "rect": [round(x, 3), round(y, 3),
                     round(w, 3), round(h, 3)],
            "centre": [round(x + w / 2.0, 3),
                       round(y + h / 2.0, 3)],
            "enabled": bool(raw.get("enabled", True)),
            "visible": bool(raw.get("visible", True)),
            "label_source": str(
                raw.get("label_source",
                        raw.get("source")) or "").strip(),
            "inside": 0 <= x and 0 <= y
            and x + w <= width and y + h <= height,
            "small": w < min_target_px
            or h < min_target_px})
    return parsed


def _duplicates(parsed):
    roles_by_name, pair_counts = {}, {}
    for el in parsed:
        if el["name"]:
            roles_by_name.setdefault(
                el["name"], set()).add(el["role"])
            key = (el["name"], el["role"])
            pair_counts[key] = pair_counts.get(key, 0) + 1
    names = sorted(name for name, roles
                   in roles_by_name.items()
                   if len(roles) > 1)
    pairs = sorted("%s/%s" % key
                   for key, count in pair_counts.items()
                   if count > 1)
    return names, pairs


def _parse_intents(intents, duration, parsed):
    if not isinstance(intents, list):
        raise ValueError("intents must be a list")
    if len(intents) > A11YTARGET_MAX_INTENTS:
        raise ValueError("too many intents")
    out, out_of_order, prev_t = [], 0, None
    for index, raw in enumerate(intents):
        if not isinstance(raw, dict):
            raise ValueError("intent must be a dict")
        t = _num(raw.get("t_s", raw.get("t")),
                 "intent t_s")
        target = str(raw.get("target",
                             raw.get("name"))
                     or "").strip()
        role = str(raw.get("role") or "").strip().lower()
        action = str(raw.get("action") or "click") \
            .strip().lower()
        if action not in A11YTARGET_ACTIONS:
            raise ValueError(
                "intent action %r unknown" % action)
        if t < 0 or t > duration:
            raise ValueError("intent time invalid")
        if prev_t is not None and t < prev_t:
            out_of_order += 1
        prev_t = t
        matches = [el for el in parsed
                   if target and el["name"] == target
                   and (not role or el["role"] == role)]
        if len(matches) == 1:
            status, chosen = "resolved", matches[0]
        elif len(matches) > 1:
            status, chosen = "ambiguous", None
        else:
            status, chosen = "unresolved", None
        out.append({
            "id": "in-%d" % (index + 1), "index": index,
            "t_s": round(t, 6), "target": target,
            "role": role, "action": action,
            "caption": str(raw.get("caption",
                                   raw.get("label"))
                           or "").strip(),
            "status": status,
            "match_ids": [el["id"] for el in matches],
            "element_id": chosen["id"] if chosen else None,
            "disabled_target": bool(chosen) and not (
                chosen["enabled"] and chosen["visible"])})
    return out, out_of_order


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


class _TargetCamera:
    """Smoothstep keyframe camera: full frame in
    gaps, target+pad crop during each hold."""

    def __init__(self, width, height, aspect,
                 pad_px, max_zoom, transition_s,
                 hold_s, duration):
        self.width, self.height = width, height
        self.aspect, self.pad_px = aspect, pad_px
        self.max_zoom = max_zoom
        self.transition_s, self.hold_s = \
            transition_s, hold_s
        self.duration = duration
        self.full = (width / 2.0, height / 2.0, width)
        self.keyframes = [(0.0, self.full)]
        self.segments = []

    def add_intent(self, intent, el):
        x, y, w, h = el["rect"]
        desired = max(w + 2.0 * self.pad_px,
                      (h + 2.0 * self.pad_px)
                      * self.aspect)
        crop_w = min(self.width,
                     max(self.width / self.max_zoom,
                         desired))
        crop_h = crop_w / self.aspect
        cx = min(max(el["centre"][0], crop_w / 2.0),
                 self.width - crop_w / 2.0)
        cy = min(max(el["centre"][1], crop_h / 2.0),
                 self.height - crop_h / 2.0)
        start = intent["t_s"]
        end = min(self.duration, start + self.hold_s)
        self.segments.append({
            "id": "seg-%d" % (len(self.segments) + 1),
            "intent_id": intent["id"],
            "element_id": el["id"],
            "start_s": round(start, 6),
            "end_s": round(end, 6),
            "action": intent["action"],
            "target": intent["target"],
            "role": el["role"],
            "caption": intent["caption"],
            "centre": [round(cx, 3), round(cy, 3)],
            "crop_w": round(crop_w, 3),
            "zoom": round(self.width / crop_w, 6),
            "desired_zoom": round(
                self.width / min(self.width, desired), 6)})
        before = start - self.transition_s
        self.keyframes.append(
            (max(0.0, before),
             self.keyframes[-1][1]
             if self.keyframes[-1][0] >= before
             else self.full))
        state = (cx, cy, crop_w)
        self.keyframes.append((start, state))
        self.keyframes.append((end, state))
        if end + self.transition_s <= self.duration:
            self.keyframes.append(
                (end + self.transition_s, self.full))

    def finish(self):
        ordered = sorted(self.keyframes,
                         key=lambda k: k[0])
        deduped = []
        for t_key, state in ordered:
            if deduped and abs(
                    deduped[-1][0] - t_key) < 1e-9:
                deduped[-1] = (t_key, state)
            else:
                deduped.append((t_key, state))
        self.keyframes = deduped
        return self

    def at(self, t):
        if t <= self.keyframes[0][0]:
            return self.keyframes[0][1]
        for pos in range(1, len(self.keyframes)):
            t1, state1 = self.keyframes[pos]
            if t <= t1:
                t0, state0 = self.keyframes[pos - 1]
                span = max(t1 - t0, 1e-9)
                u = min(1.0, max(0.0, (t - t0) / span))
                u = u * u * (3.0 - 2.0 * u)
                return (
                    state0[0]
                    + (state1[0] - state0[0]) * u,
                    state0[1]
                    + (state1[1] - state0[1]) * u,
                    math.exp(math.log(state0[2])
                             + (math.log(state1[2])
                                - math.log(state0[2]))
                             * u))
        return self.keyframes[-1][1]


def a11ytarget_compile(title, elements, intents,
                       duration_s, fps=30, width=1920,
                       height=1080, pad_px=260,
                       max_zoom=2.4, transition_s=0.8,
                       hold_s=1.2, min_target_px=24,
                       captions=None):
    """Compile accessibility-named click targets:
    intents reference targets BY name (+ optional
    role) against the declared tree; the crop fits
    each resolved target plus pad, smoothsteps
    between intents and zooms out in gaps.
    Structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("a11ytarget title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    pad_px = _num(pad_px, "pad_px")
    max_zoom = _num(max_zoom, "max_zoom")
    transition_s = _num(transition_s, "transition_s")
    hold_s = _num(hold_s, "hold_s")
    min_target_px = _num(min_target_px,
                         "min_target_px")
    if duration <= 0 or fps <= 0 or width <= 0 \
            or height <= 0:
        raise ValueError("duration/fps/width/height > 0")
    if pad_px < 0 or max_zoom < 1.0:
        raise ValueError("pad_px >= 0, max_zoom >= 1")
    if transition_s < 0 or hold_s <= 0:
        raise ValueError(
            "transition_s >= 0, hold_s > 0")
    if min_target_px <= 0:
        raise ValueError("min_target_px > 0")
    parsed = _parse_elements(elements, width, height,
                             min_target_px)
    duplicate_names, duplicate_pairs = _duplicates(parsed)
    declared, out_of_order = _parse_intents(
        intents, duration, parsed)
    ordered = sorted(declared, key=lambda e: (
        e["t_s"], e["index"]))
    by_id = {el["id"]: el for el in parsed}
    aspect = width / height
    frames = int(round(duration * fps))
    dt = 1.0 / fps
    camera = _TargetCamera(
        width, height, aspect, pad_px, max_zoom,
        transition_s, hold_s, duration)
    for intent in ordered:
        if intent["status"] == "resolved":
            camera.add_intent(
                intent, by_id[intent["element_id"]])
    camera.finish()
    segments = camera.segments
    track, ratios = [], []
    travel = peak_speed = 0.0
    prev = None
    contained = counted = 0
    for frame in range(frames + 1):
        t = frame * dt
        cx, cy, crop_w = camera.at(min(t, duration))
        crop_h = crop_w / aspect
        left = min(max(cx - crop_w / 2.0, 0.0),
                   width - crop_w)
        top = min(max(cy - crop_h / 2.0, 0.0),
                  height - crop_h)
        active = None
        for seg in segments:
            if seg["start_s"] <= t <= seg["end_s"]:
                active = seg
                break
        if active is not None:
            ex, ey, ew, eh = \
                by_id[active["element_id"]]["rect"]
            counted += 1
            if left <= ex and top <= ey \
                    and ex + ew <= left + crop_w \
                    and ey + eh <= top + crop_h:
                contained += 1
        ratios.append(crop_w * crop_h
                      / (width * height))
        if prev is not None:
            step = math.hypot(cx - prev[0],
                              cy - prev[1])
            travel += step
            peak_speed = max(peak_speed, step * fps)
        prev = (cx, cy)
        track.append({
            "frame": frame, "t": round(t, 6),
            "zoom": round(width / crop_w, 6),
            "centre": [round(cx, 3), round(cy, 3)],
            "crop": [round(left, 3), round(top, 3),
                     round(crop_w, 3),
                     round(crop_h, 3)],
            "segment": active["id"] if active else None,
            "target": active["target"]
            if active else None})
    spans, caption_coverage, fast = _captions(
        captions, duration)
    longest_gap, last_t = 0.0, 0.0
    for intent in ordered:
        longest_gap = max(longest_gap,
                          intent["t_s"] - last_t)
        last_t = intent["t_s"]
    if ordered:
        longest_gap = max(longest_gap,
                          duration - last_t)
    stats = {
        "elements": len(parsed),
        "intents": len(declared),
        "resolved": sum(1 for e in declared
                        if e["status"] == "resolved"),
        "ambiguous": [e["id"] for e in declared
                      if e["status"] == "ambiguous"],
        "unresolved": [e["id"] for e in declared
                       if e["status"] == "unresolved"],
        "disabled_targets": [
            e["id"] for e in declared
            if e["disabled_target"]],
        "duplicate_names": duplicate_names,
        "duplicate_name_roles": duplicate_pairs,
        "small_targets": [el["id"] for el in parsed
                          if el["small"]],
        "unlabelled_elements": [
            el["id"] for el in parsed
            if not el["name"] or not el["label_source"]],
        "unlabelled_intents": [
            e["id"] for e in declared if not e["caption"]],
        "outside_elements": [
            el["id"] for el in parsed if not el["inside"]],
        "actions": {action: sum(
            1 for e in declared
            if e["action"] == action)
            for action in A11YTARGET_ACTIONS},
        "duration_s": round(duration, 6),
        "frames": frames,
        "segments": len(segments),
        "containment": round(contained / counted, 6)
        if counted else 0.0,
        "contained_frames": contained,
        "counted_frames": counted,
        "crop_area_ratio": round(
            sum(ratios) / len(ratios), 6)
        if ratios else 1.0,
        "max_zoom_used": round(max(
            (s["zoom"] for s in track), default=1.0), 6),
        "mean_zoom": round(sum(
            s["zoom"] for s in track) / len(track), 6)
        if track else 1.0,
        "camera_travel_px": round(travel, 3),
        "peak_speed_px_s": round(peak_speed, 3),
        "longest_gap_s": round(longest_gap, 6),
        "caption_coverage": caption_coverage,
        "fast_captions": fast,
        "out_of_order": out_of_order,
        "no_elements": not parsed,
        "no_intents": not declared}
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "pad_px": pad_px, "max_zoom": max_zoom,
        "transition_s": transition_s, "hold_s": hold_s,
        "min_target_px": min_target_px,
        "frames": frames,
        "declared_elements": parsed,
        "declared_intents": declared,
        "samples": track, "segments": segments,
        "captions": spans, "stats": stats}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def a11ytarget_at(title, elements, intents, duration_s,
                  time_s, **kwargs):
    """Camera + active named target at ``time_s``."""
    req = a11ytarget_compile(title, elements, intents,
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
            "segment": sample["segment"],
            "target": sample["target"]}


def a11ytarget_chapters_text(title, elements, intents,
                             duration_s, **kwargs):
    """One chapter line per resolved intent."""
    req = a11ytarget_compile(title, elements, intents,
                             duration_s, **kwargs)
    lines = [
        "%s %.3f..%.3f %s %s/%s %s"
        % (s["id"], s["start_s"], s["end_s"],
           s["action"], s["target"], s["role"],
           s["caption"] or "unlabelled")
        for s in req["segments"]]
    return "\n".join(lines) + ("\n" if lines else "")


def a11ytarget_manifest_text(title, elements, intents,
                             duration_s, **kwargs):
    """Resolution/camera manifest."""
    req = a11ytarget_compile(title, elements, intents,
                             duration_s, **kwargs)
    st = req["stats"]
    lines = ["# a11ytarget %s %.3fs %d frames "
             "%d elements %d intents resolved %d "
             "ambiguous %d unresolved %d contained "
             "%.0f%% max %.2fx captions %.0f%% sha %s"
             % (req["title"], st["duration_s"],
                st["frames"], st["elements"],
                st["intents"], st["resolved"],
                len(st["ambiguous"]),
                len(st["unresolved"]),
                100 * st["containment"],
                st["max_zoom_used"],
                100 * st["caption_coverage"],
                req["sha256"][:16])]
    for intent in req["declared_intents"]:
        lines.append(
            "intent %s %.3fs %s %s/%s %s matches %s"
            % (intent["id"], intent["t_s"],
               intent["action"], intent["target"],
               intent["role"] or "any",
               intent["status"],
               ",".join(intent["match_ids"]) or "none"))
    lines.append(
        "camera travel %.0fpx peak %.0fpx/s "
        "duplicate-names %s small %s disabled %s"
        % (st["camera_travel_px"],
           st["peak_speed_px_s"],
           ",".join(st["duplicate_names"]) or "none",
           ",".join(st["small_targets"]) or "none",
           ",".join(st["disabled_targets"]) or "none"))
    return "\n".join(lines) + "\n"


_COLOURS = [(95, 209, 201), (232, 179, 75),
            (168, 110, 220), (120, 210, 130)]
_COLOURS_HEX = ["#5fd1c9", "#e8b34b",
                "#a86edc", "#78d282"]


def a11ytarget_png_bytes(title, elements, intents,
                         duration_s, **kwargs):
    """Contact sheet: named elements + crops."""
    from PIL import Image, ImageDraw
    req = a11ytarget_compile(title, elements, intents,
                             duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "a11ytarget %s: %.1fs %d elements "
              "%d intents resolved %d contained %.0f%%"
              % (req["title"], st["duration_s"],
                 st["elements"], st["intents"],
                 st["resolved"],
                 100 * st["containment"]),
              fill=(240, 240, 245))
    sx, sy = 920.0 / req["width"], 360.0 / req["height"]
    draw.rectangle([90, 60, 1010, 420],
                   fill=(38, 44, 66),
                   outline=(90, 100, 130))
    for pos, el in enumerate(req["declared_elements"]):
        colour = _COLOURS[pos % len(_COLOURS)]
        x, y, w, h = el["rect"]
        draw.rectangle(
            [90 + x * sx, 60 + y * sy,
             90 + (x + w) * sx, 60 + (y + h) * sy],
            outline=colour, width=2)
        draw.text((90 + x * sx + 4, 60 + y * sy + 4),
                  "%s %s/%s" % (el["id"], el["name"],
                                 el["role"]),
                  fill=colour)
    for sample in req["samples"][::15]:
        left, top, w, h = sample["crop"]
        draw.rectangle([90 + left * sx, 60 + top * sy,
                        90 + (left + w) * sx,
                        60 + (top + h) * sy],
                       outline=(240, 240, 245), width=1)
    total = max(st["duration_s"], 1e-9)
    for pos, seg in enumerate(req["segments"]):
        x0 = 90 + seg["start_s"] / total * 920
        x1 = 90 + seg["end_s"] / total * 920
        draw.rectangle([x0, 440, x1, 472],
                       fill=_COLOURS[pos % len(_COLOURS)])
        draw.text((x0 + 4, 448), seg["id"],
                  fill=(20, 20, 28))
    lines = [
        "ambiguous %d unresolved %d disabled %d "
        "small %d captions %.0f%% max %.2fx mean %.2fx"
        % (len(st["ambiguous"]), len(st["unresolved"]),
           len(st["disabled_targets"]),
           len(st["small_targets"]),
           100 * st["caption_coverage"],
           st["max_zoom_used"], st["mean_zoom"]),
        "duplicate names %s"
        % (", ".join(st["duplicate_names"]) or "none"),
        "camera travel %.0fpx peak %.0fpx/s"
        % (st["camera_travel_px"],
           st["peak_speed_px_s"]),
        "a11ytarget sha %s" % req["sha256"][:16]]
    y = 500
    for line in lines:
        draw.text((30, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def a11ytarget_svg_text(title, elements, intents,
                        duration_s, **kwargs):
    """Named elements + segments as SVG."""
    req = a11ytarget_compile(title, elements, intents,
                             duration_s, **kwargs)
    st = req["stats"]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="560">',
             '<rect width="100%" height="100%" '
             'fill="#181820"/>',
             '<rect x="40" y="40" width="880" '
             'height="360" fill="#262c42"/>']
    sx, sy = 880.0 / req["width"], 360.0 / req["height"]
    for pos, el in enumerate(req["declared_elements"]):
        colour = _COLOURS_HEX[pos % len(_COLOURS_HEX)]
        x, y, w, h = el["rect"]
        parts.append(
            '<rect x="%.1f" y="%.1f" width="%.1f" '
            'height="%.1f" fill="none" stroke="%s" '
            'stroke-width="2"/>'
            % (40 + x * sx, 40 + y * sy, w * sx,
               h * sy, colour))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="%s" '
            'font-size="12">%s %s/%s</text>'
            % (40 + x * sx + 4, 40 + y * sy + 14,
               colour, el["id"], el["name"],
               el["role"]))
    total = max(st["duration_s"], 1e-9)
    for pos, seg in enumerate(req["segments"]):
        x = 40 + seg["start_s"] / total * 880
        w = (seg["end_s"] - seg["start_s"]) / total * 880
        parts.append(
            '<rect x="%.1f" y="430" width="%.1f" '
            'height="26" fill="%s"/>'
            % (x, w,
               _COLOURS_HEX[pos % len(_COLOURS_HEX)]))
    parts.append(
        '<text x="40" y="520" fill="#b4b4c3" '
        'font-size="13">a11ytarget %s: %.1fs, '
        '%d elements, %d intents, resolved %d, '
        'contained %.0f%%, captions %.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["elements"], st["intents"],
           st["resolved"], 100 * st["containment"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "pad_px": d.get("pad_px", 260),
            "max_zoom": d.get("max_zoom", 2.4),
            "transition_s": d.get("transition_s", 0.8),
            "hold_s": d.get("hold_s", 1.2),
            "min_target_px": d.get("min_target_px", 24),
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
        add("a11ytarget-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("a11ytarget-licence", "error",
            "licence %r is not contract-only"
            % (d.get("licence"),),
            "declare contract-only until the agentcut "
            "licence is verified; host stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = a11ytarget_compile(
            d.get("title"), d.get("elements"),
            d.get("intents"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("a11ytarget-invalid-input", "error",
            str(exc),
            "declare elements/intents the compiler "
            "can hold", "named")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"elements": st["elements"],
                 "intents": st["intents"],
                 "resolved": st["resolved"],
                 "duration_s": st["duration_s"],
                 "frames": st["frames"],
                 "sha256": proof["sha256"]}
        if st["no_elements"]:
            add("a11ytarget-no-elements", "error",
                "no accessibility elements declared",
                "declare the accessibility tree",
                "named")
        if st["no_intents"]:
            add("a11ytarget-no-intents", "error",
                "no click intents declared",
                "declare named intents", "resolved")
        if st["unresolved"]:
            add("a11ytarget-unresolved", "error",
                "intent(s) match no element: %s"
                % (st["unresolved"],),
                "fix the accessibility name/role",
                "resolved")
        if st["ambiguous"]:
            add("a11ytarget-ambiguous", "error",
                "intent(s) match several elements: %s"
                % (st["ambiguous"],),
                "add a role or rename duplicates",
                "resolved")
        if st["disabled_targets"]:
            add("a11ytarget-disabled-target", "error",
                "intent(s) target disabled/hidden "
                "element(s): %s"
                % (st["disabled_targets"],),
                "enable/show the target first",
                "resolved")
        if st["outside_elements"]:
            add("a11ytarget-element-outside", "error",
                "element(s) outside the frame: %s"
                % (st["outside_elements"],),
                "keep element rects in frame", "named")
        if st["resolved"] and st["containment"] < 0.9:
            add("a11ytarget-containment", "error",
                "target inside crop only %.0f%% of "
                "hold frames"
                % (100 * st["containment"]),
                "raise pad/max_zoom or slow "
                "transitions", "framed")
        if st["caption_coverage"] < 0.5:
            add("a11ytarget-caption-coverage", "error",
                "captions cover only %.0f%%"
                % (100 * st["caption_coverage"]),
                "caption at least half the clip",
                "captioned")
        if st["unlabelled_elements"] \
                or st["unlabelled_intents"]:
            add("a11ytarget-unlabelled", "warning",
                "unlabelled element(s) %s intent(s) %s"
                % (st["unlabelled_elements"],
                   st["unlabelled_intents"]),
                "give every element a name + label "
                "source and every intent a caption",
                "named")
        if st["small_targets"]:
            add("a11ytarget-small-target", "warning",
                "target(s) under %.0fpx (WCAG 2.5.8): %s"
                % (proof["min_target_px"],
                   st["small_targets"]),
                "enlarge targets to at least 24x24",
                "named")
        if st["duplicate_names"]:
            add("a11ytarget-duplicate-name", "warning",
                "name(s) used across roles: %s"
                % (st["duplicate_names"],),
                "intents must carry a role for these",
                "named")
        if st["max_zoom_used"] > 2.8:
            add("a11ytarget-excessive-zoom", "warning",
                "camera zoom reaches %.2fx"
                % st["max_zoom_used"],
                "raise pad_px; crop is very tight",
                "framed")
        if st["peak_speed_px_s"] > 2400:
            add("a11ytarget-fast-camera", "warning",
                "camera peak %.0fpx/s"
                % st["peak_speed_px_s"],
                "lengthen transition_s; camera whips",
                "framed")
        if st["fast_captions"]:
            add("a11ytarget-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["longest_gap_s"] > 4.0:
            add("a11ytarget-idle-gap", "warning",
                "longest no-intent gap %.2fs"
                % st["longest_gap_s"],
                "trim the idle stretch or add an "
                "intent", "captioned")
        if st["out_of_order"]:
            add("a11ytarget-out-of-order", "warning",
                "%d intent(s) out of time order"
                % st["out_of_order"],
                "sort the intent log", "resolved")
        if complete:
            if rendered != proof:
                add("a11ytarget-rendered-mismatch",
                    "error",
                    "rendered targets differ from "
                    "a11ytarget_compile output",
                    "ship a11ytarget_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in A11YTARGET_STATUSES:
        add("a11ytarget-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("a11ytarget-output-failed", "error",
            "a11ytarget marked failed",
            "recompile the targets; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "a11ytarget", raw, accepted,
        errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError(
            "a11ytarget bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "elements": d.get("elements"),
           "intents": d.get("intents"),
           "duration_s": d.get("duration_s")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def a11ytarget_plan(d):
    """Plan the accessibility-named target gate.
    ``d`` is {"board": {"name"}, "licence":
    "contract-only", "title", "elements",
    "intents", "duration_s", "fps", "width",
    "height", "pad_px", "max_zoom",
    "transition_s", "hold_s", "min_target_px",
    "captions", "rendered": <a11ytarget_compile
    output>, "status", "accepted": [...]}. Ready
    needs zero errors AND completeness AND
    verification."""
    return _gate_plan("a11ytarget", _normalise,
                      _evaluate, d)


def a11ytarget_check(plan):
    """Validate an :func:`a11ytarget_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("a11ytarget", "a", _evaluate,
                       a11ytarget_coverage, plan)


def a11ytarget_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(a11ytarget_check,
                        a11ytarget_text, plan)


def a11ytarget_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("a11ytarget", a11ytarget_check,
                      plan)


def a11ytarget_coverage():
    """The six accessibility-target guarantees, all
    enforced, plus honest pipeline coverage: this
    module resolves intents by accessibility
    name/role against the declared tree, frames
    each resolved target, measures containment
    and compiles chapters/manifest itself; the
    agentcut host that inspired the shape and
    any MP4 render stay outside."""
    return {"total": len(A11YTARGET_GUARANTEES),
            "enforced": len(A11YTARGET_GUARANTEES),
            "guarantees": [g[0] for g in
                           A11YTARGET_GUARANTEES],
            "pipeline": [
                {"stage": "declared",
                 "status": "covered",
                 "note": "board, contract-only licence"},
                {"stage": "named",
                 "status": "covered",
                 "note": "accessibility tree declared"},
                {"stage": "resolved",
                 "status": "covered",
                 "note": "exact name/role resolution"},
                {"stage": "framed",
                 "status": "covered",
                 "note": "target+pad crop, containment"},
                {"stage": "captioned",
                 "status": "covered",
                 "note": "coverage, reading speed"},
                {"stage": "rendered",
                 "status": "covered",
                 "note": "sheet, SVG, chapters, "
                         "manifest"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    elements, intents, duration_s} فيُجمَّع البناء
    هنا (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "a11ytarget needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("elements") is None \
                or bundle.get("intents") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "a11ytarget needs rendered, or "
                "title+elements+intents+duration_s")
        bundle["rendered"] = a11ytarget_compile(
            bundle["title"], bundle["elements"],
            bundle["intents"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = a11ytarget_report(a11ytarget_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة الأهداف المسمّاة بإمكانية الوصول: "
        "النيّات (نقر/كتابة/تمرير) تشير إلى هدفها "
        "باسم إمكانية الوصول ودوره الاختياري مقابل "
        "شجرة عناصر معلنة، فالمطابقة الدقيقة تُحلّ "
        "وتعددها غموض وانعدامها بلا حل والمعطّل "
        "والمخفي والمكرر عبر الأدوار ودون 24px "
        "يُسمّى، وقصّ الكاميرا يُفتّ على الهدف زائد "
        "الحشو وينتقل بتنعيم بين النيّات ويخرج "
        "للإطار الكامل في الفجوات، والاحتواء "
        "والتعليقات تُقاس، وورقة PNG وخريطة SVG "
        "وفصول وبيان قبل الشحن",
        "board{name}, licence, title, elements, "
        "intents, duration_s, fps?, width?, height?, "
        "pad_px?, max_zoom?, transition_s?, hold_s?, "
        "min_target_px?, captions?, rendered? | "
        "title+elements+intents+duration_s, accepted?"),
}
