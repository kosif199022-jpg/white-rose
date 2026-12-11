"""بوابة عقد الوسوم والبينغ-بونغ (film.pincel).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``pincel`` في القلم الحي (run 132،
7f640cf..4ed6aeb، هبطت كاملة أثناء دفعة
gridforge فضُمّنت بالترتيب): إطارات معلنة
بمدد إمساك ووسوم مسماة (نطاقات إطارات بتشغيل
أمامي/عكسي/بينغ-بونغ) وقائمة تشغيل بلفات،
تُوسَّع هنا محليًا إلى جدول إطارات دقيق لكل
نبضة على خط زمني واحد، مع قياس تغطية الوسوم
والتداخلات والإطارات غير الموسومة ومجاميع
اللفات وتغطية التعليقات؛ البينغ-بونغ لا يكرر
الطرفين أبدًا. نموذج amigo-labs/pincel مدروس
منها (MIT/Apache-2.0 حسب قائمة الموقع فقط،
غير موثقة كما دوّن القلم؛ المضيف نفسه غير
مضمّن) — عقد فقط، لا مضيف ولا كود منسوخ، ولا
يُدّعى أن أدوات رسم أو قشر بصل أو مصدّرات
حقيقية نُفّذت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل، ولا ذكر لـpincel في الوردة):
``film.cosprite`` وسوم نطاقات مجردة على سبرايت
محرر بلا تشغيل؛ ``film.inkstudio`` خلايا
إطار-بإطار وقشر بصل وتصدير؛ لا شيء قبلها
وسّع وسومًا وقائمة لفات إلى جدول نبضات دقيق
ببينغ-بونغ لا يكرر الطرفين.

- :func:`pincel_compile` تجميع الجدول وقياسه.
- :func:`pincel_at` النبضة النشطة عند زمن.
- :func:`pincel_png_bytes` ورقة اتصال PNG.
- :func:`pincel_svg_text` شريط النبضات SVG.
- :func:`pincel_chapters_text` فصول التشغيل.
- :func:`pincel_manifest_text` بيان التجميع.
- البوابة ``pincel_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, frames, tags, duration_s, captions,
  playlist, max_ticks, rendered, status, accepted}
  بسبع ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف amigo-labs/pincel (رخصة غير
موثقة، عقد فقط) وأدوات الرسم وقشر البصل
والمصدّرات وكتابة ملفات المضيف يبقون خارجًا؛
البوابة تجمّع وتقيس وتحكم هنا محليًا.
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

CAPABILITY = "film.pincel"

PINCEL_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(amigo-labs/pincel MIT/Apache-2.0 per site "
     "listing only, unverified; host stays outside, "
     "no code copied)"),
    ("framed", "every declared frame has one id, a "
     "positive hold duration and a measured place "
     "in the frame strip"),
    ("tagged", "named tags are valid frame ranges "
     "with a declared playback mode; tag coverage, "
     "untagged frames and overlaps measured"),
    ("played", "the playlist expands each tag play "
     "and loop count into an exact per-tick frame "
     "schedule; ping-pong never repeats endpoints"),
    ("timed", "the schedule tiles the declared "
     "duration from zero with exact tick start/end "
     "times and total loop accounting"),
    ("captioned", "caption coverage and reading "
     "speed are measured; captions under half block"),
    ("rendered", "timeline sheet, SVG tick strip, "
     "chapters and manifest compiled deterministically "
     "and hashed; tampered blocks"),
)
PINCEL_STATUSES = ("completed", "failed")
PINCEL_MAX_ITEMS = 65536
PINCEL_MODES = ("forward", "reverse", "pingpong")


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


def _dup_values(rows, key="id"):
    counts = {}
    for row in rows:
        counts[row[key]] = counts.get(row[key], 0) + 1
    return sorted(k for k, v in counts.items() if v > 1)


def _frame_rows(frames):
    rows = []
    for index, item in enumerate(frames or []):
        if not isinstance(item, dict):
            raise ValueError("frame must be a dict")
        fid = str(item.get("id") or "").strip()
        if not fid:
            raise ValueError("frame needs id")
        hold = _num(item.get("duration_ms", 100),
                    "frame duration_ms")
        if not 0 < hold <= 10000:
            raise ValueError(
                "frame duration_ms must be in (0, 10000]")
        rows.append({
            "index": index, "id": fid,
            "label": str(item.get("label") or "").strip(),
            "duration_ms": round(hold, 3)})
    return rows


def _expand(a, b, mode):
    seq = list(range(a, b + 1))
    if mode == "reverse":
        return seq[::-1]
    if mode == "pingpong" and len(seq) > 2:
        return seq + seq[-2:0:-1]
    return seq


def _tag_rows(tags, frame_rows):
    rows = []
    bad_ranges = []
    unknown_modes = set()
    cover = {}
    n_frames = len(frame_rows)
    for item in tags or []:
        if not isinstance(item, dict):
            raise ValueError("tag must be a dict")
        name = str(item.get("name")
                   or item.get("id") or "").strip()
        if not name:
            raise ValueError("tag needs name")
        a, b = item.get("from"), item.get("to")
        mode = str(item.get("mode")
                   or item.get("direction")
                   or "forward").strip().lower()
        if mode not in PINCEL_MODES:
            unknown_modes.add(mode or "(empty)")
            mode = "forward"
        valid = all(isinstance(v, int)
                    and not isinstance(v, bool)
                    for v in (a, b)) \
            and 0 <= a <= b < n_frames
        label = str(item.get("label") or "").strip()
        if not valid:
            bad_ranges.append("%s:%r..%r" % (name, a, b))
            rows.append({
                "name": name, "label": label,
                "from": a, "to": b, "mode": mode,
                "valid": False, "frames": [],
                "play_ms": 0.0})
            continue
        seq = _expand(a, b, mode)
        for i in range(a, b + 1):
            cover.setdefault(i, []).append(name)
        rows.append({
            "name": name, "label": label,
            "from": a, "to": b, "mode": mode,
            "valid": True, "frames": seq,
            "frame_ids": [frame_rows[i]["id"]
                          for i in seq],
            "play_ms": round(sum(
                frame_rows[i]["duration_ms"]
                for i in seq), 3)})
    return rows, bad_ranges, unknown_modes, cover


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


def pincel_compile(title, frames, tags, duration_s,
                   captions=None, playlist=None,
                   max_ticks=100000):
    """Compile declared frames, named tags and a
    playlist of tag plays into an exact per-tick
    frame schedule on the piece timeline, measuring
    tag coverage, overlaps, untagged frames, loop
    totals and caption coverage. Structural
    problems raise."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("pincel title required")
    duration = _num(duration_s, "duration_s")
    tick_cap = _num(max_ticks, "max_ticks")
    if duration <= 0 or tick_cap < 1:
        raise ValueError("duration/max_ticks out of range")
    for name, value in (("frames", frames),
                        ("tags", tags),
                        ("captions", captions),
                        ("playlist", playlist)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > PINCEL_MAX_ITEMS):
            raise ValueError("%s must be a list" % name)
    frame_rows = _frame_rows(frames)
    n_frames = len(frame_rows)
    tag_rows, bad_ranges, unknown_modes, cover = \
        _tag_rows(tags, frame_rows)
    tag_by_name = {}
    for row in tag_rows:
        tag_by_name.setdefault(row["name"], row)
    if playlist is None:
        playlist_in = [{"tag": row["name"], "loops": 1}
                       for row in tag_rows if row["valid"]]
        playlist_declared = False
    else:
        playlist_in = list(playlist)
        playlist_declared = True
    play_rows = []
    unknown_playlist_tags = set()
    total_ticks = 0
    loops_total = 0
    for item in playlist_in:
        if not isinstance(item, dict):
            raise ValueError(
                "playlist entry must be a dict")
        name = str(item.get("tag") or "").strip()
        loops = item.get("loops", item.get("repeat", 1))
        if isinstance(loops, bool) \
                or not isinstance(loops, int) or loops < 1:
            raise ValueError(
                "playlist loops must be an int >= 1")
        tag = tag_by_name.get(name)
        if tag is None or not tag["valid"]:
            unknown_playlist_tags.add(name or "(empty)")
            play_rows.append({
                "tag": name, "loops": loops,
                "known": False, "ticks": 0,
                "duration_ms": 0.0})
            continue
        ticks_here = len(tag["frames"]) * loops
        total_ticks += ticks_here
        loops_total += loops
        play_rows.append({
            "tag": name, "loops": loops, "known": True,
            "ticks": ticks_here,
            "duration_ms": round(
                tag["play_ms"] * loops, 3)})
    over_ticks = total_ticks > tick_cap
    ticks = []
    clock_ms = 0.0
    adjacent_repeats = 0
    prev_frame = None
    if not over_ticks:
        for play in play_rows:
            if not play["known"]:
                continue
            tag = tag_by_name[play["tag"]]
            play["start_s"] = round(clock_ms / 1000.0, 6)
            for loop in range(1, play["loops"] + 1):
                for fi in tag["frames"]:
                    hold = frame_rows[fi]["duration_ms"]
                    if prev_frame == fi:
                        adjacent_repeats += 1
                    prev_frame = fi
                    ticks.append({
                        "tick": len(ticks),
                        "frame_index": fi,
                        "frame": frame_rows[fi]["id"],
                        "tag": play["tag"], "loop": loop,
                        "start_s": round(
                            clock_ms / 1000.0, 6),
                        "end_s": round(
                            (clock_ms + hold) / 1000.0, 6),
                        "duration_ms": hold})
                    clock_ms += hold
            play["end_s"] = round(clock_ms / 1000.0, 6)
    else:
        clock_ms = sum(play["duration_ms"]
                       for play in play_rows)
    schedule_s = clock_ms / 1000.0
    caption_rows, covered, fast_captions = \
        _caption_rows(captions, duration)
    untagged = [frame_rows[i]["id"]
                for i in range(n_frames) if i not in cover]
    overlaps = [{"frame": frame_rows[i]["id"],
                 "tags": sorted(names)}
                for i, names in sorted(cover.items())
                if len(names) > 1]
    played_tags = {p["tag"] for p in play_rows
                   if p["known"]}
    out = {
        "title": title,
        "duration_s": round(duration, 6),
        "max_ticks": int(tick_cap),
        "playlist_declared": playlist_declared,
        "frames": frame_rows, "tags": tag_rows,
        "playlist": play_rows, "ticks": ticks,
        "captions": caption_rows,
        "stats": {
            "frames": n_frames,
            "tags": len(tag_rows),
            "playlist_entries": len(play_rows),
            "ticks": total_ticks,
            "loops_total": loops_total,
            "schedule_s": round(schedule_s, 6),
            "timeline_s": round(schedule_s, 6),
            "timeline_coverage": round(
                schedule_s / duration, 6),
            "timeline_outside":
                schedule_s > duration + 1e-9,
            "modes": sorted({r["mode"]
                             for r in tag_rows}),
            "pingpong_tags": [r["name"] for r in tag_rows
                              if r["mode"] == "pingpong"
                              and r["valid"]],
            "tag_coverage": round(
                len(cover) / n_frames, 6)
            if n_frames else 0.0,
            "untagged_frames": untagged,
            "overlapping_frames": overlaps,
            "overlap_count": len(overlaps),
            "duplicate_frames": _dup_values(frame_rows),
            "duplicate_tags": _dup_values(tag_rows,
                                          "name"),
            "bad_ranges": bad_ranges,
            "unknown_modes": sorted(unknown_modes),
            "unknown_playlist_tags":
                sorted(unknown_playlist_tags),
            "unused_tags": [r["name"] for r in tag_rows
                            if r["valid"]
                            and r["name"] not in played_tags],
            "single_frame_tags": [
                r["name"] for r in tag_rows
                if r["valid"] and r["from"] == r["to"]
                and r["mode"] != "forward"],
            "adjacent_repeats": adjacent_repeats,
            "slow_frames": [r["id"] for r in frame_rows
                            if r["duration_ms"] > 1000],
            "fast_frames": [r["id"] for r in frame_rows
                            if r["duration_ms"] < 20],
            "unlabelled": [r["id"] for r in frame_rows
                           if not r["label"]]
            + [r["name"] for r in tag_rows
               if not r["label"]],
            "over_ticks": over_ticks,
            "caption_coverage": round(
                covered / duration, 6),
            "fast_captions": fast_captions,
            "no_frames": not frame_rows,
            "no_tags": not tag_rows,
            "no_playlist": not play_rows
            or not played_tags}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def pincel_at(title, frames, tags, duration_s, time_s,
              **kwargs):
    """Active tick/frame/tag/loop at one time with
    tick progress; out-of-range refused."""
    req = pincel_compile(title, frames, tags,
                         duration_s, **kwargs)
    t = _num(time_s, "time")
    if t < 0 or t > req["duration_s"]:
        raise ValueError("time %ss outside 0..%ss"
                         % (t, req["duration_s"]))
    active = None
    for tick in req["ticks"]:
        if tick["start_s"] <= t < tick["end_s"] or (
                t == req["duration_s"]
                and tick["end_s"] == t):
            active = tick
    if active is None:
        return {"t": round(t, 6), "tick": None,
                "frame": None, "tag": None,
                "loop": None, "progress": 0.0}
    span = active["end_s"] - active["start_s"]
    return {"t": round(t, 6), "tick": active["tick"],
            "frame": active["frame"],
            "frame_index": active["frame_index"],
            "tag": active["tag"], "loop": active["loop"],
            "progress": round(
                (t - active["start_s"]) / span, 6)
            if span else 0.0}


def pincel_chapters_text(title, frames, tags, duration_s,
                         **kwargs):
    """One chapter line per playlist entry + ticks."""
    req = pincel_compile(title, frames, tags,
                         duration_s, **kwargs)
    rows = []
    for play in req["playlist"]:
        rows.append(
            "play %s loops %d ticks %d %.3f..%.3fs"
            % (play["tag"], play["loops"], play["ticks"],
               play.get("start_s", 0.0),
               play.get("end_s", 0.0)))
    for tick in req["ticks"]:
        rows.append(
            "  tick %d %.3f..%.3fs frame %s tag %s "
            "loop %d" % (tick["tick"], tick["start_s"],
                         tick["end_s"], tick["frame"],
                         tick["tag"], tick["loop"]))
    return "\n".join(rows) + ("\n" if rows else "")


def pincel_manifest_text(title, frames, tags, duration_s,
                         **kwargs):
    """Frame/tag/playlist manifest with schedule."""
    req = pincel_compile(title, frames, tags,
                         duration_s, **kwargs)
    st = req["stats"]
    rows = ["# pincel %s %.3fs %d frames %d tags "
            "%d ticks %d loops schedule %.3fs "
            "tag-cover %.0f%% captions %.0f%% sha %s"
            % (req["title"], req["duration_s"],
               st["frames"], st["tags"], st["ticks"],
               st["loops_total"], st["schedule_s"],
               100 * st["tag_coverage"],
               100 * st["caption_coverage"],
               req["sha256"][:16])]
    for frame in req["frames"]:
        rows.append("frame %s %dms %s"
                    % (frame["id"],
                       frame["duration_ms"],
                       frame["label"]))
    for tag in req["tags"]:
        rows.append(
            "tag %s %r..%r %s play %s %.0fms"
            % (tag["name"], tag["from"], tag["to"],
               tag["mode"],
               ",".join(tag.get("frame_ids") or []),
               tag["play_ms"]))
    for play in req["playlist"]:
        rows.append("play %s loops %d ticks %d"
                    % (play["tag"], play["loops"],
                       play["ticks"]))
    rows.append("untagged %s overlaps %d unused %s"
                % (st["untagged_frames"] or "none",
                   st["overlap_count"],
                   st["unused_tags"] or "none"))
    return "\n".join(rows) + "\n"


def pincel_png_bytes(title, frames, tags, duration_s,
                     **kwargs):
    """Timeline sheet: tick strip coloured by tag."""
    from PIL import Image, ImageDraw
    req = pincel_compile(title, frames, tags,
                         duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "pincel %s: %d frames %d tags %d ticks "
              "%d loops"
              % (req["title"], st["frames"],
                 st["tags"], st["ticks"],
                 st["loops_total"]),
              fill=(240, 240, 245))
    palette = [(176, 48, 64), (242, 194, 48),
               (135, 206, 235), (62, 155, 79),
               (244, 234, 216), (150, 110, 200)]
    tag_colour = {}
    for tag in req["tags"]:
        tag_colour[tag["name"]] = palette[
            len(tag_colour) % len(palette)]
    total = max(req["duration_s"], st["schedule_s"],
                0.001)
    x0, x1 = 30, 1070
    draw.rectangle([x0, 80, x1, 150], fill=(40, 40, 52))
    for tick in req["ticks"]:
        tx0 = x0 + (x1 - x0) * tick["start_s"] / total
        tx1 = x0 + (x1 - x0) * tick["end_s"] / total
        draw.rectangle(
            [tx0, 84, max(tx1 - 2, tx0 + 2), 146],
            fill=tag_colour.get(tick["tag"],
                                (120, 120, 140)))
        if tx1 - tx0 > 26:
            draw.text((tx0 + 4, 108), tick["frame"][:6],
                      fill=(20, 20, 28))
    y = 180
    for tag in req["tags"]:
        draw.rectangle([30, y, 54, y + 18],
                        fill=tag_colour[tag["name"]])
        draw.text((64, y),
                  "tag %s %r..%r %s play %s"
                  % (tag["name"], tag["from"], tag["to"],
                     tag["mode"],
                     ",".join(tag.get("frame_ids")
                              or [])[:48]),
                  fill=(180, 240, 200))
        y += 30
    notes = [
        "schedule %.3fs of %.3fs, tag coverage %.0f%%"
        % (st["schedule_s"], req["duration_s"],
           100 * st["tag_coverage"]),
        "untagged %s overlaps %d adjacent repeats %d"
        % (st["untagged_frames"] or "none",
           st["overlap_count"], st["adjacent_repeats"]),
        "captions %.0f%%" % (100 * st["caption_coverage"]),
        "pincel sha %s" % req["sha256"][:16]]
    y = max(y + 20, 430)
    for note in notes:
        draw.text((30, y), note[:78],
                  fill=(180, 240, 200))
        y += 26
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def pincel_svg_text(title, frames, tags, duration_s,
                    **kwargs):
    """The tick schedule as SVG blocks per tick."""
    req = pincel_compile(title, frames, tags,
                         duration_s, **kwargs)
    st = req["stats"]
    palette = ["#b03040", "#f2c230", "#87ceeb",
               "#3e9b4f", "#f4ead8", "#966ec8"]
    tag_colour = {}
    for tag in req["tags"]:
        tag_colour[tag["name"]] = palette[
            len(tag_colour) % len(palette)]
    total = max(req["duration_s"], st["schedule_s"],
                0.001)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="1100" height="220">',
             '<rect width="1100" height="220" '
             'fill="#181820"/>']
    for tick in req["ticks"]:
        tx = 10 + 1080 * tick["start_s"] / total
        tw = max(1080 * (tick["end_s"]
                         - tick["start_s"]) / total - 2, 2)
        parts.append(
            '<rect id="tick-%d" x="%.1f" y="40" '
            'width="%.1f" height="70" fill="%s"/>'
            % (tick["tick"], tx, tw,
               tag_colour.get(tick["tag"], "#78788c")))
        parts.append(
            '<text x="%.1f" y="82" fill="#14141c" '
            'font-size="12">%s</text>'
            % (tx + 4, tick["frame"]))
    parts.append(
        '<text x="10" y="150" fill="#b4f0c8" '
        'font-size="13">pincel %s: %d frames, %d tags, '
        '%d ticks, %d loops, schedule %.3fs</text>'
        % (req["title"], st["frames"], st["tags"],
           st["ticks"], st["loops_total"],
           st["schedule_s"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"captions": d.get("captions"),
            "playlist": d.get("playlist"),
            "max_ticks": d.get("max_ticks", 100000)}


def _raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("pincel-board-undeclared", "error",
            "board name not declared", "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("pincel-licence", "error",
            "licence %r is not contract-only "
            "(amigo-labs/pincel MIT/Apache-2.0 per "
            "site listing only, unverified; host "
            "outside, no code copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = pincel_compile(
            d.get("title"), d.get("frames"),
            d.get("tags"), d.get("duration_s"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("pincel-invalid-input", "error", str(exc),
            "declare frames/tags the compiler can hold",
            "framed")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"frames": st["frames"],
                 "tags": st["tags"],
                 "ticks": st["ticks"],
                 "loops_total": st["loops_total"],
                 "schedule_s": st["schedule_s"],
                 "sha256": proof["sha256"]}
        if st["no_frames"]:
            add("pincel-no-frames", "error",
                "no frames declared",
                "declare the frame strip", "framed")
        if st["no_tags"]:
            add("pincel-no-tags", "error",
                "no tags declared",
                "declare named frame ranges", "tagged")
        if st["duplicate_frames"] or st["duplicate_tags"]:
            add("pincel-duplicate-id", "error",
                "duplicate id(s) frames %s tags %s"
                % (st["duplicate_frames"],
                   st["duplicate_tags"]),
                "one id per frame and tag", "framed")
        if st["bad_ranges"]:
            add("pincel-bad-range", "error",
                "tag range(s) outside frames: %s"
                % (st["bad_ranges"],),
                "keep tag ranges inside the strip",
                "tagged")
        if st["unknown_modes"]:
            add("pincel-unknown-mode", "error",
                "playback mode(s) %s not "
                "forward/reverse/pingpong"
                % (st["unknown_modes"],),
                "use a declared playback mode", "tagged")
        if st["unknown_playlist_tags"]:
            add("pincel-unknown-tag", "error",
                "playlist tag(s) %s not declared"
                % (st["unknown_playlist_tags"],),
                "play only declared tags", "played")
        if st["no_playlist"]:
            add("pincel-no-playlist", "error",
                "playlist plays no declared tag",
                "declare a playlist of tag plays",
                "played")
        if st["over_ticks"]:
            add("pincel-tick-budget", "error",
                "%d ticks over the %d tick budget"
                % (st["ticks"], proof["max_ticks"]),
                "cut loops or raise the tick budget",
                "played")
        if st["timeline_outside"]:
            add("pincel-timeline-outside", "error",
                "schedule tiles %.3fs past the %.3fs "
                "piece" % (st["schedule_s"],
                           proof["duration_s"]),
                "keep the schedule inside the duration",
                "timed")
        if st["caption_coverage"] < 0.5:
            add("pincel-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"]),
                "caption at least half the timeline",
                "captioned")
        if st["unlabelled"]:
            add("pincel-unlabelled", "warning",
                "unlabelled frame/tag id(s) %s"
                % (st["unlabelled"],),
                "label every frame and tag", "framed")
        if st["untagged_frames"]:
            add("pincel-untagged-frames", "warning",
                "frame(s) in no tag: %s"
                % (st["untagged_frames"],),
                "tag every frame or drop it", "tagged")
        if st["overlapping_frames"]:
            add("pincel-overlapping-tags", "warning",
                "%d frame(s) shared by tags: %s"
                % (st["overlap_count"],
                   st["overlapping_frames"][:4]),
                "check shared frames are intended",
                "tagged")
        if st["unused_tags"]:
            add("pincel-unused-tag", "warning",
                "tag(s) never played: %s"
                % (st["unused_tags"],),
                "play or drop dead tags", "played")
        if st["single_frame_tags"]:
            add("pincel-single-frame-tag", "warning",
                "reverse/pingpong tag(s) on one "
                "frame: %s" % (st["single_frame_tags"],),
                "widen the tag or use forward", "tagged")
        if st["adjacent_repeats"]:
            add("pincel-adjacent-repeat", "warning",
                "%d tick(s) repeat the previous frame; "
                "motion will hitch"
                % st["adjacent_repeats"],
                "check loop boundaries", "played")
        if st["slow_frames"]:
            add("pincel-slow-frame", "warning",
                "frame(s) held over 1s: %s"
                % (st["slow_frames"],),
                "split long holds", "framed")
        if st["fast_frames"]:
            add("pincel-fast-frame", "warning",
                "frame(s) under 20ms: %s"
                % (st["fast_frames"],),
                "holds under one display frame vanish",
                "framed")
        if st["loops_total"] > 20:
            add("pincel-many-loops", "warning",
                "%d total loops; check the piece does "
                "not feel stuck" % st["loops_total"],
                "vary the playlist", "played")
        if st["ticks"] and not st["timeline_outside"] \
                and st["timeline_coverage"] < 0.99:
            add("pincel-timeline-gap", "warning",
                "schedule tiles only %.0f%% of the piece"
                % (100 * st["timeline_coverage"]),
                "tile the whole duration", "timed")
        if st["fast_captions"]:
            add("pincel-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "captioned")
        if complete:
            if rendered != proof:
                add("pincel-rendered-mismatch", "error",
                    "rendered pincel compile differs "
                    "from pincel_compile output",
                    "ship pincel_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in PINCEL_STATUSES:
        add("pincel-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("pincel-output-failed", "error",
            "pincel marked failed",
            "recompile the schedule; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'pincel', raw, accepted, errors_first=True)


def _evaluate(d):
    return _gate_evaluate(_raw_findings,
                          _apply_accepted, d)


def _normalise(d):
    return _gate_normalise(
        d, 'pincel',
        ('board', 'licence', 'title', 'frames',
         'tags', 'duration_s'),
        _compile_kwargs)


def pincel_plan(d):
    """Plan the pincel gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "frames", "tags", "duration_s", "captions",
    "playlist", "max_ticks",
    "rendered": <pincel_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("pincel", _normalise,
                      _evaluate, d)


def pincel_check(plan):
    """Validate a :func:`pincel_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("pincel", "a",
                       _evaluate,
                       pincel_coverage, plan)


def pincel_report(plan):
    """Gate result + per-code counts for one schedule."""
    return _gate_report(pincel_check, pincel_text,
                        plan)


def pincel_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("pincel", pincel_check, plan)


def pincel_coverage():
    """The seven pincel guarantees, all enforced,
    plus honest pipeline coverage: this module
    compiles the declared frames/tags/playlist
    itself (tag ranges, forward/reverse/ping-pong
    expansion, loop accounting, exact tick
    schedule, caption coverage); the animation
    host (amigo-labs/pincel MIT/Apache-2.0 per
    site listing only, unverified, contract only),
    drawing tools, onion skin, exporters and host
    file write stay outside."""
    return _gate_coverage(
        PINCEL_GUARANTEES, [
            ("declared", "covered",
             "board, contract-only licence"),
            ("framed", "covered",
             "frame ids, hold durations"),
            ("tagged", "covered",
             "ranges, modes, coverage, overlaps"),
            ("played", "covered",
             "playlist loops, tick expansion"),
            ("timed", "covered",
             "schedule tiling, tick times"),
            ("captioned", "covered",
             "coverage, reading speed"),
            ("rendered", "covered",
             "sheet, SVG, chapters, manifest")])


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title,
    frames, tags, duration_s} فيُجمَّع البناء هنا
    (mode: "measure")؛ بلا مخرج تُحكم الحزمة
    كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "pincel needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("frames") is None \
                or bundle.get("tags") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "pincel needs rendered, or title+"
                "frames+tags+duration_s")
        bundle["rendered"] = pincel_compile(
            bundle["title"], bundle["frames"],
            bundle["tags"], bundle["duration_s"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = pincel_report(pincel_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة عقد الوسوم والبينغ-بونغ: إطارات "
        "معلنة بمدد إمساك ووسوم مسماة بنطاقات "
        "وتشغيل أمامي/عكسي/بينغ-بونغ لا يكرر "
        "الطرفين وقائمة تشغيل بلفات تُوسَّع إلى "
        "جدول نبضات دقيق على خط زمني واحد، "
        "وتغطية الوسوم والتداخلات وغير الموسوم "
        "ومجاميع اللفات تُقاس، والنطاق السيئ "
        "والمجهول وخارج الخط يحظرون، وتغطية "
        "التعليقات تُقاس، وورقة PNG وشريط SVG "
        "وفصول وبيان قبل الشحن (pincel tag "
        "pingpong playlist loops tick schedule "
        "forward reverse frame)",
        "board{name}, licence, title, frames, "
        "tags, duration_s, captions?, playlist?, "
        "max_ticks?, "
        "rendered? | title+frames+tags+duration_s, "
        "accepted?"),
}
