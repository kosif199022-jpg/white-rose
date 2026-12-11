"""بوابة المؤثرات المُسجَّلة على الأحداث (film.eventsfx).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``eventsfx`` في القلم الحي (run145): مكتبة
أصوات معلنة (بدائل ودورة وكسب وأولوية وتهدئة وحد
أصوات لكل صوت) تُسجَّل على أحداث بصرية معلنة
(نوع ووقت ومرجع صوت وشدّة ومسافة وبان وانحراف
مزامنة بالملي ثانية)، فتُختار البدائل بالتناوب
حتميًا، ويُحسب الكسب الفعّال من الشدّة والمسافة،
وتُخصَّص الأصوات بحدّين (لكل صوت وعالمي) مع سرقة
الأدنى أولوية أو إسقاط، وتُكبَت إعادة الإطلاق داخل
التهدئة، ويُقدَّر هامش العلوّ، ويُصدَّر المسار
JSON وCSV، وتُقاس تغطية التعليقات. نموذج SkillBay
Event-Scored SFX مدروس منها (رخصة غير موثقة كما
دوّن القلم؛ المضيف نفسه غير مضمّن) — عقد فقط، لا
مضيف ولا كود منسوخ، ولا يُدّعى أن برنامج مؤثرات
حقيقي نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.reelcue`` يجمّع إشارات موسيقى ومؤثرات على
خط زمني بشبكة إيقاع، و``film.foleychamber`` يرتّب
مصادر فولي في غرفة بصدى وبان، وبوابات الإيقاع
والمزامنة تحاذي موجات وكلمات؛ لا شيء قبلها سجّل
مكتبة أصوات معلنة على أحداث بصرية ببدائل متناوبة
وانحراف مزامنة وكسب شدّة/مسافة وتخصيص/سرقة أصوات
وكبت تهدئة.

- :func:`eventsfx_compile` تجميع المسار المُسجَّل.
- :func:`eventsfx_at` الأصوات النشطة عند لحظة.
- :func:`eventsfx_track_json_text` مسار JSON.
- :func:`eventsfx_track_csv_text` مسار CSV.
- :func:`eventsfx_png_bytes` ورقة مسارات PNG.
- :func:`eventsfx_svg_text` مخطط مسارات SVG.
- :func:`eventsfx_chapters_text` فصول الأصوات.
- :func:`eventsfx_manifest_text` بيان التجميع.
- البوابة ``eventsfx_plan/check/report/text/coverage``
  تحكم على الحزمة {board, licence, title, sounds,
  events, duration_s, fps, captions, max_voices,
  strict_cooldown, sync_tolerance_ms, rendered,
  status, accepted} بسبع ضمانات. الإعفاءات بكود
  دقيق + سبب.

حد صريح: مضيف SkillBay Event-Scored SFX (رخصة غير
موثقة، عقد فقط) ورندر الصوت وكتابة ملفات المضيف
يبقون خارجًا؛ البوابة تجمّع وتقيس وتحكم هنا محليًا.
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

CAPABILITY = "film.eventsfx"

EVENTSFX_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(SkillBay Event-Scored SFX licence unverified; "
     "host stays outside, no code copied)"),
    ("library", "every sound declares an id, a "
     "variation count, a duration, gain, priority, "
     "cooldown and a per-sound voice cap; duplicate "
     "ids and malformed sounds are measured, never "
     "guessed"),
    ("events", "every visual event declares an id, a "
     "kind, a time and a sound reference; unknown "
     "sounds, bad intensity/distance/pan and duplicate "
     "ids are measured, never guessed"),
    ("sync", "each event's declared sync offset is "
     "applied to its start and measured against the "
     "tolerance; offsets beyond tolerance block"),
    ("voices", "variations are chosen round-robin per "
     "sound deterministically; per-sound and global "
     "voice caps allocate, steal the lowest-priority "
     "quietest voice or drop, and every steal/drop is "
     "recorded"),
    ("cooldown", "retriggering a sound inside its "
     "cooldown is suppressed and recorded, or blocks "
     "when strict cooldown is declared; loudness "
     "headroom is estimated from effective gains and "
     "the scored track exports as JSON and CSV"),
    ("captioned", "caption coverage and reading speed "
     "are measured; captions under half block; sheet, "
     "SVG, chapters and manifest are compiled "
     "deterministically and hashed"),
)
EVENTSFX_STATUSES = ("completed", "failed")
EVENTSFX_MAX_ITEMS = 65536
EVENTSFX_KINDS = ("impact", "whoosh", "ui", "foley",
                  "creature", "vehicle", "magic",
                  "ambience")
EVENTSFX_SYNC_TOLERANCE_MS = 80.0
EVENTSFX_TIGHT_HEADROOM_DB = 3.0
EVENTSFX_LONG_SOUND_S = 10.0
EVENTSFX_DEFAULT_MAX_VOICES = 8

_COLOURS_RGB = [(242, 194, 48), (120, 220, 160),
                (240, 130, 160), (130, 180, 250),
                (200, 160, 250), (250, 180, 110)]
_COLOURS_HEX = ["#f2c230", "#78dca0", "#f082a0",
                "#82b4fa", "#c8a0fa", "#fab46e"]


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
            or len(value) > EVENTSFX_MAX_ITEMS):
        raise ValueError("%s must be a list" % name)


def _text(item, key):
    return str(item.get(key) or "").strip()


def _int_or(value, fallback):
    return int(value) if value == int(value) else fallback


def _sound_rows(sounds):
    rows, bad = [], []
    for item in sounds or []:
        if not isinstance(item, dict):
            raise ValueError("sound must be a dict")
        sid = _text(item, "id")
        variations = _num(item.get("variations", 1),
                          "sound variations")
        dur = _num(item.get("duration_s"),
                   "sound duration_s")
        gain = _num(item.get("gain_db", -12.0),
                    "sound gain_db")
        priority = _num(item.get("priority", 50),
                        "sound priority")
        cooldown = _num(item.get("cooldown_s", 0.0),
                        "sound cooldown_s")
        cap = _num(item.get("max_voices", 4),
                   "sound max_voices")
        if not sid or variations != int(variations) \
                or not (1 <= variations <= 1024) \
                or dur <= 0 or not (-60.0 <= gain <= 6.0) \
                or priority != int(priority) \
                or not (0 <= priority <= 100) \
                or cooldown < 0 or cap != int(cap) \
                or not (1 <= cap <= 256):
            bad.append(sid or "?")
        rows.append({
            "id": sid, "label": _text(item, "label"),
            "variations": int(variations)
            if variations == int(variations)
            and variations >= 1 else 1,
            "duration_s": round(dur, 6),
            "gain_db": round(gain, 6),
            "priority": _int_or(priority, 50),
            "cooldown_s": round(cooldown, 6),
            "max_voices": int(cap)
            if cap == int(cap) and cap >= 1 else 1})
    return rows, bad


def _event_rows(events, library, tolerance, duration):
    rows, bad, unknown = [], [], []
    sync_off, outside = [], []
    for item in events or []:
        if not isinstance(item, dict):
            raise ValueError("event must be a dict")
        eid = _text(item, "id")
        kind = _text(item, "kind").lower()
        when = _num(item.get("time_s"), "event time_s")
        sound_id = _text(item, "sound")
        intensity = _num(item.get("intensity", 1.0),
                         "event intensity")
        distance = _num(item.get("distance_m", 1.0),
                        "event distance_m")
        pan = _num(item.get("pan", 0.0), "event pan")
        offset_ms = _num(item.get("sync_offset_ms", 0.0),
                         "event sync_offset_ms")
        if not eid or kind not in EVENTSFX_KINDS \
                or not (0.0 <= intensity <= 1.0) \
                or distance < 0 \
                or not (-1.0 <= pan <= 1.0):
            bad.append(eid or "?")
        if sound_id not in library:
            unknown.append("%s>%s" % (eid or "?",
                                      sound_id or "?"))
        if abs(offset_ms) > tolerance:
            sync_off.append("%s@%.1fms" % (eid or "?",
                                           offset_ms))
        start = when + offset_ms / 1000.0
        sound = library.get(sound_id)
        end = start + (sound["duration_s"]
                       if sound else 0.0)
        if start < 0 or end > duration + 1e-9 \
                or when < 0 or when > duration + 1e-9:
            outside.append(eid or "?")
        rows.append({
            "id": eid, "label": _text(item, "label"),
            "kind": kind, "time_s": round(when, 6),
            "sound": sound_id,
            "intensity": round(intensity, 6),
            "distance_m": round(distance, 6),
            "pan": round(pan, 6),
            "sync_offset_ms": round(offset_ms, 3),
            "start_s": round(start, 6),
            "end_s": round(end, 6)})
    return rows, bad, unknown, sync_off, outside


def _score(event_rows, library, global_cap):
    track, suppressed, dropped, stolen = [], [], [], []
    active, last_start, counters = [], {}, {}
    used = set()
    for event in event_rows:
        sound = library.get(event["sound"])
        if sound is None:
            continue
        start, end = event["start_s"], event["end_s"]
        last = last_start.get(sound["id"])
        if last is not None and sound["cooldown_s"] > 0 \
                and start - last \
                < sound["cooldown_s"] - 1e-9:
            suppressed.append({
                "event": event["id"],
                "sound": sound["id"], "start_s": start,
                "since_last_s": round(start - last, 6),
                "cooldown_s": sound["cooldown_s"]})
            continue
        active = [v for v in active
                  if v["effective_end_s"] > start + 1e-9]
        same = [v for v in active
                if v["sound"] == sound["id"]]
        pool = None
        if len(same) >= sound["max_voices"]:
            pool = same
        elif len(active) >= global_cap:
            pool = active
        if pool:
            victim = min(
                pool,
                key=lambda v: (v["priority"],
                               v["effective_gain_db"],
                               v["effective_end_s"],
                               v["event"]))
            if sound["priority"] < victim["priority"]:
                dropped.append({
                    "event": event["id"],
                    "sound": sound["id"],
                    "start_s": start,
                    "priority": sound["priority"],
                    "blocked_by": victim["event"]})
                continue
            victim["stolen"] = True
            victim["stolen_at_s"] = start
            victim["effective_end_s"] = start
            stolen.append({
                "event": victim["event"],
                "sound": victim["sound"],
                "stolen_by": event["id"], "at_s": start,
                "priority": victim["priority"],
                "effective_gain_db":
                    victim["effective_gain_db"]})
            active = [v for v in active
                      if v is not victim]
        count = counters.get(sound["id"], 0)
        counters[sound["id"]] = count + 1
        intensity_db = 20.0 * math.log10(
            max(event["intensity"], 0.001))
        distance_db = -20.0 * math.log10(
            max(event["distance_m"], 1.0))
        angle = (event["pan"] + 1.0) * math.pi / 4.0
        voice = {
            "event": event["id"], "label": event["label"],
            "kind": event["kind"], "sound": sound["id"],
            "variation": count % sound["variations"] + 1,
            "time_s": event["time_s"],
            "start_s": start, "end_s": end,
            "effective_end_s": end,
            "sync_offset_ms": event["sync_offset_ms"],
            "intensity": event["intensity"],
            "distance_m": event["distance_m"],
            "pan": event["pan"],
            "pan_left": round(math.cos(angle), 6),
            "pan_right": round(math.sin(angle), 6),
            "gain_db": sound["gain_db"],
            "intensity_db": round(intensity_db, 6),
            "distance_db": round(distance_db, 6),
            "effective_gain_db": round(
                sound["gain_db"] + intensity_db
                + distance_db, 6),
            "priority": sound["priority"],
            "stolen": False, "stolen_at_s": None}
        track.append(voice)
        active.append(voice)
        last_start[sound["id"]] = start
        used.add(sound["id"])
    track.sort(key=lambda v: (v["start_s"], v["event"]))
    return track, suppressed, dropped, stolen, counters, used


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


def _dups(rows):
    seen = {}
    for row in rows:
        seen[row["id"]] = seen.get(row["id"], 0) + 1
    return sorted(k for k, v in seen.items() if v > 1)


def eventsfx_compile(title, sounds, events, duration_s,
                     fps=24, captions=None,
                     max_voices=EVENTSFX_DEFAULT_MAX_VOICES,
                     strict_cooldown=False,
                     sync_tolerance_ms=(
                         EVENTSFX_SYNC_TOLERANCE_MS)):
    """Compile a declared event-scored SFX contract.

    Structural problems raise; contract violations are
    measured in stats."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("eventsfx title required")
    duration = _num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("duration_s must be positive")
    fps_value = _num(fps, "fps")
    if fps_value != int(fps_value) \
            or not (1 <= fps_value <= 120):
        raise ValueError("fps must be an integer 1..120")
    fps_value = int(fps_value)
    global_cap = _num(max_voices, "max_voices")
    if global_cap != int(global_cap) \
            or not (1 <= global_cap <= 256):
        raise ValueError("max_voices must be 1..256")
    global_cap = int(global_cap)
    tolerance = _num(sync_tolerance_ms,
                     "sync_tolerance_ms")
    if tolerance < 0:
        raise ValueError("sync_tolerance_ms >= 0")
    strict = bool(strict_cooldown)
    for name, value in (("sounds", sounds),
                        ("events", events),
                        ("captions", captions)):
        _check_list(name, value)

    sound_rows, bad_sounds = _sound_rows(sounds)
    library = {}
    for row in sound_rows:
        library.setdefault(row["id"], row)
    event_rows, bad_events, unknown, sync_off, outside = \
        _event_rows(events, library, tolerance, duration)
    declared_order = [r["id"] for r in event_rows]
    event_rows.sort(key=lambda r: (r["start_s"], r["id"]))
    out_of_order = declared_order != [r["id"]
                                      for r in event_rows]
    track, suppressed, dropped, stolen, counters, used = \
        _score(event_rows, library, global_cap)

    peak, peak_at, max_polyphony = 0.0, 0.0, 0
    for voice in track:
        when = voice["start_s"]
        if when < 0 or when >= duration:
            continue
        sounding = [v for v in track
                    if v["start_s"] <= when
                    < v["effective_end_s"]]
        max_polyphony = max(max_polyphony, len(sounding))
        total = sum(10.0 ** (v["effective_gain_db"] / 20.0)
                    for v in sounding)
        if total > peak:
            peak, peak_at = total, when
    headroom_db = -20.0 * math.log10(peak) \
        if peak > 0 else None

    caption_rows, cap_covered, fast = _caption_rows(
        captions, duration, outside)
    labels = {}
    for row in sound_rows + event_rows:
        if row["label"]:
            labels.setdefault(
                row["label"].lower(), []).append(row["id"])
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "fps": fps_value,
        "max_voices": global_cap,
        "strict_cooldown": strict,
        "sync_tolerance_ms": round(tolerance, 3),
        "sounds": sound_rows, "events": event_rows,
        "track": track, "suppressed": suppressed,
        "dropped": dropped, "stolen": stolen,
        "captions": caption_rows,
        "stats": {
            "sounds": len(sound_rows),
            "events": len(event_rows),
            "voices": len(track),
            "kinds": {k: sum(1 for r in event_rows
                             if r["kind"] == k)
                      for k in EVENTSFX_KINDS},
            "total_frames": int(round(duration * fps_value)),
            "variations_used": sum(
                min(counters.get(r["id"], 0),
                    r["variations"]) for r in sound_rows),
            "max_sync_offset_ms": round(max(
                (abs(r["sync_offset_ms"])
                 for r in event_rows), default=0.0), 3),
            "max_polyphony": max_polyphony,
            "suppressed": [r["event"] for r in suppressed],
            "dropped": [r["event"] for r in dropped],
            "stolen": [r["event"] for r in stolen],
            "strict_cooldown_violations":
                [r["event"] for r in suppressed]
                if strict else [],
            "peak_linear": round(peak, 6),
            "peak_at_s": round(peak_at, 6),
            "headroom_db": round(headroom_db, 6)
            if headroom_db is not None else None,
            "bad_sounds": sorted(set(bad_sounds)),
            "bad_events": sorted(set(bad_events)),
            "unknown_sounds": sorted(set(unknown)),
            "duplicate_sounds": _dups(sound_rows),
            "duplicate_events": _dups(event_rows),
            "sync_off": sorted(set(sync_off)),
            "timeline_outside": sorted(set(outside)),
            "unlabelled": [r["id"] for r in
                           sound_rows + event_rows
                           if not r["label"]],
            "duplicate_labels": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "unused_sounds": [r["id"] for r in sound_rows
                              if r["id"] not in used],
            "long_sounds": [r["id"] for r in sound_rows
                            if r["duration_s"]
                            > EVENTSFX_LONG_SOUND_S],
            "tight_headroom": bool(
                headroom_db is not None
                and 0.0 <= headroom_db
                < EVENTSFX_TIGHT_HEADROOM_DB),
            "out_of_order": bool(out_of_order),
            "caption_coverage": round(
                cap_covered / duration, 6),
            "fast_captions": fast,
            "no_sounds": not sound_rows,
            "no_events": not event_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def eventsfx_at(title, sounds, events, duration_s, time_s,
                **kwargs):
    """Active voices and next event at one time;
    out-of-range refused."""
    req = eventsfx_compile(title, sounds, events,
                           duration_s, **kwargs)
    when = _num(time_s, "time")
    if when < 0 or when > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (when, req["duration_s"]))
    active = [v for v in req["track"]
              if v["start_s"] <= when < v["effective_end_s"]
              or (when == req["duration_s"]
                  and v["effective_end_s"] == when)]
    upcoming = [(r["time_s"], r["id"])
                for r in req["events"]
                if r["time_s"] >= when]
    next_event = min(upcoming) if upcoming else None
    return {
        "t": round(when, 6),
        "frame": int(round(when * req["fps"])),
        "active": [v["event"] for v in active],
        "sounds": [v["sound"] for v in active],
        "variations": {v["event"]: v["variation"]
                       for v in active},
        "effective_gain_db": {
            v["event"]: v["effective_gain_db"]
            for v in active},
        "pan": {v["event"]: v["pan"] for v in active},
        "next_event": ({"time_s": next_event[0],
                        "event": next_event[1]}
                       if next_event else None)}


