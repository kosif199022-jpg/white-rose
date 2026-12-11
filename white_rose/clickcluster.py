"""بوابة تكبير عنقود النقرات والتهدئة
(film.clickcluster).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``clickcluster`` في القلم الحي (run 107):
التكبير لا ينطلق من كل نقرة، بل فقط عند عتبة
مكانية-زمنية — عدد كافٍ من النقرات داخل نافذة
زمنية وداخل نصف قطر من مركزها، أو دفعة كتابة
سريعة — والنقرات دون العتبة تُهمَل وتُعدّ. كل
انطلاق يفتح حلقة تكبير بمدة ثبات على الهدف،
والتمرير (scroll) يفرض تصغيرًا وينهي الحلقة
مبكرًا، وبعد انتهاء الحلقة تمنع نافذة تهدئة
(cooldown) إعادة الانطلاق فتُكبَت المحاولات
المؤهلة وتُعدّ وتُسمّى بدل إعادة التكبير.
المركز يتبع الهدف بنابض من الدرجة الثانية
(صلابة ونسبة تخميد) يُكامَل إطارًا إطارًا،
والتكبير يتحرك في فضاء اللوغاريتم نحو تكبير
الحلقة (1.0 خارجها)، والقصّ محصور داخل
الإطار. الحلقات وتغطية التكبير والمسار وذروة
السرعة والاحتواء وتغطية التعليقات وسرعتها
تُقاس، وورقة PNG وخريطة SVG وفصول وبيان
تُجمَّع حتميًا وتُهشَّم. نموذج im45145v/Booya
مدروس منها (MIT per dev.to post 2026-11-01 كما
دوّنه القلم؛ المضيف نفسه غير مضمّن ولا أي رندر
MP4) — عقد فقط، لا مضيف ولا كود منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.clickblock`` يجعل كل نقرة كتلة تكبير
قابلة للتحرير، و``film.caretzoom`` دفعات كتابة
تثبّت مناطق، و``film.settlezoom`` استقرار
المؤشر، و``film.springcam`` نقرات تتجمع بتراخٍ
نحو أهداف؛ لا شيء قبلها اشترط عتبة عنقود
مكانية-زمنية صارمة مع كبت تهدئة بعد الحلقة
وتصغير قسري بالتمرير وعدّ النقرات المهملة
والمكبوتة.

- :func:`clickcluster_compile` كشف العناقيد
  والدفعات والحلقات والتهدئة وقياس الكاميرا.
- :func:`clickcluster_at` الكاميرا عند زمن.
- :func:`clickcluster_png_bytes` ورقة اتصال PNG.
- :func:`clickcluster_svg_text` خريطة الحلقات
  والعناقيد SVG.
- :func:`clickcluster_chapters_text` فصول
  الحلقات والمكبوتات.
- :func:`clickcluster_manifest_text` بيان
  الأحداث والحلقات والكاميرا.
- البوابة ``clickcluster_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, events, duration_s, fps, width, height,
  zoom, max_zoom, cluster_clicks,
  cluster_window_s, cluster_radius_px, cooldown_s,
  hold_s, typing_burst_keys, typing_gap_s,
  stiffness, damping_ratio, captions, rendered,
  status, accepted} بسبع ضمانات. الإعفاءات بكود
  دقيق + سبب.

حد صريح: مضيف Booya وأي رندر MP4 يبقون خارجًا؛
البوابة تكشف العناقيد وتكبت التهدئة وتكامِل
النابض هنا محليًا وتحكم عليها.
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

CAPABILITY = "film.clickcluster"

CLICKCLUSTER_GUARANTEES = (
    ("declared", "board named and licence MIT "
     "(im45145v/Booya MIT per dev.to post 2026-11-01; "
     "recorder host stays outside, no code copied)"),
    ("tracked", "events carry time, position, kind "
     "(move/click/key/scroll) and label; unlabelled "
     "actions, out-of-order and duplicate-time "
     "events named"),
    ("clustered", "zoom triggers ONLY on a spatial-"
     "temporal threshold: >=cluster_clicks clicks "
     "within cluster_window_s and cluster_radius_px "
     "of their centroid, or a typing burst of "
     ">=typing_burst_keys keys within the key gap; "
     "sub-threshold clicks are ignored and counted"),
    ("cooldown", "after a zoom episode ends a "
     "cooldown_s window suppresses re-triggers "
     "(counted and named, no re-zoom); a scroll "
     "event forces zoom-out and ends the episode "
     "early"),
    ("sprung", "centre follows the episode target "
     "under a second-order spring (stiffness, "
     "damping ratio) integrated per frame, log-zoom "
     "toward the episode zoom (1.0 outside), crop "
     "clamped in frame; episodes, zoom coverage, "
     "travel, peak speed and containment measured"),
    ("captioned", "caption coverage and reading "
     "speed measured"),
    ("rendered", "contact sheet, SVG map, chapters "
     "and manifest compiled deterministically and "
     "hashed; tampered blocks"),
)
CLICKCLUSTER_STATUSES = ("completed", "failed")
CLICKCLUSTER_MAX_EVENTS = 65536
CLICKCLUSTER_KINDS = ("move", "click", "key", "scroll")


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
    if len(events) > CLICKCLUSTER_MAX_EVENTS:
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
        if kind not in CLICKCLUSTER_KINDS:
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
        delta = raw.get("delta", 0)
        delta = _num(delta, "event delta") \
            if delta is not None else 0.0
        parsed.append({
            "id": "ev-%d" % (index + 1),
            "index": index,
            "t_s": round(t, 6),
            "pos": [round(x, 3), round(y, 3)],
            "kind": kind,
            "label": str(raw.get("label")
                         or "").strip(),
            "delta": round(delta, 3),
            "inside": 0 <= x <= width
            and 0 <= y <= height})
    return parsed, out_of_order


def _candidates(ordered, clicks_needed, window, radius,
                keys_needed, gap):
    """Qualifying click clusters + typing bursts;
    sub-threshold clicks stay unconsumed (ignored)."""
    found, consumed, buffer = [], set(), []
    for ev in ordered:
        if ev["kind"] != "click":
            continue
        buffer = [b for b in buffer
                  if ev["t_s"] - b["t_s"] <= window]
        buffer.append(ev)
        while len(buffer) >= clicks_needed:
            group = buffer[-clicks_needed:]
            cx = sum(b["pos"][0] for b in group) \
                / len(group)
            cy = sum(b["pos"][1] for b in group) \
                / len(group)
            spread = max(
                math.hypot(b["pos"][0] - cx,
                           b["pos"][1] - cy)
                for b in group)
            if spread <= radius:
                found.append({
                    "t_s": ev["t_s"], "kind": "cluster",
                    "target": [round(cx, 3),
                               round(cy, 3)],
                    "label": ev["label"],
                    "member_ids": [b["id"]
                                   for b in group],
                    "spread_px": round(spread, 3)})
                consumed.update(b["id"] for b in group)
                buffer = []
                break
            buffer.pop(0)
    key_buffer = []
    for ev in ordered:
        if ev["kind"] != "key":
            continue
        if key_buffer and ev["t_s"] \
                - key_buffer[-1]["t_s"] > gap:
            key_buffer = []
        key_buffer.append(ev)
        if len(key_buffer) >= keys_needed:
            found.append({
                "t_s": ev["t_s"], "kind": "typing",
                "target": list(ev["pos"]),
                "label": ev["label"] or "typing",
                "member_ids": [b["id"]
                               for b in key_buffer],
                "spread_px": 0.0})
            key_buffer = []
    found.sort(key=lambda c: c["t_s"])
    ignored = [e["id"] for e in ordered
               if e["kind"] == "click"
               and e["id"] not in consumed]
    return found, ignored


def _episodes(candidates, ordered, duration, hold,
              cooldown):
    """Open/merge episodes; cooldown suppresses and
    scroll forces zoom-out early."""
    episodes, triggers, suppressed = [], [], []
    scroll_zoomouts = 0
    timeline = sorted(
        [(c["t_s"], 1, c) for c in candidates]
        + [(e["t_s"], 0, e) for e in ordered
           if e["kind"] == "scroll"],
        key=lambda item: (item[0], item[1]))
    for t, is_candidate, item in timeline:
        active = episodes[-1] if episodes \
            and episodes[-1]["start_s"] <= t \
            < episodes[-1]["end_s"] else None
        if not is_candidate:
            if active is not None:
                active["end_s"] = round(t, 6)
                active["scroll_ended"] = True
                active["cooldown_until_s"] = round(
                    min(t + cooldown, duration), 6)
                scroll_zoomouts += 1
            continue
        if active is not None:
            active["end_s"] = round(
                min(t + hold, duration), 6)
            active["target"] = item["target"]
            active["cooldown_until_s"] = round(
                min(active["end_s"] + cooldown,
                    duration), 6)
            triggers.append(dict(
                item, id="tr-%d" % (len(triggers) + 1),
                episode_id=active["id"], merged=True))
        elif episodes and t < episodes[-1][
                "cooldown_until_s"]:
            suppressed.append(dict(
                item, id="sup-%d" % (len(suppressed) + 1),
                reason="cooldown"))
        else:
            episode = {
                "id": "ep-%d" % (len(episodes) + 1),
                "start_s": round(t, 6),
                "end_s": round(min(t + hold, duration),
                               6),
                "target": item["target"],
                "kind": item["kind"],
                "label": item["label"],
                "scroll_ended": False,
                "cooldown_until_s": round(min(
                    t + hold + cooldown, duration), 6)}
            episodes.append(episode)
            triggers.append(dict(
                item, id="tr-%d" % (len(triggers) + 1),
                episode_id=episode["id"], merged=False))
    cooldown_total = sum(
        max(0.0, e["cooldown_until_s"] - e["end_s"])
        for e in episodes)
    return (episodes, triggers, suppressed,
            scroll_zoomouts, cooldown_total)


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
    """Spring centre + log-zoom sampled per frame;
    the anchor is the episode target (frame centre
    outside episodes) and the crop stays in frame."""

    def __init__(self, ordered, episodes, width, height,
                 eff_zoom, stiffness, damping):
        self.ordered = ordered
        self.episodes = episodes
        self.width = width
        self.height = height
        self.eff_zoom = eff_zoom
        self.stiffness = stiffness
        self.damp_c = 2.0 * damping * math.sqrt(stiffness)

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

    def sample(self, duration, fps):
        width, height = self.width, self.height
        aspect = width / height
        frames = int(round(duration * fps))
        dt = 1.0 / fps
        centre = [width / 2.0, height / 2.0]
        vel = [0.0, 0.0]
        log_zoom = 0.0
        track, crop_ratios = [], []
        travel = peak_speed = 0.0
        prev = None
        clamped = episode_frames = contained = 0
        for frame in range(frames + 1):
            t = min(frame * dt, duration)
            cursor = self.cursor_at(t)
            episode = next(
                (e for e in self.episodes
                 if e["start_s"] <= t < e["end_s"]),
                None)
            if episode is not None:
                anchor = episode["target"]
                target_log = math.log(self.eff_zoom)
            else:
                anchor = [width / 2.0, height / 2.0]
                target_log = 0.0
            if frame:
                for axis in (0, 1):
                    accel = (self.stiffness
                             * (anchor[axis]
                                - centre[axis])
                             - self.damp_c * vel[axis])
                    vel[axis] += accel * dt
                    centre[axis] += vel[axis] * dt
                log_zoom += (target_log - log_zoom) \
                    * min(1.0, 3.0 * dt)
            cur_zoom = math.exp(log_zoom)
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
            if episode is not None:
                episode_frames += 1
                tx, ty = episode["target"]
                if left <= tx <= left + crop_w \
                        and top <= ty <= top + crop_h:
                    contained += 1
            crop_ratios.append(crop_w * crop_h
                               / (width * height))
            if prev is not None:
                step = math.hypot(centre[0] - prev[0],
                                  centre[1] - prev[1])
                travel += step
                peak_speed = max(peak_speed, step * fps)
            prev = tuple(centre)
            track.append({
                "frame": frame,
                "t": round(frame * dt, 6),
                "zoom": round(cur_zoom, 6),
                "centre": [round(centre[0], 3),
                           round(centre[1], 3)],
                "crop": [round(left, 3), round(top, 3),
                         round(crop_w, 3),
                         round(crop_h, 3)],
                "cursor": [round(cursor[0], 3),
                           round(cursor[1], 3)],
                "episode_id": episode["id"]
                if episode else None,
                "target": list(episode["target"])
                if episode else None})
        return {"frames": frames, "track": track,
                "crop_ratios": crop_ratios,
                "travel": travel,
                "peak_speed": peak_speed,
                "clamped_frames": clamped,
                "episode_frames": episode_frames,
                "contained_frames": contained}


def clickcluster_compile(title, events, duration_s,
                         fps=30, width=1920, height=1080,
                         zoom=1.9, max_zoom=4.0,
                         cluster_clicks=3,
                         cluster_window_s=4.5,
                         cluster_radius_px=None,
                         cooldown_s=2.0, hold_s=2.5,
                         typing_burst_keys=5,
                         typing_gap_s=0.6,
                         stiffness=28.0, damping_ratio=1.0,
                         captions=None):
    """Compile a click-cluster/cooldown zoom camera;
    structural problems raise ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("clickcluster title required")
    duration = _num(duration_s, "duration_s")
    fps = _num(fps, "fps")
    width = _num(width, "width")
    height = _num(height, "height")
    zoom = _num(zoom, "zoom")
    max_zoom = _num(max_zoom, "max_zoom")
    window = _num(cluster_window_s, "cluster_window_s")
    cooldown = _num(cooldown_s, "cooldown_s")
    hold = _num(hold_s, "hold_s")
    gap = _num(typing_gap_s, "typing_gap_s")
    stiffness = _num(stiffness, "stiffness")
    damping = _num(damping_ratio, "damping_ratio")
    radius = min(width, height) / 5.0 \
        if cluster_radius_px is None else _num(
            cluster_radius_px, "cluster_radius_px")
    if duration <= 0 or fps <= 0 or width <= 0 \
            or height <= 0:
        raise ValueError("duration/fps/width/height > 0")
    if zoom < 1.0 or max_zoom < 1.0:
        raise ValueError("zoom/max_zoom >= 1")
    if window <= 0 or radius <= 0 or hold <= 0:
        raise ValueError("window/radius/hold > 0")
    if cooldown < 0 or gap <= 0:
        raise ValueError(
            "cooldown_s >= 0, typing_gap_s > 0")
    if stiffness <= 0 or damping <= 0:
        raise ValueError("stiffness/damping_ratio > 0")
    clicks_needed = _num(cluster_clicks, "cluster_clicks")
    keys_needed = _num(typing_burst_keys,
                       "typing_burst_keys")
    if clicks_needed != int(clicks_needed) \
            or clicks_needed < 2:
        raise ValueError("cluster_clicks integer >= 2")
    if keys_needed != int(keys_needed) \
            or keys_needed < 2:
        raise ValueError("typing_burst_keys integer >= 2")
    clicks_needed = int(clicks_needed)
    keys_needed = int(keys_needed)
    parsed, out_of_order = _parse_events(
        events, duration, width, height)
    ordered = sorted(parsed, key=lambda e: (
        e["t_s"], e["index"]))
    duplicate_times = sum(
        1 for a, b in zip(ordered, ordered[1:])
        if abs(a["t_s"] - b["t_s"]) < 1e-9)
    candidates, ignored = _candidates(
        ordered, clicks_needed, window, radius,
        keys_needed, gap)
    (episodes, triggers, suppressed, scroll_zoomouts,
     cooldown_total) = _episodes(
        candidates, ordered, duration, hold, cooldown)
    sampled = _Camera(
        ordered, episodes, width, height,
        min(zoom, max_zoom), stiffness,
        damping).sample(duration, fps)
    frames, track = sampled["frames"], sampled["track"]
    clicks_in = clicks_contained = 0
    for ev in ordered:
        if ev["kind"] != "click":
            continue
        if any(e["start_s"] <= ev["t_s"] < e["end_s"]
               for e in episodes):
            clicks_in += 1
            frame = min(int(round(ev["t_s"] * fps)),
                        frames)
            left, top, crop_w, crop_h = \
                track[frame]["crop"]
            if left <= ev["pos"][0] <= left + crop_w \
                    and top <= ev["pos"][1] \
                    <= top + crop_h:
                clicks_contained += 1
    longest_gap = 0.0
    for pos in range(1, len(ordered)):
        longest_gap = max(
            longest_gap,
            ordered[pos]["t_s"] - ordered[pos - 1]["t_s"])
    spans, caption_coverage, fast = _captions(
        captions, duration)
    episode_frames = sampled["episode_frames"]
    contained = sampled["contained_frames"]
    stats = {
        "events": len(parsed),
        "moves": sum(1 for e in parsed
                     if e["kind"] == "move"),
        "clicks": sum(1 for e in parsed
                      if e["kind"] == "click"),
        "keys": sum(1 for e in parsed
                    if e["kind"] == "key"),
        "scrolls": sum(1 for e in parsed
                       if e["kind"] == "scroll"),
        "episodes": len(episodes),
        "triggers": len(triggers),
        "cluster_triggers": sum(
            1 for t in triggers if t["kind"] == "cluster"),
        "typing_triggers": sum(
            1 for t in triggers if t["kind"] == "typing"),
        "suppressed": len(suppressed),
        "suppressed_ids": [s["id"] for s in suppressed],
        "ignored_clicks": len(ignored),
        "ignored_click_ids": ignored,
        "scroll_zoomouts": scroll_zoomouts,
        "cooldown_s_total": round(cooldown_total, 6),
        "unlabelled": [e["id"] for e in parsed
                       if e["kind"] in ("click", "key")
                       and not e["label"]],
        "outside_events": [e["id"] for e in parsed
                           if not e["inside"]],
        "duplicate_times": duplicate_times,
        "out_of_order": out_of_order,
        "duration_s": round(duration, 6),
        "frames": frames,
        "containment": round(contained / episode_frames, 6)
        if episode_frames else 1.0,
        "contained_frames": contained,
        "episode_frames": episode_frames,
        "click_containment": round(
            clicks_contained / clicks_in, 6)
        if clicks_in else 1.0,
        "clicks_in_episodes": clicks_in,
        "zoom_coverage": round(
            episode_frames / len(track), 6)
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
        "no_trigger": not triggers}
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps, "width": width, "height": height,
        "zoom": zoom, "max_zoom": max_zoom,
        "cluster_clicks": clicks_needed,
        "cluster_window_s": window,
        "cluster_radius_px": round(radius, 3),
        "cooldown_s": cooldown, "hold_s": hold,
        "typing_burst_keys": keys_needed,
        "typing_gap_s": gap,
        "stiffness": stiffness, "damping_ratio": damping,
        "frames": frames, "declared_events": parsed,
        "episodes": episodes, "triggers": triggers,
        "suppressed": suppressed,
        "samples": track, "captions": spans,
        "stats": stats}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def clickcluster_at(title, events, duration_s, time_s,
                    **kwargs):
    """Camera state at ``time_s``."""
    req = clickcluster_compile(title, events,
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
            "episode_id": sample["episode_id"],
            "target": sample["target"],
            "in_episode": sample["episode_id"] is not None}


