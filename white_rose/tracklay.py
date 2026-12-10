"""بوابة تخطيط المسارات المتعددة (film.tracklay).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``tracklay`` في القلم الحي: خط زمني متعدد
المسارات (فيديو/تكبير/قناع/تعليق توضيحي/تراكب/
تعليق/صوت/مفاتيح) كل مسار فيه ممر وكل مقطع
مستطيل بكسل بدقة الإطار، وتداخلات المسار الواحد
والفجوات وتغطية الاتحاد للفيديو والتعليقات
وتجاوزات المصدر (دخول/خروج ضد مدة المصدر
المعلنة) وذروة الصوت المجموعة خطيًا وقصّها
وسرعة قراءة التعليقات تُقاس، وورقة PNG وخط
SVG زمني وقائمة EDL وبيان تخطيط تُجمَّع حتميًا
وتُهشَّم.
فكرة مضيف NativeScreen مدروسة منها (عقد فقط كما
دوّنها القلم؛ المضيف نفسه غير مضمّن، ولا أي
تسجيل أو رندر MP4) — عقد فقط، لا مضيف ولا كود
منسوخ.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل):
``film.openscreen`` تحرير مشروع بمقاطع مقصوصة
ومناطق تكبير في خط مخرجات واحد، و``film.recordly``
إطار مشروع بمشاهد وكاميرا ويب PiP تتنقل بين
المشاهد، و``film.demoreel`` مقاطع مسجّلة بعلامات
وتنبيهات وتكبير مفتاحي، و``montage`` تجميع مونتاج
حتمي بساعة خط زمني دقيقة، و``shot_board`` بطاقات
لقطات بمرحلة وحالة واعتماديات، و``transitions``
انتقالات صورة فقط لا تحذف ولا تعيد توقيت المونتاج؛
لا شيء قبلها خطّط خطًا زمنيًا حقيقيًا متعدد
المسارات بممرات ومستطيلات مقاطع وتداخلات وفجوات
وتغطية اتحاد وتجاوز مصدر وذروة صوت مجموعة مقيسة
لكل مسار ومقطع.

- :func:`tracklay_compile` تخطيط الخط الزمني وقياسه.
- :func:`tracklay_at` المقاطع النشطة عند زمن.
- :func:`tracklay_png_bytes` ورقة اتصال PNG.
- :func:`tracklay_svg_text` خط زمني SVG.
- :func:`tracklay_edl_text` قائمة مقاطع EDL.
- :func:`tracklay_manifest_text` بيان التخطيط.
- البوابة ``tracklay_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, tracks, fps, px_per_s, lane_height,
  rendered, status, accepted} بست ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف NativeScreen وأي تسجيل أو رندر
MP4 يبقون خارجًا؛ البوابة تخطّط المسارات المعلنة
هنا محليًا وتحكم عليها.
"""

import hashlib
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import gate_check as _gate_check
from .gate_report import gate_report as _gate_report
from .gate_report import gate_text as _gate_text

CAPABILITY = "film.tracklay"

TRACKLAY_GUARANTEES = (
    ("declared", "board declared; licence MIT "
     "(NativeScreen host stays outside, "
     "no code copied)"),
    ("laid-out", "every track gets a lane and every "
     "clip a frame-accurate rect; overlaps inside "
     "one track and duplicate clip ids named"),
    ("covered", "per-track union coverage, gaps and "
     "video/caption coverage measured; empty, "
     "muted and hidden tracks named"),
    ("sourced", "clip source in/out checked against "
     "the declared source duration; overruns named"),
    ("mixed", "audio gain summed in linear terms "
     "over every active segment; peak and clipping "
     "measured, caption reading speed checked"),
    ("rendered", "contact sheet, SVG timeline, EDL "
     "and layout manifest compiled deterministically "
     "and hashed; tampered blocks"),
)
TRACKLAY_STATUSES = ("completed", "failed")
TRACKLAY_MAX_TRACKS = 32
TRACKLAY_MAX_CLIPS = 512
TRACKLAY_KINDS = ("video", "zoom", "mask",
                  "annotation", "overlay", "caption",
                  "audio", "keys")