def eventsfx_track_json_text(title, sounds, events,
                             duration_s, **kwargs):
    """Exportable scored track as JSON text."""
    req = eventsfx_compile(title, sounds, events,
                           duration_s, **kwargs)
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "fps": req["fps"],
               "max_voices": req["max_voices"],
               "headroom_db": req["stats"]["headroom_db"],
               "max_polyphony":
                   req["stats"]["max_polyphony"],
               "sha256": req["sha256"],
               "sounds": req["sounds"],
               "events": req["events"],
               "track": req["track"],
               "suppressed": req["suppressed"],
               "dropped": req["dropped"],
               "stolen": req["stolen"]}
    return json.dumps(payload, indent=2,
                      ensure_ascii=False) + "\n"


def eventsfx_track_csv_text(title, sounds, events,
                            duration_s, **kwargs):
    """Scored-track rows as CSV text."""
    payload = json.loads(eventsfx_track_json_text(
        title, sounds, events, duration_s, **kwargs))
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["event", "label", "kind", "sound",
                     "variation", "time_s", "start_s",
                     "end_s", "sync_offset_ms",
                     "intensity", "distance_m", "pan",
                     "effective_gain_db", "priority",
                     "stolen"])
    for row in payload["track"]:
        writer.writerow([
            row["event"], row["label"], row["kind"],
            row["sound"], row["variation"], row["time_s"],
            row["start_s"], row["end_s"],
            row["sync_offset_ms"], row["intensity"],
            row["distance_m"], row["pan"],
            row["effective_gain_db"], row["priority"],
            row["stolen"]])
    return buffer.getvalue()