def clickcluster_chapters_text(title, events,
                               duration_s, **kwargs):
    """One chapter line per episode/suppressed."""
    req = clickcluster_compile(title, events,
                               duration_s, **kwargs)
    lines = [
        "%s %.3f..%.3f %s %s target %g,%g%s"
        % (e["id"], e["start_s"], e["end_s"], e["kind"],
           e["label"] or "unlabelled",
           e["target"][0], e["target"][1],
           " scroll-out" if e["scroll_ended"] else "")
        for e in req["episodes"]]
    lines += [
        "%s %.3f suppressed %s %s cooldown"
        % (s["id"], s["t_s"], s["kind"],
           s["label"] or "unlabelled")
        for s in req["suppressed"]]
    return "\n".join(lines) + ("\n" if lines else "")


def clickcluster_manifest_text(title, events,
                               duration_s, **kwargs):
    """Click-cluster/cooldown zoom manifest."""
    req = clickcluster_compile(title, events,
                               duration_s, **kwargs)
    st = req["stats"]
    lines = ["# clickcluster %s %.3fs %d frames %d events "
             "%d clicks %d episodes %d triggers "
             "suppressed %d ignored %d scroll-outs %d "
             "contained %.0f%% max %.2fx captions %.0f%% "
             "sha %s"
             % (req["title"], st["duration_s"],
                st["frames"], st["events"], st["clicks"],
                st["episodes"], st["triggers"],
                st["suppressed"], st["ignored_clicks"],
                st["scroll_zoomouts"],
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
    for ep in req["episodes"]:
        lines.append(
            "episode %s %.3f..%.3f %s %s target %g,%g "
            "cooldown-until %.3f%s"
            % (ep["id"], ep["start_s"], ep["end_s"],
               ep["kind"], ep["label"] or "unlabelled",
               ep["target"][0], ep["target"][1],
               ep["cooldown_until_s"],
               " scroll-out" if ep["scroll_ended"]
               else ""))
    lines.append(
        "camera path %.0fpx peak %.0fpx/s zoom-coverage "
        "%.0f%% cooldown %.2fs clamped %df "
        "duplicate-times %d out-of-order %d"
        % (st["path_length_px"], st["peak_speed_px_s"],
           100 * st["zoom_coverage"],
           st["cooldown_s_total"], st["clamped_frames"],
           st["duplicate_times"], st["out_of_order"]))
    return "\n".join(lines) + "\n"


_COLOURS = [(95, 209, 201), (232, 179, 75),
            (168, 110, 220), (120, 210, 130)]
_COLOURS_HEX = ["#5fd1c9", "#e8b34b",
                "#a86edc", "#78d282"]


def clickcluster_png_bytes(title, events, duration_s,
                           **kwargs):
    """Contact sheet: episodes, clusters, camera path."""
    from PIL import Image, ImageDraw
    req = clickcluster_compile(title, events,
                               duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "clickcluster %s: %.1fs %d events %d clicks "
              "%d episodes suppressed %d ignored %d"
              % (req["title"], st["duration_s"],
                 st["events"], st["clicks"],
                 st["episodes"], st["suppressed"],
                 st["ignored_clicks"]),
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
    for pos, ep in enumerate(req["episodes"]):
        colour = _COLOURS[pos % len(_COLOURS)]
        x = 90 + ep["target"][0] * sx
        y = 60 + ep["target"][1] * sy
        r = req["cluster_radius_px"] * sx
        draw.ellipse([x - r, y - r, x + r, y + r],
                     outline=colour, width=1)
        draw.ellipse([x - 6, y - 6, x + 6, y + 6],
                     outline=colour, width=2)
        draw.text((x + 9, y - 6),
                  "%s %s" % (ep["id"], ep["label"]),
                  fill=colour)
    for ev in req["declared_events"]:
        if ev["kind"] not in ("click", "scroll"):
            continue
        x = 90 + ev["pos"][0] * sx
        y = 60 + ev["pos"][1] * sy
        if ev["kind"] == "scroll":
            draw.line([x - 7, y - 7, x + 7, y + 7],
                      fill=(232, 120, 120), width=2)
            draw.line([x - 7, y + 7, x + 7, y - 7],
                      fill=(232, 120, 120), width=2)
        else:
            draw.ellipse([x - 4, y - 4, x + 4, y + 4],
                         outline=(200, 200, 215), width=1)
    for sample in req["samples"][::30]:
        left, top, w, h = sample["crop"]
        draw.rectangle([90 + left * sx, 60 + top * sy,
                        90 + (left + w) * sx,
                        60 + (top + h) * sy],
                       outline=(120, 130, 160), width=1)
    total = max(st["duration_s"], 1e-9)
    for pos, ep in enumerate(req["episodes"]):
        x0 = 90 + ep["start_s"] / total * 920
        x1 = 90 + ep["end_s"] / total * 920
        draw.rectangle([x0, 440, x1, 472],
                       fill=_COLOURS[pos % len(_COLOURS)])
        xc = 90 + ep["cooldown_until_s"] / total * 920
        draw.rectangle([x1, 440, xc, 456],
                       fill=(90, 90, 110))
    for sup in req["suppressed"]:
        x = 90 + sup["t_s"] / total * 920
        draw.line([x, 436, x, 476], fill=(232, 120, 120),
                  width=2)
    lines = [
        "zoom-coverage %.0f%% contained %.0f%% captions "
        "%.0f%% max %.2fx mean %.2fx scroll-outs %d"
        % (100 * st["zoom_coverage"],
           100 * st["containment"],
           100 * st["caption_coverage"],
           st["max_zoom_used"], st["mean_zoom"],
           st["scroll_zoomouts"]),
        "cursor grey, camera white, rings cluster radius, "
        "grey bar cooldown, red suppressed/scroll",
        "camera path %.0fpx peak %.0fpx/s clamped %df "
        "cooldown %.2fs"
        % (st["path_length_px"], st["peak_speed_px_s"],
           st["clamped_frames"], st["cooldown_s_total"]),
        "clickcluster sha %s" % req["sha256"][:16]]
    y = 500
    for line in lines:
        draw.text((30, y), line, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def clickcluster_svg_text(title, events, duration_s,
                          **kwargs):
    """Episodes/clusters/camera path as SVG."""
    req = clickcluster_compile(title, events,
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
    for pos, ep in enumerate(req["episodes"]):
        colour = _COLOURS_HEX[pos % len(_COLOURS_HEX)]
        parts.append(
            '<circle cx="%.1f" cy="%.1f" r="%.1f" '
            'fill="none" stroke="%s" stroke-width="1"/>'
            % (40 + ep["target"][0] * sx,
               40 + ep["target"][1] * sy,
               req["cluster_radius_px"] * sx, colour))
        parts.append(
            '<text x="%.1f" y="%.1f" fill="%s" '
            'font-size="12">%s %s</text>'
            % (40 + ep["target"][0] * sx + 9,
               40 + ep["target"][1] * sy + 4,
               colour, ep["id"], ep["label"]))
    total = max(st["duration_s"], 1e-9)
    for pos, ep in enumerate(req["episodes"]):
        x = 40 + ep["start_s"] / total * 880
        w = (ep["end_s"] - ep["start_s"]) / total * 880
        parts.append(
            '<rect x="%.1f" y="430" width="%.1f" '
            'height="26" fill="%s"/>'
            % (x, w,
               _COLOURS_HEX[pos % len(_COLOURS_HEX)]))
    parts.append(
        '<text x="40" y="520" fill="#b4b4c3" '
        'font-size="13">clickcluster %s: %.1fs, '
        '%d events, %d clicks, %d episodes, '
        'suppressed %d, contained %.0f%%, '
        'captions %.0f%%</text>'
        % (req["title"], st["duration_s"],
           st["events"], st["clicks"], st["episodes"],
           st["suppressed"], 100 * st["containment"],
           100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "width": d.get("width", 1920),
            "height": d.get("height", 1080),
            "zoom": d.get("zoom", 1.9),
            "max_zoom": d.get("max_zoom", 4.0),
            "cluster_clicks": d.get("cluster_clicks", 3),
            "cluster_window_s": d.get(
                "cluster_window_s", 4.5),
            "cluster_radius_px": d.get(
                "cluster_radius_px"),
            "cooldown_s": d.get("cooldown_s", 2.0),
            "hold_s": d.get("hold_s", 2.5),
            "typing_burst_keys": d.get(
                "typing_burst_keys", 5),
            "typing_gap_s": d.get("typing_gap_s", 0.6),
            "stiffness": d.get("stiffness", 28.0),
            "damping_ratio": d.get("damping_ratio", 1.0),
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
        add("clickcluster-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("clickcluster-licence", "error",
            "licence %r is not MIT" % (d.get("licence"),),
            "declare MIT (Booya per post); "
            "host stays outside")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = clickcluster_compile(
            d.get("title"), d.get("events"),
            d.get("duration_s"), **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("clickcluster-invalid-input", "error",
            str(exc),
            "declare events the compiler can hold",
            "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"events": st["events"],
                 "clicks": st["clicks"],
                 "episodes": st["episodes"],
                 "triggers": st["triggers"],
                 "duration_s": st["duration_s"],
                 "frames": st["frames"],
                 "sha256": proof["sha256"]}
        if st["no_events"]:
            add("clickcluster-no-events", "error",
                "no events declared",
                "declare the event log", "tracked")
        elif st["no_trigger"]:
            add("clickcluster-no-trigger", "error",
                "no click cluster or typing burst "
                "reached the zoom threshold",
                "declare a qualifying cluster/burst "
                "or lower the threshold", "clustered")
        if st["outside_events"]:
            add("clickcluster-event-outside", "error",
                "event(s) %s outside the frame"
                % (st["outside_events"],),
                "keep event positions in frame",
                "tracked")
        if st["episode_frames"] \
                and st["containment"] < 0.9:
            add("clickcluster-containment", "error",
                "episode target inside crop only %.0f%% "
                "of episode frames"
                % (100 * st["containment"]),
                "lower the zoom or stiffen the spring",
                "sprung")
        if st["caption_coverage"] < 0.5:
            add("clickcluster-caption-coverage", "error",
                "captions cover only %.0f%%"
                % (100 * st["caption_coverage"]),
                "caption at least half the clip",
                "captioned")
        if st["unlabelled"]:
            add("clickcluster-unlabelled", "warning",
                "unlabelled action(s) %s"
                % (st["unlabelled"],),
                "label every click/key", "tracked")
        if proof["zoom"] > 2.8:
            add("clickcluster-excessive-zoom", "warning",
                "declared zoom reaches %.2fx"
                % proof["zoom"],
                "crop is very tight; pull back", "sprung")
        if st["peak_speed_px_s"] > 2400:
            add("clickcluster-fast-camera", "warning",
                "camera peak %.0fpx/s"
                % st["peak_speed_px_s"],
                "soften the spring or lengthen the move",
                "sprung")
        if proof["damping_ratio"] < 0.7:
            add("clickcluster-underdamped", "warning",
                "damping ratio %.2f will oscillate"
                % proof["damping_ratio"],
                "raise damping toward 1.0", "sprung")
        if proof["cluster_radius_px"] > min(
                proof["width"], proof["height"]) / 3.0:
            add("clickcluster-radius-large", "warning",
                "cluster radius %.0fpx zooms on "
                "unrelated clicks"
                % proof["cluster_radius_px"],
                "shrink the radius toward a fifth of "
                "the frame", "clustered")
        if proof["cluster_window_s"] > 8.0:
            add("clickcluster-window-large", "warning",
                "cluster window %.1fs zooms on stale "
                "clicks" % proof["cluster_window_s"],
                "shorten the window", "clustered")
        if st["suppressed"] >= 2:
            add("clickcluster-cooldown-suppressed-many",
                "warning",
                "%d trigger(s) suppressed by cooldown"
                % st["suppressed"],
                "shorten the cooldown or hold",
                "cooldown")
        if st["scroll_zoomouts"] >= 2:
            add("clickcluster-scroll-zoomout", "warning",
                "%d episode(s) ended early by scroll"
                % st["scroll_zoomouts"],
                "let episodes finish before scrolling",
                "cooldown")
        if st["ignored_clicks"] >= 6:
            add("clickcluster-ignored-many", "warning",
                "%d click(s) never reached a cluster"
                % st["ignored_clicks"],
                "lower the threshold if those clicks "
                "mattered", "clustered")
        if st["clamped_frames"]:
            add("clickcluster-clamped-centre", "warning",
                "crop clamped off camera centre on "
                "%d frame(s)" % st["clamped_frames"],
                "keep targets in from the edges",
                "sprung")
        if st["fast_captions"]:
            add("clickcluster-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["longest_gap_s"] > 4.0:
            add("clickcluster-idle-gap", "warning",
                "longest event gap %.2fs"
                % st["longest_gap_s"],
                "sample events or trim the stretch",
                "captioned")
        if st["out_of_order"]:
            add("clickcluster-out-of-order", "warning",
                "%d event(s) out of time order"
                % st["out_of_order"],
                "sort the event list", "tracked")
        if st["duplicate_times"]:
            add("clickcluster-duplicate-time", "warning",
                "%d duplicate event time(s)"
                % st["duplicate_times"],
                "one event per time", "tracked")
        if complete:
            if rendered != proof:
                add("clickcluster-rendered-mismatch",
                    "error",
                    "rendered track differs from "
                    "clickcluster_compile output",
                    "ship clickcluster_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CLICKCLUSTER_STATUSES:
        add("clickcluster-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("clickcluster-output-failed", "error",
            "clickcluster marked failed",
            "recompile the track; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "clickcluster", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError(
            "clickcluster bundle must be a dict")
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


def clickcluster_plan(d):
    """Plan the click-cluster/cooldown gate. ``d`` is
    {"board": {"name"}, "licence": "MIT", "title",
    "events", "duration_s", "fps", "width", "height",
    "zoom", "max_zoom", "cluster_clicks",
    "cluster_window_s", "cluster_radius_px",
    "cooldown_s", "hold_s", "typing_burst_keys",
    "typing_gap_s", "stiffness", "damping_ratio",
    "captions", "rendered": <clickcluster_compile
    output>, "status", "accepted": [...]}. Ready
    needs zero errors AND completeness AND
    verification."""
    return _gate_plan("clickcluster", _normalise,
                      _evaluate, d)


def clickcluster_check(plan):
    """Validate a :func:`clickcluster_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("clickcluster", "a", _evaluate,
                       clickcluster_coverage, plan)


def clickcluster_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(clickcluster_check,
                        clickcluster_text, plan)


def clickcluster_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("clickcluster",
                      clickcluster_check, plan)


def clickcluster_coverage():
    """The seven click-cluster/cooldown guarantees, all
    enforced, plus honest pipeline coverage: this
    module detects clusters/bursts, suppresses
    cooldown re-triggers, forces scroll zoom-out,
    integrates the spring, clamps the crop and
    compiles chapters/manifest itself; the Booya
    recorder host that inspired the shape and any
    MP4 render stay outside."""
    return _gate_coverage(CLICKCLUSTER_GUARANTEES, [
        ("declared", "covered", "board, MIT licence"),
        ("tracked", "covered", "event log declared"),
        ("clustered", "covered",
         "threshold-only zoom trigger"),
        ("cooldown", "covered",
         "suppression, scroll zoom-out"),
        ("sprung", "covered",
         "spring centre, clamped crop"),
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
            "clickcluster needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("events") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "clickcluster needs rendered, or "
                "title+events+duration_s")
        bundle["rendered"] = clickcluster_compile(
            bundle["title"], bundle["events"],
            bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = clickcluster_report(
        clickcluster_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تكبير عنقود النقرات والتهدئة: "
        "التكبير ينطلق فقط عند عتبة مكانية-زمنية "
        "(نقرات كافية داخل نافذة ونصف قطر من "
        "مركزها أو دفعة كتابة سريعة) والنقرات دون "
        "العتبة تُهمَل وتُعدّ، وكل انطلاق يفتح "
        "حلقة ثبات على الهدف والتمرير يفرض "
        "تصغيرًا مبكرًا ونافذة تهدئة بعد الحلقة "
        "تكبت إعادة الانطلاق وتعدّها، والمركز "
        "يتبع الهدف بنابض والتكبير لوغاريتمي "
        "والقصّ محصور، والحلقات وتغطية التكبير "
        "والمسار والاحتواء وتغطية التعليقات "
        "تُقاس، وورقة PNG وخريطة SVG وفصول وبيان "
        "قبل الشحن",
        "board{name}, licence, title, events, "
        "duration_s, fps?, width?, height?, zoom?, "
        "max_zoom?, cluster_clicks?, "
        "cluster_window_s?, cluster_radius_px?, "
        "cooldown_s?, hold_s?, typing_burst_keys?, "
        "typing_gap_s?, stiffness?, damping_ratio?, "
        "captions?, rendered? | "
        "title+events+duration_s, accepted?"),
}
