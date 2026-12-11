"""بوابة مزامنة السرد مع الصورة (film.narrsync).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``narrsync`` في القلم الحي (run 122،
515cd55..54ff44b): سطور نص سردي معلنة (معرّف
وعنوان ونص ومشهد مرساة وصوت وفتحة صورة ولقطة
توليف مقاسة وزمن مهمة) ومشاهد صورة معلنة
تُجمَّع محليًا: اللقطات تُوضَع بترتيب الإعلان
(لا قبل الفتحة ولا داخل اللقطة السابقة مع فجوة
دنيا)، والانجراف التراكمي ونسبة ملاءمة اللقطة
وعامل إعادة التوقيت وفيض المشهد وسرعة القراءة
تُقاس لكل سطر، ومهام التوليف تُجدوَل قائميًا
على العمال المتوازين المعلنين (زمن الإتمام
وأحمال العمال والتسريع مقابل التسلسلي)،
وتغطية التعليقات تُقاس، وورقة PNG وخريطة SVG
وفصول وبيان تُجمَّع حتميًا وتُهشَّم. نموذج
narrator-studio مدروس منها (رخصته غير موثقة،
MIT حسب مقال فقط كما دوّن القلم؛ المضيف نفسه
غير مضمّن) — عقد فقط، لا مضيف ولا كود منسوخ،
ولا يُدّعى أن توليف صوت حقيقي نُفّذ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـnarrsync في الوردة):
``film.subdub`` ترجمة ودبلجة ولجنة، و``bisub``
قرن مساري ترجمة، و``subalign`` محاذاة ترجمة
بزمن الكلام، و``retake`` تجميع لقطات سطر واحد؛
لا شيء قبلها وضع لقطات سرد مقاسة في فتحات
صورة وحسب الانجراف التراكمي وجدوَل مهام
التوليف على عمال متوازين.

- :func:`narrsync_compile` تجميع السطور
  والمشاهد والوضع والجدولة وقياسها.
- :func:`narrsync_at` السطر الموضوع عند زمن.
- :func:`narrsync_png_bytes` ورقة اتصال PNG.
- :func:`narrsync_svg_text` خريطة الوضع SVG.
- :func:`narrsync_chapters_text` فصول السطور.
- :func:`narrsync_manifest_text` بيان التجميع.
- البوابة ``narrsync_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, lines, scenes, duration_s, captions,
  workers, max_drift_s, max_retime, max_cps,
  min_gap_s, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف narrator-studio (رخصة غير
موثقة، عقد فقط) وأي توليف TTS أو تصيير صوت
يبقون خارجًا؛ البوابة تجمّع وتضع وتجدوِل
وتحكم هنا محليًا.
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

CAPABILITY = "film.narrsync"

NARRSYNC_GUARANTEES = (
    ("declared", "board named and licence "
     "contract-only (narrator-studio licence "
     "unverified, MIT per article only; host stays "
     "outside, no code copied)"),
    ("tracked", "script lines and picture scenes "
     "carry id, span and label; duplicates, empty "
     "and unlabelled entries named"),
    ("voiced", "every line carries a measured "
     "synthesis take; take vs slot fit ratio and "
     "the retime factor needed are measured"),
    ("aligned", "takes placed in declared order "
     "never start before their slot or inside the "
     "previous take; cumulative drift, scene "
     "overflow and gaps measured per line"),
    ("scheduled", "synthesis jobs list-scheduled "
     "onto the declared parallel workers; makespan, "
     "worker loads and speedup vs serial measured"),
    ("captioned", "caption coverage of the "
     "timeline and reading speed measured; "
     "captions under half the timeline block"),
    ("rendered", "contact sheet, SVG timeline, "
     "chapters and manifest compiled "
     "deterministically and hashed; tampered "
     "blocks"),
)
NARRSYNC_STATUSES = ("completed", "failed")
NARRSYNC_MAX_ITEMS = 65536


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
    if value is None:
        return []
    if not isinstance(value, (list, tuple)) \
            or len(value) > NARRSYNC_MAX_ITEMS:
        raise ValueError("%s must be a list" % name)
    return value


def _text(value):
    return str(value or "").strip()


def _parse_scenes(scenes, duration):
    rows, counts = [], {}
    for raw in scenes:
        if not isinstance(raw, dict):
            raise ValueError("scene must be a dict")
        sid = _text(raw.get("id"))
        start = _num(raw.get("start_s"), "scene start_s")
        end = _num(raw.get("end_s"), "scene end_s")
        if not sid or end <= start or start < 0:
            raise ValueError(
                "scene needs id and 0 <= start < end")
        counts[sid] = counts.get(sid, 0) + 1
        rows.append({
            "id": sid, "start_s": round(start, 6),
            "end_s": round(end, 6),
            "label": _text(raw.get("label")),
            "outside": bool(end > duration)})
    duplicates = sorted(k for k, v in counts.items()
                        if v > 1)
    by_id = {}
    for row in rows:
        by_id.setdefault(row["id"], row)
    return rows, duplicates, by_id


def _parse_lines(lines, duration, by_scene, min_gap):
    rows, counts = [], {}
    cursor = None
    for raw in lines:
        if not isinstance(raw, dict):
            raise ValueError("line must be a dict")
        lid = _text(raw.get("id"))
        start = _num(raw.get("slot_start_s"),
                     "slot_start_s")
        end = _num(raw.get("slot_end_s"), "slot_end_s")
        if not lid or end <= start or start < 0:
            raise ValueError(
                "line needs id and "
                "0 <= slot start < end")
        take = raw.get("take_s")
        take = None if take is None else _num(
            take, "take_s")
        job = raw.get("job_s")
        job = 0.0 if job is None else _num(job, "job_s")
        if (take is not None and take <= 0) or job < 0:
            raise ValueError("take_s > 0, job_s >= 0")
        counts[lid] = counts.get(lid, 0) + 1
        slot = end - start
        placed = start if cursor is None else max(
            start, cursor + min_gap)
        placed_end = placed + (take or 0.0)
        cursor = placed_end
        scene_id = _text(raw.get("scene"))
        scene = by_scene.get(scene_id)
        text = _text(raw.get("text"))
        rows.append({
            "id": lid,
            "label": _text(raw.get("label")),
            "text": text,
            "scene": scene_id,
            "voice": _text(raw.get("voice")),
            "slot_start_s": round(start, 6),
            "slot_end_s": round(end, 6),
            "slot_s": round(slot, 6),
            "take_s": None if take is None
            else round(take, 6),
            "job_s": round(job, 6),
            "fit_ratio": None if take is None
            else round(take / slot, 6),
            "retime": None if take is None
            else round(slot / take - 1.0, 6),
            "placed_start_s": round(placed, 6),
            "placed_end_s": round(placed_end, 6),
            "drift_s": round(placed - start, 6),
            "scene_overflow_s": None if scene is None
            else round(max(0.0, placed_end
                           - scene["end_s"]), 6),
            "cps": round(len(text) / slot, 6),
            "outside": bool(end > duration
                            or placed_end > duration)})
    duplicates = sorted(k for k, v in counts.items()
                        if v > 1)
    return rows, duplicates


def _schedule(lines, workers):
    loads = [0.0] * workers
    rows = []
    for row in lines:
        worker = min(range(workers),
                     key=lambda i: loads[i])
        rows.append({"line": row["id"],
                     "worker": worker,
                     "start_s": round(loads[worker], 6),
                     "end_s": round(
                         loads[worker] + row["job_s"], 6)})
        loads[worker] += row["job_s"]
    return rows, loads


def _parse_captions(captions, duration):
    rows, spans, fast = [], [], []
    for raw in captions:
        if not isinstance(raw, dict):
            raise ValueError("caption must be a dict")
        start = _num(raw.get("start_s"), "caption start_s")
        end = _num(raw.get("end_s"), "caption end_s")
        if end <= start or start < 0:
            raise ValueError(
                "caption needs 0 <= start < end")
        text = _text(raw.get("text"))
        wps = len(text.split()) / (end - start)
        rows.append({
            "start_s": round(start, 6),
            "end_s": round(end, 6), "text": text,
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


def narrsync_compile(title, lines, scenes,
                     duration_s, captions=None,
                     workers=2, max_drift_s=0.5,
                     max_retime=0.15, max_cps=20.0,
                     min_gap_s=0.08):
    """Compile declared narration lines (picture slot,
    anchored scene, measured synthesis take, job
    time) and picture scenes: takes are placed in
    declared order never before their slot or inside
    the previous take, cumulative drift, fit ratio,
    retime factor and scene overflow are measured,
    and synthesis jobs are list-scheduled onto the
    declared workers. Missing takes, unknown scenes
    and outside spans are recorded for the gate to
    block, never silently dropped. Structural
    problems raise."""
    title = _text(title)
    if not title:
        raise ValueError("narrsync title required")
    duration = _num(duration_s, "duration_s")
    max_drift_s = _num(max_drift_s, "max_drift_s")
    max_retime = _num(max_retime, "max_retime")
    max_cps = _num(max_cps, "max_cps")
    min_gap_s = _num(min_gap_s, "min_gap_s")
    if min(duration, max_cps) <= 0 or max_drift_s < 0 \
            or max_retime < 0 or min_gap_s < 0:
        raise ValueError(
            "duration/cps > 0, drift, "
            "retime and gap >= 0")
    if not isinstance(workers, int) \
            or isinstance(workers, bool) \
            or not 1 <= workers <= 1024:
        raise ValueError("workers must be 1..1024")
    lines = _check_list("lines", lines)
    scenes = _check_list("scenes", scenes)
    captions = _check_list("captions", captions)
    scene_rows, dup_scenes, by_scene = _parse_scenes(
        scenes, duration)
    line_rows, dup_lines = _parse_lines(
        lines, duration, by_scene, min_gap_s)
    schedule, loads = _schedule(line_rows, workers)
    serial = sum(r["job_s"] for r in line_rows)
    makespan = max(loads) if loads else 0.0
    caption_rows, covered, fast_captions = \
        _parse_captions(captions, duration)
    starts = [r["slot_start_s"] for r in line_rows]
    overlaps = [[a["id"], b["id"]]
                for i, a in enumerate(line_rows)
                for b in line_rows[i + 1:]
                if a["slot_start_s"] < b["slot_end_s"]
                and b["slot_start_s"] < a["slot_end_s"]]
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "workers": workers,
        "max_drift_s": round(max_drift_s, 6),
        "max_retime": round(max_retime, 6),
        "max_cps": round(max_cps, 6),
        "min_gap_s": round(min_gap_s, 6),
        "lines": line_rows, "scenes": scene_rows,
        "captions": caption_rows,
        "schedule": schedule,
        "stats": {
            "lines": len(line_rows),
            "scenes": len(scene_rows),
            "captions": len(caption_rows),
            "voices": sorted({r["voice"]
                              for r in line_rows
                              if r["voice"]}),
            "missing_take": [r["id"] for r in line_rows
                             if r["take_s"] is None],
            "unknown_scene": [r["id"]
                              for r in line_rows
                              if r["scene"]
                              not in by_scene],
            "duplicate_lines": dup_lines,
            "duplicate_scenes": dup_scenes,
            "outside_lines": [r["id"]
                              for r in line_rows
                              if r["outside"]],
            "outside_scenes": [r["id"]
                               for r in scene_rows
                               if r["outside"]],
            "unlabelled_lines": [r["id"]
                                 for r in line_rows
                                 if not r["label"]],
            "unlabelled_scenes": [r["id"]
                                  for r in scene_rows
                                  if not r["label"]],
            "empty_text": [r["id"] for r in line_rows
                           if not r["text"]],
            "drift_over": [r["id"] for r in line_rows
                           if r["drift_s"]
                           > max_drift_s],
            "max_drift_s": round(max(
                [r["drift_s"] for r in line_rows]
                or [0.0]), 6),
            "final_drift_s": round(
                line_rows[-1]["drift_s"]
                if line_rows else 0.0, 6),
            "retime_over": [r["id"] for r in line_rows
                            if r["retime"] is not None
                            and abs(r["retime"])
                            > max_retime],
            "scene_overflow": [
                r["id"] for r in line_rows
                if r["scene_overflow_s"]],
            "fast_reading": [r["id"] for r in line_rows
                             if r["cps"] > max_cps],
            "max_cps": round(max(
                [r["cps"] for r in line_rows]
                or [0.0]), 6),
            "slot_coverage": round(min(1.0, sum(
                r["slot_s"] for r in line_rows)
                / duration), 6),
            "placed_coverage": round(min(1.0, sum(
                r["take_s"] or 0.0
                for r in line_rows) / duration), 6),
            "serial_job_s": round(serial, 6),
            "makespan_s": round(makespan, 6),
            "speedup": round(serial / makespan, 6)
            if makespan > 0 else 0.0,
            "worker_loads_s": [round(v, 6)
                               for v in loads],
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "overlaps": overlaps,
            "out_of_order": sum(
                1 for a, b in zip(starts, starts[1:])
                if b < a),
            "duplicate_starts": len(starts)
            - len(set(starts)),
            "no_lines": not line_rows,
            "no_scenes": not scene_rows}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def narrsync_at(title, lines, scenes, duration_s,
                time_s, **kwargs):
    """Narration line placed at one time (or None in
    a gap); out-of-range refused."""
    req = narrsync_compile(title, lines, scenes,
                           duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t >= req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    active = None
    for row in req["lines"]:
        if row["placed_start_s"] <= t \
                < row["placed_end_s"]:
            active = row
            break
    return {"t": round(t, 6),
            "line": None if active is None
            else active["id"],
            "scene": None if active is None
            else active["scene"],
            "text": None if active is None
            else active["text"],
            "drift_s": None if active is None
            else active["drift_s"],
            "fit_ratio": None if active is None
            else active["fit_ratio"]}


def narrsync_chapters_text(title, lines, scenes,
                           duration_s, **kwargs):
    """One chapter line per placed narration line."""
    req = narrsync_compile(title, lines, scenes,
                           duration_s, **kwargs)
    rows = ["line %.3f..%.3f %s [%s] drift %+.3fs "
            "%s" % (r["placed_start_s"],
                    r["placed_end_s"], r["id"],
                    r["scene"], r["drift_s"],
                    r["text"]) for r in req["lines"]]
    return "\n".join(rows) + ("\n" if rows else "")


def narrsync_manifest_text(title, lines, scenes,
                           duration_s, **kwargs):
    """Narration-sync manifest."""
    req = narrsync_compile(title, lines, scenes,
                           duration_s, **kwargs)
    st = req["stats"]
    rows = ["# narrsync %s %.3fs %d lines %d scenes "
            "workers %d makespan %.3fs speedup %.2fx "
            "max-drift %.3fs captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["lines"], st["scenes"],
               req["workers"], st["makespan_s"],
               st["speedup"], st["max_drift_s"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for r in req["scenes"]:
        rows.append("scene %s %.3f..%.3f %s"
                    % (r["id"], r["start_s"],
                       r["end_s"], r["label"]))
    for r in req["lines"]:
        rows.append(
            "line %s slot %.3f..%.3f placed "
            "%.3f..%.3f take %s fit %s retime %s "
            "drift %+.3fs overflow %s %s"
            % (r["id"], r["slot_start_s"],
               r["slot_end_s"], r["placed_start_s"],
               r["placed_end_s"], r["take_s"],
               r["fit_ratio"], r["retime"],
               r["drift_s"], r["scene_overflow_s"],
               r["text"]))
    for job in req["schedule"]:
        rows.append("job %s worker %d %.3f..%.3fs"
                    % (job["line"], job["worker"],
                       job["start_s"], job["end_s"]))
    for cap in req["captions"]:
        rows.append("caption %.3f..%.3f %s"
                    % (cap["start_s"], cap["end_s"],
                       cap["text"]))
    rows.append("drift-over %s retime-over %s "
                "overflow %s missing-take %s"
                % (st["drift_over"], st["retime_over"],
                   st["scene_overflow"],
                   st["missing_take"]))
    return "\n".join(rows) + "\n"


def narrsync_png_bytes(title, lines, scenes,
                       duration_s, **kwargs):
    """Contact sheet: scene/slot/placed/caption."""
    from PIL import Image, ImageDraw
    req = narrsync_compile(title, lines, scenes,
                           duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "narrsync %s: %d lines %d scenes "
              "workers %d makespan %.2fs"
              % (req["title"], st["lines"],
                 st["scenes"], req["workers"],
                 st["makespan_s"]),
              fill=(240, 240, 245))
    total = max(req["duration_s"], 1e-9)

    def x_of(t):
        return 130 + t / total * 920

    for name, y in (("scene", 70), ("slot", 170),
                    ("placed", 270), ("caption", 370)):
        draw.text((30, y + 8), name,
                  fill=(180, 180, 195))
        draw.line([130, y + 18, 1050, y + 18],
                  fill=(70, 76, 96))
    for r in req["scenes"]:
        draw.rectangle([x_of(r["start_s"]), 70,
                        x_of(r["end_s"]), 116],
                       outline=(95, 209, 201), width=2)
        draw.text((x_of(r["start_s"]) + 4, 74),
                  r["id"] + " " + r["label"][:14],
                  fill=(180, 240, 230))
    for r in req["lines"]:
        draw.rectangle([x_of(r["slot_start_s"]), 170,
                        x_of(r["slot_end_s"]), 216],
                       outline=(150, 190, 255), width=2)
        draw.text((x_of(r["slot_start_s"]) + 4, 174),
                  r["id"] + " " + r["label"][:14],
                  fill=(190, 215, 255))
        draw.text((x_of(r["slot_start_s"]) + 4, 190),
                  r["text"][:30],
                  fill=(170, 195, 240))
        bad = r["drift_s"] > req["max_drift_s"] \
            or bool(r["scene_overflow_s"]) \
            or r["take_s"] is None
        colour = (240, 140, 140) if bad \
            else (120, 220, 140)
        draw.rectangle(
            [x_of(r["placed_start_s"]), 270,
             x_of(max(r["placed_end_s"],
                      r["placed_start_s"] + 0.01)),
             316], outline=colour, width=2)
        draw.text((x_of(r["placed_start_s"]) + 4, 274),
                  "%s drift %+.2fs"
                  % (r["id"], r["drift_s"]),
                  fill=(200, 245, 210))
        draw.text((x_of(r["placed_start_s"]) + 4, 290),
                  "fit %s retime %s"
                  % (r["fit_ratio"], r["retime"]),
                  fill=(180, 230, 195))
    for cap in req["captions"]:
        draw.rectangle([x_of(cap["start_s"]), 370,
                        x_of(cap["end_s"]), 400],
                       outline=(200, 120, 220), width=1)
        draw.text((x_of(cap["start_s"]) + 4, 378),
                  cap["text"][:28],
                  fill=(225, 190, 245))
    notes = [
        "placed cov %.0f%% slot cov %.0f%% "
        "captions %.0f%% max drift %.3fs final "
        "%+.3fs" % (100 * st["placed_coverage"],
                    100 * st["slot_coverage"],
                    100 * st["caption_coverage"],
                    st["max_drift_s"],
                    st["final_drift_s"]),
        "jobs serial %.2fs makespan %.2fs speedup "
        "%.2fx loads %s" % (st["serial_job_s"],
                            st["makespan_s"],
                            st["speedup"],
                            st["worker_loads_s"]),
        "drift-over %s retime-over %s overflow %s"
        % (st["drift_over"] or "none",
           st["retime_over"] or "none",
           st["scene_overflow"] or "none"),
        "rows = scene / slot / placed / caption; "
        "red placed = sync fault",
        "narrsync sha %s" % req["sha256"][:16]]
    y = 450
    for note in notes:
        draw.text((90, y), note, fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def narrsync_svg_text(title, lines, scenes,
                      duration_s, **kwargs):
    """Narration placement timeline as SVG."""
    req = narrsync_compile(title, lines, scenes,
                           duration_s, **kwargs)
    st = req["stats"]
    total = max(req["duration_s"], 1e-9)

    def x_of(t):
        return 40 + t / total * 1020

    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="1100" height="420">',
             '<rect width="1100" height="420" '
             'fill="#181820"/>',
             '<text x="40" y="30" fill="#f0f0f5" '
             'font-size="16">narrsync %s: %d lines, '
             '%d scenes, makespan %.2fs</text>'
             % (req["title"], st["lines"],
                st["scenes"], st["makespan_s"])]
    for r in req["scenes"]:
        parts.append(
            '<rect x="%.1f" y="60" width="%.1f" '
            'height="44" fill="none" '
            'stroke="#5fd1c9"/><text x="%.1f" '
            'y="86" fill="#b4f0e6" '
            'font-size="11">%s %s</text>'
            % (x_of(r["start_s"]),
               x_of(r["end_s"]) - x_of(r["start_s"]),
               x_of(r["start_s"]) + 4, r["id"],
               r["label"][:18]))
    for r in req["lines"]:
        parts.append(
            '<rect x="%.1f" y="140" width="%.1f" '
            'height="44" fill="none" '
            'stroke="#96beff"/><text x="%.1f" '
            'y="166" fill="#c3d9ff" '
            'font-size="11">%s slot %.1fcps</text>'
            '<rect x="%.1f" y="230" width="%.1f" '
            'height="44" fill="none" '
            'stroke="#78dc8c"/><text x="%.1f" '
            'y="256" fill="#c8f5d2" '
            'font-size="11">%s drift %+.2fs</text>'
            % (x_of(r["slot_start_s"]),
               x_of(r["slot_end_s"])
               - x_of(r["slot_start_s"]),
               x_of(r["slot_start_s"]) + 4, r["id"],
               r["cps"], x_of(r["placed_start_s"]),
               x_of(r["placed_end_s"])
               - x_of(r["placed_start_s"]),
               x_of(r["placed_start_s"]) + 4, r["id"],
               r["drift_s"]))
    for cap in req["captions"]:
        parts.append(
            '<rect x="%.1f" y="310" width="%.1f" '
            'height="28" fill="#c878dc"/><text '
            'x="%.1f" y="328" fill="#142018" '
            'font-size="11">%s</text>'
            % (x_of(cap["start_s"]),
               x_of(cap["end_s"]) - x_of(cap["start_s"]),
               x_of(cap["start_s"]) + 4,
               cap["text"][:26]))
    parts.append(
        '<text x="40" y="395" fill="#b4b4c3" '
        'font-size="13">narrsync %s: max drift '
        '%.3fs, speedup %.2fx, captions %.0f%%'
        '</text>' % (req["title"], st["max_drift_s"],
                     st["speedup"],
                     100 * st["caption_coverage"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "workers": d.get("workers", 2),
            "max_drift_s": d.get("max_drift_s", 0.5),
            "max_retime": d.get("max_retime", 0.15),
            "max_cps": d.get("max_cps", 20.0),
            "min_gap_s": d.get("min_gap_s", 0.08)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) \
        else None
    if not isinstance(board, dict) \
            or not _text(board.get("name")):
        add("narrsync-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = _text(d.get("licence")).lower()
    if licence != "contract-only":
        add("narrsync-licence", "error",
            "licence %r is not contract-only "
            "(narrator-studio licence unverified; "
            "host outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = narrsync_compile(
            d.get("title"), d.get("lines"),
            d.get("scenes"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("narrsync-invalid-input", "error", str(exc),
            "declare lines/scenes the compiler "
            "can hold", "tracked")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"lines": st["lines"],
                 "scenes": st["scenes"],
                 "max_drift_s": st["max_drift_s"],
                 "makespan_s": st["makespan_s"],
                 "speedup": st["speedup"],
                 "sha256": proof["sha256"]}
        if st["no_lines"]:
            add("narrsync-no-lines", "error",
                "no narration lines declared",
                "declare the script lines", "tracked")
        if st["no_scenes"]:
            add("narrsync-no-scenes", "error",
                "no picture scenes declared",
                "declare the scenes lines anchor to",
                "tracked")
        if st["duplicate_lines"] \
                or st["duplicate_scenes"]:
            add("narrsync-duplicate-id", "error",
                "duplicate id(s) lines %s scenes %s"
                % (st["duplicate_lines"],
                   st["duplicate_scenes"]),
                "one id per line and scene", "tracked")
        if st["unknown_scene"]:
            add("narrsync-unknown-scene", "error",
                "line(s) %s anchor to an unknown "
                "scene" % (st["unknown_scene"],),
                "anchor lines to declared scenes",
                "tracked")
        if st["outside_lines"] or st["outside_scenes"]:
            add("narrsync-outside", "error",
                "line(s) %s scene(s) %s outside the "
                "timeline" % (st["outside_lines"],
                              st["outside_scenes"]),
                "keep spans inside the duration",
                "aligned")
        if st["missing_take"]:
            add("narrsync-missing-take", "error",
                "line(s) %s have no measured take"
                % (st["missing_take"],),
                "synthesise and measure every line",
                "voiced")
        if st["caption_coverage"] < 0.5:
            add("narrsync-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled_lines"] \
                or st["unlabelled_scenes"]:
            add("narrsync-unlabelled", "warning",
                "unlabelled line(s) %s scene(s) %s"
                % (st["unlabelled_lines"],
                   st["unlabelled_scenes"]),
                "label every line and scene",
                "tracked")
        if st["empty_text"]:
            add("narrsync-empty-text", "warning",
                "line(s) %s have empty text"
                % (st["empty_text"],),
                "write every narration line", "voiced")
        if st["drift_over"]:
            add("narrsync-drift", "warning",
                "line(s) %s drift past %.2fs "
                "(max %.3fs)"
                % (st["drift_over"],
                   proof["max_drift_s"],
                   st["max_drift_s"]),
                "shorten earlier takes or widen "
                "slots", "aligned")
        if st["retime_over"]:
            add("narrsync-retime", "warning",
                "line(s) %s need retime past %.0f%% "
                "to fit their slot"
                % (st["retime_over"],
                   100 * proof["max_retime"]),
                "re-voice at slot pace or move the "
                "slot", "voiced")
        if st["scene_overflow"]:
            add("narrsync-scene-overflow", "warning",
                "line(s) %s run past their scene end"
                % (st["scene_overflow"],),
                "trim the take or extend the scene",
                "aligned")
        if st["fast_reading"]:
            add("narrsync-fast-reading", "warning",
                "line(s) %s over %.0f chars/s"
                % (st["fast_reading"],
                   proof["max_cps"]),
                "shorten text or widen the slot",
                "captioned")
        if len(st["voices"]) > 1:
            add("narrsync-voice-mix", "warning",
                "lines use %d voices %s"
                % (len(st["voices"]), st["voices"]),
                "one narrator voice per film",
                "voiced")
        if st["overlaps"]:
            add("narrsync-overlap", "warning",
                "overlapping slot pair(s) %s"
                % (st["overlaps"],),
                "separate overlapping slots",
                "aligned")
        if st["fast_captions"]:
            add("narrsync-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if st["out_of_order"]:
            add("narrsync-out-of-order", "warning",
                "%d line(s) out of time order"
                % st["out_of_order"],
                "sort the line list", "aligned")
        if st["duplicate_starts"]:
            add("narrsync-duplicate-start", "warning",
                "%d duplicate slot start(s)"
                % st["duplicate_starts"],
                "one line per start", "aligned")
        if complete:
            if rendered != proof:
                add("narrsync-rendered-mismatch",
                    "error",
                    "rendered narrsync compile "
                    "differs from narrsync_compile "
                    "output",
                    "ship narrsync_compile(...) "
                    "verbatim", "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in NARRSYNC_STATUSES:
        add("narrsync-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("narrsync-output-failed", "error",
            "narrsync marked failed",
            "recompile the sync; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        "narrsync", raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(
        _raw_findings, _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, "narrsync",
        ("board", "licence", "title", "lines",
         "scenes", "duration_s"),
        _compile_kwargs)


def narrsync_plan(d):
    """Plan the narrsync gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "lines", "scenes", "duration_s", "captions",
    "workers", "max_drift_s", "max_retime",
    "max_cps", "min_gap_s",
    "rendered": <narrsync_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("narrsync", _normalise,
                      _evaluate, d)