def eventsfx_chapters_text(title, sounds, events,
                           duration_s, **kwargs):
    """One chapter line per voice + suppressed rows."""
    req = eventsfx_compile(title, sounds, events,
                           duration_s, **kwargs)
    rows = []
    for voice in req["track"]:
        rows.append(
            "voice %s %s %s var %d %.2f-%.2f offset "
            "%.1fms gain %.1f pan %.2f %s"
            % (voice["event"], voice["kind"],
               voice["sound"], voice["variation"],
               voice["start_s"],
               voice["effective_end_s"],
               voice["sync_offset_ms"],
               voice["effective_gain_db"], voice["pan"],
               voice["label"]))
    for row in req["suppressed"]:
        rows.append(
            "suppressed %s %s %.2f cooldown %.2fs"
            % (row["event"], row["sound"], row["start_s"],
               row["cooldown_s"]))
    for row in req["stolen"]:
        rows.append(
            "stolen %s %s by %s at %.2f"
            % (row["event"], row["sound"],
               row["stolen_by"], row["at_s"]))
    for row in req["dropped"]:
        rows.append(
            "dropped %s %s %.2f blocked by %s"
            % (row["event"], row["sound"], row["start_s"],
               row["blocked_by"]))
    return "\n".join(rows) + "\n"