TRACKLAY_Z = {"video": 0, "zoom": 1, "mask": 2,
              "annotation": 3, "overlay": 4,
              "caption": 5, "audio": -1, "keys": 6}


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


def tracklay_compile(title, tracks, fps=30,
                     px_per_s=60.0, lane_height=44.0):
    """Compile a multi-track timeline layout.

    ``tracks`` is [{id, kind video|zoom|mask|
    annotation|overlay|caption|audio|keys, muted,
    hidden, clips:[{id, start_s, duration_s, label,
    caption, gain_db, source_in_s,
    source_duration_s}]}]. Each track gets a lane,
    each clip a pixel rect at ``px_per_s``;
    same-track overlaps, gaps, union coverage,
    source overruns, summed audio peak and caption
    speed are measured. Structural problems raise
    ValueError."""
    title = str(title or "").strip()
    if not title:
        raise ValueError("tracklay title required")
    fps = _num(fps, "fps")
    px_per_s = _num(px_per_s, "px_per_s")
    lane_height = _num(lane_height, "lane_height")
    if min(fps, px_per_s, lane_height) <= 0:
        raise ValueError("fps/px_per_s/lane_height invalid")
    if not isinstance(tracks, (list, tuple)) or not (
            1 <= len(tracks) <= TRACKLAY_MAX_TRACKS):
        raise ValueError(
            "tracks 1..%d" % TRACKLAY_MAX_TRACKS)
    lanes = []
    every_clip = []
    seen_ids = {}
    duplicates = []
    for tpos, raw_track in enumerate(tracks):
        if not isinstance(raw_track, dict):
            raise ValueError("track %d must be a dict" % tpos)
        kind = str(raw_track.get("kind") or "video") \
            .strip().lower()
        if kind not in TRACKLAY_KINDS:
            raise ValueError(
                "track %d kind %r unknown" % (tpos, kind))
        track_id = str(raw_track.get("id")
                       or "track-%d" % (tpos + 1)).strip()
        raw_clips = raw_track.get("clips") or []
        if not isinstance(raw_clips, (list, tuple)):
            raise ValueError(
                "track %s clips must be a list" % track_id)
        clips = []
        for cpos, raw in enumerate(raw_clips):
            if not isinstance(raw, dict):
                raise ValueError(
                    "clip %d on %s must be a dict"
                    % (cpos, track_id))
            start = _num(
                raw.get("start_s", raw.get("start")),
                "start_s")
            dur = _num(
                raw.get("duration_s", raw.get("duration")),
                "duration_s")
            if start < 0 or dur <= 0:
                raise ValueError(
                    "clip %d on %s start/duration invalid"
                    % (cpos, track_id))
            clip_id = str(raw.get("id") or "%s-%d"
                          % (track_id, cpos + 1)).strip()
            if clip_id in seen_ids:
                duplicates.append(clip_id)
            seen_ids[clip_id] = track_id
            source_in = _num(raw.get("source_in_s", 0.0),
                             "source_in_s")
            source_dur = raw.get("source_duration_s")
            if source_dur is not None:
                source_dur = _num(
                    source_dur, "source_duration_s")
            gain_db = _num(raw.get("gain_db", 0.0),
                           "gain_db")
            clip = {
                "id": clip_id, "track": track_id,
                "kind": kind,
                "start_s": round(start, 6),
                "end_s": round(start + dur, 6),
                "duration_s": round(dur, 6),
                "start_frame": int(round(start * fps)),
                "end_frame": int(round((start + dur) * fps)),
                "label": str(raw.get("label") or "").strip(),
                "caption": str(raw.get("caption")
                               or "").strip(),
                "gain_db": round(gain_db, 6),
                "gain_linear": round(
                    10.0 ** (gain_db / 20.0), 6),
                "source_in_s": round(source_in, 6),
                "source_out_s": round(source_in + dur, 6),
                "source_duration_s": (
                    round(source_dur, 6)
                    if source_dur is not None else None),
                "source_overrun": bool(
                    source_dur is not None
                    and source_in + dur > source_dur + 1e-9),
                "rect": {
                    "x": round(start * px_per_s, 3),
                    "y": round(tpos * lane_height, 3),
                    "w": round(dur * px_per_s, 3),
                    "h": round(lane_height, 3)}}
            clips.append(clip)
            every_clip.append(clip)
        if len(every_clip) > TRACKLAY_MAX_CLIPS:
            raise ValueError(
                "clips over %d" % TRACKLAY_MAX_CLIPS)
        clips.sort(key=lambda c: (c["start_s"], c["id"]))
        lanes.append({
            "id": track_id, "kind": kind,
            "index": tpos, "z": TRACKLAY_Z[kind],
            "muted": bool(raw_track.get("muted")),
            "hidden": bool(raw_track.get("hidden")),
            "lane_y": round(tpos * lane_height, 3),
            "lane_height": round(lane_height, 3),
            "clips": clips})
    total = max((c["end_s"] for c in every_clip),
                default=0.0)
    if total <= 0:
        raise ValueError("timeline has no clips")
    overlaps = []
    gaps = []
    for track in lanes:
        clips = track["clips"]
        cursor = 0.0
        union = 0.0
        for pos, clip in enumerate(clips):
            if pos and clip["start_s"] < clips[pos - 1][
                    "end_s"] - 1e-9:
                overlaps.append({
                    "track": track["id"],
                    "a": clips[pos - 1]["id"],
                    "b": clip["id"],
                    "overlap_s": round(
                        clips[pos - 1]["end_s"]
                        - clip["start_s"], 6)})
            if clip["start_s"] > cursor + 1e-9:
                gaps.append({
                    "track": track["id"],
                    "kind": track["kind"],
                    "start_s": round(cursor, 6),
                    "end_s": clip["start_s"],
                    "gap_s": round(
                        clip["start_s"] - cursor, 6)})
            if clip["end_s"] > cursor:
                union += clip["end_s"] - max(
                    cursor, clip["start_s"])
                cursor = clip["end_s"]
        if clips and cursor < total - 1e-9:
            gaps.append({
                "track": track["id"], "kind": track["kind"],
                "start_s": round(cursor, 6),
                "end_s": round(total, 6),
                "gap_s": round(total - cursor, 6)})
        track["coverage_s"] = round(union, 6)
        track["coverage"] = round(union / total, 6)
        track["clip_count"] = len(clips)

    def union_coverage(kinds, need_caption=False):
        spans = sorted(
            (c["start_s"], c["end_s"]) for c in every_clip
            if c["kind"] in kinds
            and (c["caption"] or not need_caption))
        cursor = 0.0
        union = 0.0
        for start, end in spans:
            if end > cursor:
                union += end - max(cursor, start)
                cursor = end
        return union / total if total else 0.0

    audio_clips = [c for c in every_clip
                   if c["kind"] == "audio"
                   and not next(
                       t for t in lanes
                       if t["id"] == c["track"])["muted"]]
    bounds = sorted({0.0, total} | {
        b for c in audio_clips
        for b in (c["start_s"], c["end_s"])})
    peak = 0.0
    peak_at = 0.0
    for start, end in zip(bounds, bounds[1:]):
        if end <= start:
            continue
        mid = (start + end) / 2.0
        level = sum(c["gain_linear"] for c in audio_clips
                    if c["start_s"] <= mid < c["end_s"])
        if level > peak:
            peak = level
            peak_at = start
    fast_captions = [
        c["id"] for c in every_clip
        if c["kind"] == "caption" and c["caption"]
        and len(c["caption"].split()) / c["duration_s"]
        > 4.0]
    snap_points = sorted({round(b, 6) for c in every_clip
                          for b in (c["start_s"],
                                    c["end_s"])})
    out = {
        "title": title, "fps": fps,
        "px_per_s": px_per_s,
        "lane_height": lane_height,
        "duration_s": round(total, 6),
        "frames": int(round(total * fps)),
        "width_px": round(total * px_per_s, 3),
        "height_px": round(len(lanes) * lane_height, 3),
        "tracks": lanes,
        "overlaps": overlaps, "gaps": gaps,
        "snap_points_s": snap_points,
        "stats": {
            "tracks": len(lanes),
            "clips": len(every_clip),
            "duration_s": round(total, 6),
            "frames": int(round(total * fps)),
            "kinds": sorted({t["kind"] for t in lanes}),
            "video_tracks": sum(
                1 for t in lanes if t["kind"] == "video"),
            "audio_tracks": sum(
                1 for t in lanes if t["kind"] == "audio"),
            "caption_tracks": sum(
                1 for t in lanes if t["kind"] == "caption"),
            "overlaps": overlaps,
            "overlap_total_s": round(sum(
                o["overlap_s"] for o in overlaps), 6),
            "gaps": len(gaps),
            "video_gaps": [g for g in gaps
                           if g["kind"] == "video"
                           and g["start_s"] > 0
                           and g["end_s"] < total],
            "video_coverage": round(
                union_coverage(("video",)), 6),
            "caption_coverage": round(
                union_coverage(("caption",), True), 6),
            "audio_peak_linear": round(peak, 6),
            "audio_peak_at_s": round(peak_at, 6),
            "audio_clipping": bool(peak > 1.0),
            "source_overruns": [
                c["id"] for c in every_clip
                if c["source_overrun"]],
            "duplicate_ids": sorted(set(duplicates)),
            "unlabelled_clips": [
                c["id"] for c in every_clip
                if not c["label"]],
            "empty_tracks": [
                t["id"] for t in lanes if not t["clips"]],
            "muted_tracks": [
                t["id"] for t in lanes
                if t["muted"] and t["clips"]],
            "hidden_tracks": [
                t["id"] for t in lanes
                if t["hidden"] and t["clips"]],
            "fast_captions": fast_captions,
            "snap_points": len(snap_points),
            "no_video": not any(
                t["kind"] == "video" for t in lanes),
            "no_audio": not any(
                t["kind"] == "audio" for t in lanes)}}
    out["sha256"] = hashlib.sha256(json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def tracklay_at(title, tracks, time_s, fps=30,
                px_per_s=60.0, lane_height=44.0):
    """Active clips at ``time_s``: per-track clip,
    topmost visual clip by z, caption text and
    summed audio gain. Out-of-range raises."""
    req = tracklay_compile(title, tracks, fps,
                           px_per_s, lane_height)
    t = _num(time_s, "time")
    total = req["duration_s"]
    if t < 0 or t >= total:
        raise ValueError(
            "time %ss outside timeline 0..%ss"
            % (t, total))
    active = {}
    visual = []
    caption = ""
    gain = 0.0
    for track in req["tracks"]:
        hit = next((c for c in track["clips"]
                    if c["start_s"] <= t < c["end_s"]),
                   None)
        active[track["id"]] = hit["id"] if hit else None
        if hit and not track["hidden"] \
                and track["kind"] not in ("audio",):
            visual.append((track["z"], track["index"],
                           hit))
        if hit and track["kind"] == "caption":
            caption = hit["caption"]
        if hit and track["kind"] == "audio" \
                and not track["muted"]:
            gain += hit["gain_linear"]
    top = max(visual)[2] if visual else None
    return {"time_s": round(t, 6),
            "frame": int(round(t * fps)),
            "active": active,
            "top_visual": top["id"] if top else None,
            "top_kind": top["kind"] if top else None,
            "caption": caption,
            "audio_gain_linear": round(gain, 6)}


def tracklay_edl_text(title, tracks, fps=30,
                      px_per_s=60.0, lane_height=44.0):
    """EDL-style clip list, one line per clip."""
    req = tracklay_compile(title, tracks, fps,
                           px_per_s, lane_height)
    lines = ["TITLE: %s" % req["title"],
             "FCM: NON-DROP FRAME"]
    number = 0
    for track in req["tracks"]:
        for clip in track["clips"]:
            number += 1
            lines.append(
                "%03d  %-12s %-8s %8.3f %8.3f "
                "src %.3f..%.3f %s"
                % (number, clip["id"], track["kind"],
                   clip["start_s"], clip["end_s"],
                   clip["source_in_s"],
                   clip["source_out_s"], clip["label"]))
    return "\n".join(lines) + "\n"


def tracklay_manifest_text(title, tracks, fps=30,
                           px_per_s=60.0,
                           lane_height=44.0):
    """Layout manifest: lanes, clips, overlaps,
    gaps, coverage and audio peak."""
    req = tracklay_compile(title, tracks, fps,
                           px_per_s, lane_height)
    st = req["stats"]
    lines = ["# tracklay %s %.3fs %d frames %d tracks "
             "%d clips video %.0f%% captions %.0f%% "
             "audio peak %.3f sha %s"
             % (req["title"], st["duration_s"],
                st["frames"], st["tracks"], st["clips"],
                100 * st["video_coverage"],
                100 * st["caption_coverage"],
                st["audio_peak_linear"],
                req["sha256"][:16])]
    for track in req["tracks"]:
        lines.append(
            "track %s %s lane y=%.0f coverage %.0f%% "
            "clips %d%s%s"
            % (track["id"], track["kind"],
               track["lane_y"],
               100 * track["coverage"],
               track["clip_count"],
               " muted" if track["muted"] else "",
               " hidden" if track["hidden"] else ""))
        for clip in track["clips"]:
            lines.append(
                "clip %s %.3f..%.3f rect %.0f,%.0f "
                "%.0fx%.0f %s"
                % (clip["id"], clip["start_s"],
                   clip["end_s"], clip["rect"]["x"],
                   clip["rect"]["y"], clip["rect"]["w"],
                   clip["rect"]["h"], clip["label"]))
    for overlap in req["overlaps"]:
        lines.append(
            "overlap %s %s/%s %.3fs"
            % (overlap["track"], overlap["a"],
               overlap["b"], overlap["overlap_s"]))
    for gap in req["gaps"]:
        lines.append(
            "gap %s %.3f..%.3f (%.3fs)"
            % (gap["track"], gap["start_s"],
               gap["end_s"], gap["gap_s"]))
    return "\n".join(lines) + "\n"


def tracklay_png_bytes(title, tracks, fps=30,
                       px_per_s=60.0, lane_height=44.0):
    """Contact sheet: one lane per track, clip bars."""
    from PIL import Image, ImageDraw
    req = tracklay_compile(title, tracks, fps,
                           px_per_s, lane_height)
    st = req["stats"]
    colours = {"video": (95, 143, 209),
               "zoom": (168, 110, 220),
               "mask": (232, 95, 95),
               "annotation": (232, 179, 75),
               "overlay": (95, 209, 201),
               "caption": (240, 240, 245),
               "audio": (120, 210, 130),
               "keys": (240, 160, 200)}
    img = Image.new("RGB", (1100, 640), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20), "tracklay %s: %.1fs %d tracks "
              "%d clips video %.0f%% captions %.0f%%"
              % (req["title"], st["duration_s"],
                 st["tracks"], st["clips"],
                 100 * st["video_coverage"],
                 100 * st["caption_coverage"]),
              fill=(240, 240, 245))
    total = max(st["duration_s"], 1e-9)
    lane_h = min(64.0, 440.0 / max(st["tracks"], 1))
    for track in req["tracks"]:
        y = 70 + track["index"] * lane_h
        draw.rectangle([150, y, 1070, y + lane_h - 8],
                       fill=(38, 44, 66),
                       outline=(90, 100, 130))
        draw.text((30, y + 8), "%s %s" % (
            track["id"], track["kind"]),
            fill=(180, 180, 195))
        for clip in track["clips"]:
            x0 = 150 + clip["start_s"] / total * 920
            x1 = 150 + clip["end_s"] / total * 920
            draw.rectangle(
                [x0, y + 4, max(x1, x0 + 3), y + lane_h - 12],
                fill=colours[track["kind"]])
            if x1 - x0 > 60:
                draw.text((x0 + 6, y + 10),
                          clip["label"] or clip["id"],
                          fill=(20, 20, 28))
    lines = [
        "overlaps %d (%.2fs) gaps %d snap points %d"
        % (len(st["overlaps"]), st["overlap_total_s"],
           st["gaps"], st["snap_points"]),
        "audio peak %.3f at %.1fs clipping %s"
        % (st["audio_peak_linear"],
           st["audio_peak_at_s"], st["audio_clipping"]),
        "source overruns %s duplicates %s"
        % (st["source_overruns"] or "none",
           st["duplicate_ids"] or "none"),
        "tracklay sha %s" % req["sha256"][:16]]
    y = 540
    for line in lines:
        draw.text((30, y), line, fill=(180, 240, 200))
        y += 24
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def tracklay_svg_text(title, tracks, fps=30,
                      px_per_s=60.0, lane_height=44.0):
    """Multi-track timeline as SVG."""
    req = tracklay_compile(title, tracks, fps,
                           px_per_s, lane_height)
    st = req["stats"]
    colours = {"video": "#5f8fd1", "zoom": "#a86edc",
               "mask": "#e85f5f",
               "annotation": "#e8b34b",
               "overlay": "#5fd1c9",
               "caption": "#f0f0f5",
               "audio": "#78d282", "keys": "#f0a0c8"}
    total = max(st["duration_s"], 1e-9)
    lane_h = 44.0
    height = int(90 + st["tracks"] * lane_h)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" '
             'width="960" height="%d">' % height,
             '<rect width="100%%" height="100%%" '
             'fill="#181820"/>']
    for track in req["tracks"]:
        y = 40 + track["index"] * lane_h
        parts.append(
            '<text x="10" y="%.1f" fill="#b4b4c3" '
            'font-size="12">%s %s</text>'
            % (y + 20, track["id"], track["kind"]))
        parts.append(
            '<rect x="140" y="%.1f" width="800" '
            'height="34" fill="#262c42"/>' % y)
        for clip in track["clips"]:
            x = 140 + clip["start_s"] / total * 800
            w = clip["duration_s"] / total * 800
            parts.append(
                '<rect x="%.1f" y="%.1f" width="%.1f" '
                'height="26" fill="%s"/>'
                % (x, y + 4, max(w, 2.0),
                   colours[track["kind"]]))
            if w > 60:
                parts.append(
                    '<text x="%.1f" y="%.1f" '
                    'fill="#14141c" font-size="11">%s'
                    '</text>'
                    % (x + 5, y + 21,
                       clip["label"] or clip["id"]))
    parts.append(
        '<text x="10" y="%d" fill="#b4b4c3" '
        'font-size="13">tracklay %s: %.1fs, %d '
        'tracks, %d clips, video %.0f%%, captions '
        '%.0f%%, audio peak %.3f</text>'
        % (height - 12, req["title"], st["duration_s"],
           st["tracks"], st["clips"],
           100 * st["video_coverage"],
           100 * st["caption_coverage"],
           st["audio_peak_linear"]))
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _compile_kwargs(d):
    return {"fps": d.get("fps", 30),
            "px_per_s": d.get("px_per_s", 60.0),
            "lane_height": d.get("lane_height", 44.0)}