def narrsync_check(plan):
    """Validate a :func:`narrsync_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("narrsync", "a", _evaluate,
                       narrsync_coverage, plan)


def narrsync_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(narrsync_check,
                        narrsync_text, plan)


def narrsync_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("narrsync", narrsync_check, plan)


def narrsync_coverage():
    """The seven narrsync guarantees, all enforced,
    plus honest pipeline coverage: this module
    places declared takes against slots/scenes,
    measures drift, retime and overflow, and
    schedules the synthesis jobs itself; the
    narrator-studio host (licence unverified,
    contract only), any TTS synthesis and audio
    rendering stay outside."""
    return _gate_coverage(NARRSYNC_GUARANTEES, [
        ("declared", "covered",
         "board, contract-only licence"),
        ("tracked", "covered",
         "lines/scenes declared"),
        ("voiced", "covered",
         "take fit ratio, retime factor"),
        ("aligned", "covered",
         "placement, drift, scene overflow"),
        ("scheduled", "covered",
         "worker makespan, loads, speedup"),
        ("captioned", "covered",
         "coverage, reading speed"),
        ("rendered", "covered",
         "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    lines, scenes, duration_s} فيُجمَّع البناء
    هنا (mode: "measure")؛ بلا مخرج تُحكم
    الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "narrsync needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("lines") is None \
                or bundle.get("scenes") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "narrsync needs rendered, or title+"
                "lines+scenes+duration_s")
        bundle["rendered"] = narrsync_compile(
            bundle["title"], bundle["lines"],
            bundle["scenes"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = narrsync_report(narrsync_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة مزامنة السرد مع الصورة: سطور سرد "
        "معلنة بفتحة صورة ومشهد مرساة ولقطة توليف "
        "مقاسة تُوضَع بترتيب الإعلان لا قبل الفتحة "
        "ولا داخل اللقطة السابقة، والانجراف "
        "التراكمي ونسبة الملاءمة وعامل إعادة "
        "التوقيت وفيض المشهد تُقاس، ومهام التوليف "
        "تُجدوَل على عمال متوازين بزمن إتمام "
        "وتسريع، والمفقود لقطته والمجهول مشهده "
        "وخارج الخط يحظرون، وتغطية التعليقات "
        "تُقاس، وورقة PNG وخريطة SVG وفصول "
        "وبيان قبل الشحن (narrsync narration sync "
        "slot take drift retime scene overflow "
        "worker makespan speedup)",
        "board{name}, licence, title, lines, "
        "scenes, duration_s, captions?, workers?, "
        "max_drift_s?, max_retime?, max_cps?, "
        "min_gap_s?, rendered? | "
        "title+lines+scenes+duration_s, accepted?"),
}