def eventsfx_manifest_text(title, sounds, events,
                           duration_s, **kwargs):
    """Eventsfx manifest with voice counts."""
    req = eventsfx_compile(title, sounds, events,
                           duration_s, **kwargs)
    st = req["stats"]
    rows = ["# eventsfx %s %.3fs %dfps %d sounds "
            "%d events %d voices polyphony %d "
            "max-offset %.1fms headroom %s "
            "captions %.0f%% sha %s"
            % (req["title"], req["duration_s"], req["fps"],
               st["sounds"], st["events"], st["voices"],
               st["max_polyphony"],
               st["max_sync_offset_ms"],
               st["headroom_db"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for voice in req["track"]:
        rows.append(
            "voice %s %s var %d %.2f-%.2f gain %.1f %s"
            % (voice["event"], voice["sound"],
               voice["variation"], voice["start_s"],
               voice["effective_end_s"],
               voice["effective_gain_db"], voice["label"]))
    rows.append(
        "suppressed %s dropped %s stolen %s unused %s"
        % (st["suppressed"] or "none",
           st["dropped"] or "none",
           st["stolen"] or "none",
           st["unused_sounds"] or "none"))
    return "\n".join(rows) + "\n"


def _lanes(req):
    return [r["id"] for r in req["sounds"]] or ["none"]


def eventsfx_png_bytes(title, sounds, events, duration_s,
                       **kwargs):
    """Voice lanes per sound + event markers sheet."""
    from PIL import Image, ImageDraw
    req = eventsfx_compile(title, sounds, events,
                           duration_s, **kwargs)
    st = req["stats"]
    lanes = _lanes(req)
    height = 150 + len(lanes) * 92
    img = Image.new("RGB", (1100, height), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "eventsfx %s: %d sounds %d events "
              "%d voices polyphony %d"
              % (req["title"], st["sounds"], st["events"],
                 st["voices"], st["max_polyphony"]),
              fill=(240, 240, 245))
    duration = max(req["duration_s"], 0.001)
    for index, lane in enumerate(lanes):
        y0 = 70 + index * 92
        draw.rectangle([30, y0, 1070, y0 + 76],
                       outline=(200, 200, 215), width=2)
        draw.text((40, y0 + 6), lane, fill=(240, 240, 245))
        colour = _COLOURS_RGB[index % len(_COLOURS_RGB)]
        for voice in [v for v in req["track"]
                      if v["sound"] == lane]:
            x0 = 150 + int(900 * voice["start_s"] / duration)
            x1 = 150 + int(
                900 * voice["effective_end_s"] / duration)
            draw.rectangle([x0, y0 + 28, max(x1, x0 + 4),
                            y0 + 62], fill=(52, 72, 110),
                           outline=colour)
            draw.text((x0 + 4, y0 + 34),
                      "%s v%d" % (voice["event"],
                                  voice["variation"]),
                      fill=(240, 240, 245))
            hx = 150 + int(900 * voice["time_s"] / duration)
            draw.line([hx, y0 + 24, hx, y0 + 68],
                      fill=colour, width=2)
    notes = [
        "headroom %s dB peak %.3f at %.2fs max-offset "
        "%.1fms captions %.0f%%"
        % (st["headroom_db"], st["peak_linear"],
           st["peak_at_s"], st["max_sync_offset_ms"],
           100 * st["caption_coverage"]),
        "suppressed %s dropped %s stolen %s unused %s"
        % (st["suppressed"] or "none",
           st["dropped"] or "none",
           st["stolen"] or "none",
           st["unused_sounds"] or "none"),
        "eventsfx sha %s" % req["sha256"][:16]]
    y = height - 76
    for note in notes:
        draw.text((30, y), note[:88], fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def eventsfx_svg_text(title, sounds, events, duration_s,
                      **kwargs):
    """Voice lanes + event marks as SVG."""
    req = eventsfx_compile(title, sounds, events,
                           duration_s, **kwargs)
    duration = max(req["duration_s"], 0.001)
    lanes = _lanes(req)
    height = 110 + len(lanes) * 100
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="%d">' % height,
           '<rect width="1100" height="%d" '
           'fill="#181820"/>' % height]
    for index, lane in enumerate(lanes):
        y0 = 50 + index * 100
        out.append(
            '<rect id="lane-%s" x="30" y="%d" width="1040" '
            'height="84" fill="none" stroke="#c8c8d7" '
            'stroke-width="2"/>' % (lane, y0))
        out.append(
            '<text x="40" y="%d" fill="#f0f0f5" '
            'font-size="13">%s</text>' % (y0 + 20, lane))
        colour = _COLOURS_HEX[index % len(_COLOURS_HEX)]
        for voice in [v for v in req["track"]
                      if v["sound"] == lane]:
            x0 = 150 + int(900 * voice["start_s"] / duration)
            width = max(4, int(900 * (
                voice["effective_end_s"]
                - voice["start_s"]) / duration))
            out.append(
                '<rect id="voice-%s" x="%d" y="%d" '
                'width="%d" height="40" fill="#34486e" '
                'stroke="%s"/>'
                % (voice["event"], x0, y0 + 30, width,
                   colour))
            out.append(
                '<text x="%d" y="%d" fill="#f0f0f5" '
                'font-size="12">%s v%d</text>'
                % (x0 + 4, y0 + 54, voice["event"],
                   voice["variation"]))
            hx = 150 + int(900 * voice["time_s"] / duration)
            out.append(
                '<line id="event-%s" x1="%d" y1="%d" '
                'x2="%d" y2="%d" stroke="%s" '
                'stroke-width="2"/>'
                % (voice["event"], hx, y0 + 26, hx,
                   y0 + 76, colour))
    out.append(
        '<text x="30" y="%d" fill="#b4f0c8" '
        'font-size="13">eventsfx %s: %d voices, '
        'polyphony %d, headroom %s dB</text>'
        % (height - 20, req["title"],
           req["stats"]["voices"],
           req["stats"]["max_polyphony"],
           req["stats"]["headroom_db"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 24),
            "captions": d.get("captions"),
            "max_voices": d.get(
                "max_voices", EVENTSFX_DEFAULT_MAX_VOICES),
            "strict_cooldown": d.get(
                "strict_cooldown", False),
            "sync_tolerance_ms": d.get(
                "sync_tolerance_ms",
                EVENTSFX_SYNC_TOLERANCE_MS)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("eventsfx-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("eventsfx-licence", "error",
            "licence %r is not contract-only "
            "(SkillBay Event-Scored SFX licence "
            "unverified; host outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = eventsfx_compile(
            d.get("title"), d.get("sounds"),
            d.get("events"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("eventsfx-invalid-input", "error", str(exc),
            "declare sounds/events the compiler can hold",
            "library")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"sounds": st["sounds"],
                 "events": st["events"],
                 "voices": st["voices"],
                 "headroom_db": st["headroom_db"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["no_sounds"] or st["no_events"],
             "eventsfx-empty", "error",
             "no sounds or no events declared",
             "declare a library and events", "library"),
            (st["duplicate_sounds"]
             or st["duplicate_events"],
             "eventsfx-duplicate-id", "error",
             "duplicate sound id(s) %s event id(s) %s"
             % (st["duplicate_sounds"],
                st["duplicate_events"]),
             "one id per sound and event", "library"),
            (st["bad_sounds"], "eventsfx-bad-sound",
             "error", "bad sound(s) %s" % (st["bad_sounds"],),
             "variations, duration, gain, priority, "
             "cooldown, voice cap", "library"),
            (st["bad_events"], "eventsfx-bad-event",
             "error", "bad event(s) %s" % (st["bad_events"],),
             "kind, intensity 0..1, distance, pan",
             "events"),
            (st["unknown_sounds"],
             "eventsfx-unknown-sound", "error",
             "event(s) reference unknown sound(s): %s"
             % (st["unknown_sounds"],),
             "reference declared sounds", "events"),
            (st["sync_off"], "eventsfx-sync-off", "error",
             "sync offset(s) beyond %.0fms: %s"
             % (proof["sync_tolerance_ms"], st["sync_off"]),
             "align SFX starts to visual events", "sync"),
            (st["strict_cooldown_violations"],
             "eventsfx-cooldown", "error",
             "strict cooldown retrigger(s): %s"
             % (st["strict_cooldown_violations"],),
             "space retriggers past the cooldown",
             "cooldown"),
            (st["headroom_db"] is not None
             and st["headroom_db"] < 0,
             "eventsfx-clipping", "error",
             "estimated peak %.3f clips (headroom "
             "%.2f dB)" % (st["peak_linear"],
                           st["headroom_db"] or 0.0),
             "lower gains for headroom", "cooldown"),
            (st["timeline_outside"],
             "eventsfx-timeline-outside", "error",
             "event/voice/caption outside the %.3fs "
             "piece: %s" % (proof["duration_s"],
                            st["timeline_outside"][:8]),
             "keep events inside the duration",
             "captioned"),
            (st["caption_coverage"] < 0.5,
             "eventsfx-caption-coverage", "error",
             "captions cover only %.0f%% of the "
             "timeline" % (100 * st["caption_coverage"]),
             "caption at least half the timeline",
             "captioned"),
            (st["unlabelled"], "eventsfx-unlabelled",
             "warning",
             "unlabelled id(s) %s" % (st["unlabelled"],),
             "label every sound and event", "library"),
            (st["suppressed"]
             and not st["strict_cooldown_violations"],
             "eventsfx-cooldown-suppressed", "warning",
             "cooldown-suppressed event(s): %s"
             % (st["suppressed"],),
             "space retriggers or shorten cooldown",
             "cooldown"),
            (st["stolen"], "eventsfx-voice-stolen",
             "warning", "voice(s) stolen: %s" % (st["stolen"],),
             "raise voice caps or thin events", "voices"),
            (st["dropped"], "eventsfx-voice-dropped",
             "warning",
             "event(s) dropped, voices full: %s"
             % (st["dropped"],),
             "raise caps or priority", "voices"),
            (st["unused_sounds"], "eventsfx-unused-sound",
             "warning",
             "sound(s) never scored: %s"
             % (st["unused_sounds"],),
             "use or drop declared sounds", "library"),
            (st["long_sounds"], "eventsfx-long-sound",
             "warning",
             "sound(s) over %.0fs: %s"
             % (EVENTSFX_LONG_SOUND_S, st["long_sounds"]),
             "split long sounds", "library"),
            (st["tight_headroom"],
             "eventsfx-tight-headroom", "warning",
             "headroom only %.2f dB"
             % (st["headroom_db"] or 0.0,),
             "leave loudness headroom", "cooldown"),
            (st["duplicate_labels"],
             "eventsfx-duplicate-label", "warning",
             "label(s) shared: %s"
             % (st["duplicate_labels"],),
             "one label per item", "events"),
            (st["out_of_order"], "eventsfx-out-of-order",
             "warning",
             "events declared out of time order",
             "declare events in timeline order", "events"),
            (st["fast_captions"], "eventsfx-fast-caption",
             "warning",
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
                add("eventsfx-rendered-mismatch", "error",
                    "rendered eventsfx compile differs "
                    "from eventsfx_compile output",
                    "ship eventsfx_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in EVENTSFX_STATUSES:
        add("eventsfx-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("eventsfx-output-failed", "error",
            "eventsfx marked failed",
            "rescore the events; do not ship", "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "eventsfx", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "eventsfx",
        ("board", "licence", "title", "sounds",
         "events", "duration_s"),
        _compile_kwargs)


def eventsfx_plan(d):
    """Plan the eventsfx gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "sounds", "events", "duration_s", "fps",
    "captions", "max_voices", "strict_cooldown",
    "sync_tolerance_ms", "rendered":
    <eventsfx_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("eventsfx", _normalise,
                      _evaluate, d)


def eventsfx_check(plan):
    """Validate a :func:`eventsfx_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("eventsfx", "a", _evaluate,
                       eventsfx_coverage, plan)


def eventsfx_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(eventsfx_check,
                        eventsfx_text, plan)


def eventsfx_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("eventsfx", eventsfx_check, plan)


def eventsfx_coverage():
    """The seven eventsfx guarantees, all enforced,
    plus honest pipeline coverage: this module scores
    the declared library itself (variations, sync
    offsets, intensity/distance/pan gain, voice
    allocation and stealing, cooldown suppression,
    headroom, scored track JSON/CSV export, caption
    coverage); the SFX host (SkillBay Event-Scored
    SFX licence unverified, contract only), audio
    rendering and host file write stay outside."""
    return _gate_coverage(
        EVENTSFX_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("library", "covered",
             "variations, gain, priority, cooldown, caps"),
            ("events", "covered",
             "kind, time, sound ref, intensity, pan"),
            ("sync", "covered",
             "offset applied, tolerance measured"),
            ("voices", "covered",
             "round-robin, caps, stealing, drops"),
            ("cooldown", "covered",
             "suppression, headroom, track JSON/CSV"),
            ("captioned", "covered",
             "coverage, reading speed, renders")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, sounds,
    events, duration_s} فيُجمَّع المسار هنا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("eventsfx needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("sounds") is None \
                or bundle.get("events") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "eventsfx needs rendered, or "
                "title+sounds+events+duration_s")
        bundle["rendered"] = eventsfx_compile(
            bundle["title"], bundle["sounds"],
            bundle["events"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = eventsfx_report(eventsfx_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة المؤثرات المُسجَّلة على الأحداث: "
        "مكتبة أصوات معلنة ببدائل ودورة وكسب "
        "وأولوية وتهدئة وحد أصوات تُسجَّل على "
        "أحداث بصرية بنوع ووقت ومرجع صوت وشدّة "
        "ومسافة وبان وانحراف مزامنة فتُختار "
        "البدائل بالتناوب ويُحسب الكسب الفعّال "
        "وتُخصَّص الأصوات وتُسرق أو تُسقَط "
        "ويُكبَت داخل التهدئة ويُقدَّر هامش "
        "العلوّ ويُصدَّر المسار JSON وCSV، "
        "وخارج المزامنة والمجهول والقاصّ "
        "والصارم التهدئة يحظرون، وورقة مسارات "
        "PNG ومخطط SVG وفصول وبيان قبل الشحن "
        "(eventsfx event scored sfx sounds "
        "variations sync offset voices cooldown "
        "stealing intensity distance pan "
        "headroom track)",
        "board{name}, licence, title, sounds, "
        "events, duration_s, fps?, captions?, "
        "max_voices?, strict_cooldown?, "
        "sync_tolerance_ms?, rendered? | "
        "title+sounds+events+duration_s, accepted?"),
}