def _raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code,
                         "severity": severity,
                         "message": message,
                         "hint": hint,
                         "guarantee": guarantee})

    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("tracklay-board-undeclared", "error",
            "board name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "mit":
        add("tracklay-licence", "error",
            "licence %r is not MIT" % (d.get("licence"),),
            "declare MIT; the NativeScreen host stays "
            "outside, no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = tracklay_compile(
            d.get("title"), d.get("tracks"),
            **_compile_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("tracklay-invalid-input", "error", str(exc),
            "declare tracks the layout can hold",
            "laid-out")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"tracks": st["tracks"],
                 "clips": st["clips"],
                 "duration_s": st["duration_s"],
                 "frames": st["frames"],
                 "sha256": proof["sha256"]}
        checks = [
            (st["overlaps"],
             "tracklay-overlap", "error",
             "same-track overlap(s): %s"
             % (st["overlaps"],),
             "move clips apart or split the track",
             "laid-out"),
            (st["duplicate_ids"],
             "tracklay-duplicate-id", "error",
             "duplicate clip id(s): %s"
             % (st["duplicate_ids"],),
             "give every clip a unique id", "laid-out"),
            (st["source_overruns"],
             "tracklay-source-overrun", "error",
             "clip(s) past source end: %s"
             % (st["source_overruns"],),
             "trim to the source duration", "sourced"),
            (st["no_video"],
             "tracklay-no-video", "error",
             "no video track",
             "declare a video track", "covered"),
            (st["caption_coverage"] < 0.5,
             "tracklay-caption-coverage", "error",
             "captions cover only %.0f%%"
             % (100 * st["caption_coverage"]),
             "caption at least half the timeline",
             "covered"),
            (st["audio_clipping"],
             "tracklay-audio-clipping", "error",
             "audio peak %.3f over 1.0 at %.1fs"
             % (st["audio_peak_linear"],
                st["audio_peak_at_s"]),
             "lower gains; summed audio clips", "mixed"),
            (st["unlabelled_clips"],
             "tracklay-unlabelled-clip", "warning",
             "clip(s) with no label: %s"
             % (st["unlabelled_clips"],),
             "label clips for the EDL", "laid-out"),
            (st["empty_tracks"],
             "tracklay-empty-track", "warning",
             "empty track(s): %s"
             % (st["empty_tracks"],),
             "fill or drop empty tracks", "covered"),
            (st["muted_tracks"],
             "tracklay-muted-track", "warning",
             "muted track(s) with clips: %s"
             % (st["muted_tracks"],),
             "unmute or accept silence", "mixed"),
            (st["hidden_tracks"],
             "tracklay-hidden-track", "warning",
             "hidden track(s) with clips: %s"
             % (st["hidden_tracks"],),
             "show or accept invisible clips",
             "covered"),
            (st["video_gaps"],
             "tracklay-video-gap", "warning",
             "gap(s) inside the video track: %s"
             % (st["video_gaps"],),
             "close video gaps or accept black",
             "covered"),
            (st["fast_captions"],
             "tracklay-fast-caption", "warning",
             "caption(s) over 4 words/s: %s"
             % (st["fast_captions"],),
             "slow captions to reading speed",
             "mixed"),
            (st["no_audio"],
             "tracklay-no-audio", "warning",
             "no audio track",
             "declare audio or accept silence",
             "mixed"),
        ]
        for hit, code, severity, message, hint, guar \
                in checks:
            if hit:
                add(code, severity, message, hint, guar)
        if complete:
            if rendered != proof:
                add("tracklay-rendered-mismatch", "error",
                    "rendered layout differs from "
                    "tracklay_compile output",
                    "ship tracklay_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in TRACKLAY_STATUSES:
        add("tracklay-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("tracklay-output-failed", "error",
            "tracklay marked failed",
            "recompile the layout; do not ship",
            "declared")
    return findings, complete, verified, facts


def _apply_accepted(raw, accepted):
    final = []
    known = {f["code"] for f in raw}
    accepted_codes = set()
    for entry in accepted or []:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason")
                           or "").strip():
            final.append({
                "code": "tracklay-accept-no-reason",
                "severity": "error",
                "message": "accepted finding without a "
                           "reason",
                "hint": "give a reason for every waiver",
                "guarantee": "accepted"})
            continue
        code = entry.get("code")
        if code not in known:
            final.append({
                "code": "tracklay-accept-unknown-code",
                "severity": "error",
                "message": "accepted unknown code %r"
                           % (code,),
                "hint": "waive only findings that exist",
                "guarantee": "accepted"})
            continue
        accepted_codes.add(code)
    waived = sorted(accepted_codes)
    final.extend(f for f in raw
                 if f["code"] not in accepted_codes)
    return final, waived


def _evaluate(d):
    raw, complete, verified, facts = _raw_findings(d)
    accepted = d.get("accepted")
    accepted = accepted if isinstance(accepted, list) \
        else []
    final, waived = _apply_accepted(raw, accepted)
    return final, waived, complete, verified, facts


def _normalise(d):
    if not isinstance(d, dict):
        raise ValueError("tracklay bundle must be a dict")
    out = {"board": d.get("board"),
           "licence": d.get("licence"),
           "title": d.get("title"),
           "tracks": d.get("tracks")}
    out.update(_compile_kwargs(d))
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def tracklay_plan(d):
    """Plan the multi-track layout gate. ``d`` is
    {"board": {"name"}, "licence": "MIT", "title",
    "tracks", "fps", "px_per_s", "lane_height",
    "rendered": <tracklay_compile output>, "status",
    "accepted": [...]}. Ready needs zero errors AND
    completeness AND verification."""
    return _gate_plan("tracklay", _normalise,
                      _evaluate, d)


def tracklay_check(plan):
    """Validate a :func:`tracklay_plan` dict; findings
    are re-derived, never trusted from the plan."""
    return _gate_check("tracklay", "a", _evaluate,
                       tracklay_coverage, plan)


def tracklay_report(plan):
    """Gate result + per-code counts for one job."""
    return _gate_report(tracklay_check,
                        tracklay_text, plan)


def tracklay_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("tracklay", tracklay_check,
                      plan)


def tracklay_coverage():
    """The six multi-track layout guarantees, all
    enforced, plus honest pipeline coverage: this
    module lays out lanes/clips, measures overlaps,
    coverage, source overruns and audio peak and
    compiles EDL/manifest itself; the NativeScreen
    host that inspired the shape and any recording
    or MP4 render stay outside."""
    return {"total": len(TRACKLAY_GUARANTEES),
            "enforced": len(TRACKLAY_GUARANTEES),
            "guarantees": [g[0]
                           for g in TRACKLAY_GUARANTEES],
            "pipeline": [
                {"stage": "declared", "status": "covered",
                 "note": "board, MIT licence"},
                {"stage": "laid-out", "status": "covered",
                 "note": "lanes, clip rects, overlaps"},
                {"stage": "covered", "status": "covered",
                 "note": "union coverage, gaps"},
                {"stage": "sourced", "status": "covered",
                 "note": "source in/out overruns"},
                {"stage": "mixed", "status": "covered",
                 "note": "audio peak, caption speed"},
                {"stage": "rendered", "status": "covered",
                 "note": "deterministic, hashed"}]}


def _handler(payload):
    """حزمة كاملة، أو {board, licence, title, tracks}
    فيُخطَّط الخط الزمني هنا (mode: "measure")؛ بلا
    مخرج تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "tracklay needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or not bundle.get("tracks"):
            raise ValueError(
                "tracklay needs rendered, or "
                "title+tracks")
        bundle["rendered"] = tracklay_compile(
            bundle["title"], bundle["tracks"],
            **_compile_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = tracklay_report(tracklay_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة تخطيط المسارات المتعددة: خط زمني "
        "بمسارات فيديو/تكبير/قناع/تعليق/صوت/مفاتيح "
        "كل مسار ممر وكل مقطع مستطيل بكسل بدقة "
        "الإطار، وتداخلات المسار الواحد والفجوات "
        "وتغطية الاتحاد للفيديو والتعليقات وتجاوزات "
        "المصدر وذروة الصوت المجموعة خطيًا وقصّها "
        "وسرعة قراءة التعليقات تُقاس، وورقة PNG "
        "وخط SVG زمني وقائمة EDL وبيان تخطيط قبل "
        "الشحن",
        "board{name}, licence, title, tracks, fps?, "
        "px_per_s?, lane_height?, "
        "rendered? | title+tracks, accepted?"),
}
