"""بوابة وجه الحديث الحي المتدفق (film.liveface).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``liveface`` في القلم الحي (run167): عقد
إطارات وجه متدفقة — كل إطار بمعرف ووسم وt_s
وأوزان viseme من مجموعة 15 شكلًا وblink وbrow
وgaze وaudio_rms، والشكل المهيمن وانفتاح الفم
محسوبان لكل إطار، وتزامن الفم مع الصوت مقاس
بنسبة عدم تطابق ومجسّات {t_s, expect_viseme}
تُتحقق ضد المهيمن المحسوب عند زمن فم مُستبَق
بـanticipation، وسلوك رمش طبيعي مقاس (أحداث
ومعدل وعيون مغلقة مطولًا)، وعقد بث fps وتنعيم
وكُمون مقابل ميزانية وتشغيل على الجهاز بلا
خادم، وتغطية تعليقات مقاسة. نموذج
interviewflowai/talking-avatar مدروس منها
(MIT per README كما دوّن القلم؛ مزامنة شفاه
حية من الصوت في المتصفح، نموذج على الجهاز،
بلا خادم، رمش وحواجب طبيعية، استباق فم؛ عقد
فقط، المضيف خارجًا) — لا مضيف ولا كود ولا
أوزان نموذج ولا أفاتار ولا نص مضمّن، ولا
يُدّعى أن نموذج المضيف أو أفاتاره أو كتابة
ملفاته شُغّلت.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث liveface وtalking-avatar في
white_rose لم يجد شيئًا): ``film.phoneme_timing``
توقيت فونيمات، و``film.vecavatar`` أفاتار
متجهي، و``film.wordsync`` توقيت كلمات؛ لا شيء
قبلها بث وجه حي بأوزان viseme لكل إطار
ومهيمن محسوب وتزامن فم/صوت ورمش مقاس وعقد
استباق/كمون/على-الجهاز.

- :func:`liveface_compile` تجميع العقد.
- :func:`liveface_at` حالة وجه عند زمن صوت.
- :func:`liveface_export_json_text` تصدير JSON.
- :func:`liveface_export_csv_text` تصدير CSV.
- :func:`liveface_png_bytes` ورقة بث PNG.
- :func:`liveface_svg_text` أعمدة SVG.
- :func:`liveface_chapters_text` تقرير مجمع
  بالشكل المهيمن markdown.
- :func:`liveface_manifest_text` بيان البث.
- البوابة ``liveface_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, frames, duration_s, probes, captions,
  fps, anticipation_ms, smoothing, latency_ms,
  max_latency_ms, on_device, server_required,
  rendered, status, accepted} بسبع ضمانات.
  الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف talking-avatar (MIT per README،
عقد فقط) ونموذجه وأفاتاره وكتابة ملفات
المضيف يبقون خارجًا؛ البوابة تجمّع وتقيّم
وتحكم هنا محليًا.
"""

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

CAPABILITY = "film.liveface"

LIVEFACE_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(interviewflowai/talking-avatar, MIT per README; "
     "real-time audio-driven lip sync for talking "
     "avatars in the browser, on-device model, no "
     "server, natural blinks and brows, mouth "
     "anticipation by stream delay; house pattern "
     "contract-only, host outside, no code, model "
     "weights, avatar or text copied, and a claimed "
     "non-contract licence blocks)"),
    ("frames", "every streamed face frame is declared "
     "with id, label, t_s, viseme weights, blink, brow, "
     "gaze and audio_rms; duplicate ids, duplicate "
     "times, malformed frames and frames outside the "
     "duration block, unlabelled frames, unsorted "
     "times and dropped-frame gaps warn"),
    ("visemes", "viseme weights use only the declared "
     "15-shape set (sil PP FF TH DD kk CH SS nn RR aa "
     "E I O U), each weight in [0,1] and summing to at "
     "most 1; the dominant viseme and mouth openness "
     "are computed per frame, never asserted, and "
     "unknown shapes or over-full weight sums block"),
    ("sync", "mouth and audio agree: frames with clear "
     "speech (audio_rms above threshold) must show an "
     "open mouth and silent frames must not gape; a "
     "mismatch share over a quarter of frames blocks, "
     "any mismatch warns, and declared probes "
     "{t_s, expect_viseme} are verified against the "
     "computed dominant viseme at the anticipated "
     "mouth time"),
    ("behaviour", "natural behaviour is measured: "
     "blink events (contiguous frames at blink >= 0.8) "
     "are counted with rate per minute, eyes held shut "
     "over 0.6s block, no blink in a long piece or a "
     "frantic blink rate warns, and brow/gaze values "
     "outside their ranges block"),
    ("stream", "the stream contract is declared and "
     "measured: fps, mouth anticipation lead in ms "
     "(negative or over 250ms blocks, over 120ms "
     "warns), smoothing in [0,1], measured latency "
     "against its budget (over budget blocks), and "
     "on-device operation (a required server blocks)"),
    ("exports", "totals are measured: frames, dominant "
     "viseme mix, mouth-open mean, blink events and "
     "rate, sync mismatches, probes passed, latency "
     "headroom, with caption coverage and reading "
     "speed measured and captions under half blocking; "
     "the per-viseme report, sheet, SVG, manifest and "
     "export JSON/CSV are compiled deterministically "
     "and hashed"),
)
LIVEFACE_STATUSES = ("completed", "failed")
LIVEFACE_MAX_ITEMS = 65536
LIVEFACE_VISEMES = ("sil", "PP", "FF", "TH", "DD", "kk",
                    "CH", "SS", "nn", "RR", "aa", "E",
                    "I", "O", "U")
LIVEFACE_OPEN = {"aa": 1.0, "O": 0.85, "E": 0.6,
                 "I": 0.45, "U": 0.55, "RR": 0.5,
                 "DD": 0.4, "nn": 0.35, "TH": 0.3,
                 "CH": 0.35, "SS": 0.25, "kk": 0.4,
                 "FF": 0.2, "PP": 0.0, "sil": 0.0}


def _liveface_num(value, what):
    if isinstance(value, bool) or value is None:
        raise ValueError("liveface %s must be a number"
                         % what)
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("liveface %s must be a number"
                         % what)
    if out != out or out in (float("inf"), float("-inf")):
        raise ValueError("liveface %s must be finite" % what)
    return out


def _liveface_state(frames, t_s, anticipation_ms):
    """Computed face state at audio time t_s: the mouth
    leads the sound, so the displayed frame is the one
    nearest t_s + anticipation; hashed, deterministic."""
    import hashlib as _hashlib
    import json as _json
    mouth_t = round(t_s + anticipation_ms / 1000.0, 6)
    ordered = sorted(frames, key=lambda r: r["t_s"])
    nearest = min(ordered,
                  key=lambda r: (abs(r["t_s"] - mouth_t),
                                 r["t_s"])) if ordered else None
    state = {"t_s": round(t_s, 6), "mouth_t_s": mouth_t,
             "frame": nearest["id"] if nearest else None,
             "dominant": nearest["dominant"]
             if nearest else None,
             "mouth_open": nearest["mouth_open"]
             if nearest else None,
             "blink": nearest["blink"] if nearest else None,
             "brow": nearest["brow"] if nearest else None,
             "gaze": nearest["gaze"] if nearest else None,
             "audio_rms": nearest["audio_rms"]
             if nearest else None}
    state["sha256"] = _hashlib.sha256(_json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def liveface_compile(title, frames, duration_s,
                     probes=None, captions=None, fps=30,
                     anticipation_ms=80, smoothing=0.5,
                     latency_ms=60, max_latency_ms=150,
                     on_device=True,
                     server_required=False):
    """Compile a streaming talking-face contract:
    per-frame viseme weights with computed dominant
    shape and mouth openness, mouth/audio sync,
    measured blink/brow/gaze behaviour, and a declared
    stream (fps, anticipation lead, smoothing, latency
    budget, on-device). Distinct from viseme_track
    (offline mouth segments) and wordsync (word
    timing): this compiles the live face stream."""
    import hashlib as _hashlib
    import json as _json
    if not str(title or "").strip():
        raise ValueError("liveface title required")
    duration = _liveface_num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("liveface duration_s must be > 0")
    for name, value in (("frames", frames),
                        ("probes", probes),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > LIVEFACE_MAX_ITEMS):
            raise ValueError("liveface %s must be a list"
                             % name)
    fps_n = _liveface_num(fps, "fps")
    antic_n = _liveface_num(anticipation_ms,
                            "anticipation_ms")
    smooth_n = _liveface_num(smoothing, "smoothing")
    latency_n = _liveface_num(latency_ms, "latency_ms")
    max_lat_n = _liveface_num(max_latency_ms,
                              "max_latency_ms")
    bad_format = []
    if fps_n <= 0 or fps_n != int(fps_n):
        bad_format.append("fps")
    if antic_n < 0 or antic_n > 250:
        bad_format.append("anticipation_ms")
    if smooth_n < 0 or smooth_n > 1:
        bad_format.append("smoothing")
    if latency_n < 0 or max_lat_n <= 0:
        bad_format.append("latency")
    frame_rows, bad_frames, outside = [], [], []
    sync_mismatch = []
    for item in frames or []:
        if not isinstance(item, dict):
            raise ValueError("liveface frame must be a dict")
        fid = str(item.get("id") or "")
        t_s = round(_liveface_num(item.get("t_s"), "t_s"), 6)
        weights_in = item.get("visemes") or {}
        if not isinstance(weights_in, dict):
            raise ValueError("liveface visemes must be a dict")
        weights, bad = {}, False
        for name, value in weights_in.items():
            w = _liveface_num(value, "viseme weight")
            if name not in LIVEFACE_VISEMES \
                    or w < 0 or w > 1:
                bad = True
            weights[str(name)] = round(w, 6)
        weight_sum = round(sum(weights.values()), 6)
        if weight_sum > 1.000001 or not weights:
            bad = True
        blink = _liveface_num(item.get("blink", 0), "blink")
        brow = _liveface_num(item.get("brow", 0), "brow")
        rms = _liveface_num(item.get("audio_rms", 0),
                            "audio_rms")
        gaze_in = item.get("gaze") or [0, 0]
        if not isinstance(gaze_in, (list, tuple)) \
                or len(gaze_in) != 2:
            raise ValueError("liveface gaze must be [x, y]")
        gaze = [round(_liveface_num(gaze_in[0], "gaze x"), 6),
                round(_liveface_num(gaze_in[1], "gaze y"), 6)]
        if not 0 <= blink <= 1 or not -1 <= brow <= 1 \
                or not 0 <= rms <= 1 \
                or not -1 <= gaze[0] <= 1 \
                or not -1 <= gaze[1] <= 1:
            bad = True
        if not fid or bad:
            bad_frames.append(fid or "?")
        dominant = max(weights, key=lambda k: weights[k]) \
            if weights else None
        mouth_open = round(min(1.0, sum(
            LIVEFACE_OPEN.get(k, 0.0) * w
            for k, w in weights.items())), 6)
        mismatch = (rms > 0.05 and mouth_open <= 0.05) or \
            (rms < 0.02 and mouth_open > 0.4)
        if mismatch:
            sync_mismatch.append(fid or "?")
        if t_s < 0 or t_s > duration:
            outside.append(fid or "?")
        frame_rows.append({
            "id": fid,
            "label": str(item.get("label") or ""),
            "t_s": t_s, "visemes": weights,
            "weight_sum": weight_sum,
            "dominant": dominant,
            "mouth_open": mouth_open,
            "blink": round(blink, 6),
            "brow": round(brow, 6), "gaze": gaze,
            "audio_rms": round(rms, 6),
            "sync_mismatch": mismatch})

    def _dups(values):
        seen = {}
        for value in values:
            if value or value == 0:
                seen[value] = seen.get(value, 0) + 1
        return sorted(k for k, v in seen.items() if v > 1)

    duplicate_frames = _dups([r["id"] for r in frame_rows])
    duplicate_times = _dups([r["t_s"] for r in frame_rows])
    times = [r["t_s"] for r in frame_rows]
    unsorted = times != sorted(times)
    ordered = sorted(frame_rows, key=lambda r: r["t_s"])
    gaps = [round(b["t_s"] - a["t_s"], 6)
            for a, b in zip(ordered, ordered[1:])]
    frame_interval = 1.0 / fps_n if fps_n > 0 else 0.0
    dropped = sum(1 for g in gaps
                  if frame_interval
                  and g > 2.5 * frame_interval)
    blink_events, held_shut, run = 0, [], None
    for row in ordered + [None]:
        shut = row is not None and row["blink"] >= 0.8
        if shut and run is None:
            run = row["t_s"]
        elif not shut and run is not None:
            blink_events += 1
            end = row["t_s"] if row is not None else duration
            if end - run > 0.6:
                held_shut.append(round(run, 6))
            run = None
    blink_rate = round(blink_events / (duration / 60.0), 6) \
        if duration else 0.0
    viseme_mix = {name: sum(1 for r in frame_rows
                            if r["dominant"] == name)
                  for name in LIVEFACE_VISEMES}
    labels = {}
    for row in frame_rows:
        if row["label"]:
            labels.setdefault(row["label"].lower(),
                              []).append(row["id"])
    probe_rows, probe_mismatches = [], []
    probe_unknown, probe_outside = [], []
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError("liveface probe must be a dict")
        t_s = round(_liveface_num(probe.get("t_s"),
                                  "probe t_s"), 6)
        expect = str(probe.get("expect_viseme") or "")
        row = {"t_s": t_s, "expect_viseme": expect,
               "passed": False, "dominant": None,
               "frame": None, "mouth_t_s": None}
        if expect not in LIVEFACE_VISEMES:
            probe_unknown.append(expect or "?")
        elif t_s < 0 or t_s > duration:
            probe_outside.append("%s@%s" % (expect, t_s))
        else:
            state = _liveface_state(frame_rows, t_s, antic_n)
            row.update({"dominant": state["dominant"],
                        "frame": state["frame"],
                        "mouth_t_s": state["mouth_t_s"]})
            row["passed"] = state["dominant"] == expect
            if not row["passed"]:
                probe_mismatches.append(
                    "%s@%s" % (expect, t_s))
        probe_rows.append(row)
    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _liveface_num(scene.get("start_s"),
                              "caption start_s")
        end = _liveface_num(scene.get("end_s"),
                            "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(scene.get("text") or "")
        caption_rows.append({"start_s": round(start, 6),
                             "end_s": round(end, 6),
                             "text": text})
        cspans.append((max(start, 0.0), min(end, duration)))
        if start < 0 or end > duration:
            timeline_outside.append(text[:24] or "?")
        if len(text.split()) / (end - start) > 4:
            fast_captions.append(text[:24])

    def _union(spans):
        covered_s, cur = 0.0, None
        for start, end in sorted(spans):
            if end <= start:
                continue
            if cur is None or start > cur[1]:
                if cur is not None:
                    covered_s += cur[1] - cur[0]
                cur = [start, end]
            else:
                cur[1] = max(cur[1], end)
        if cur is not None:
            covered_s += cur[1] - cur[0]
        return covered_s

    mismatch_share = round(
        len(sync_mismatch) / len(frame_rows), 6) \
        if frame_rows else 0.0
    probes_passed = sum(1 for r in probe_rows if r["passed"])
    stream_blocked = bool(server_required) or not on_device \
        or latency_n > max_lat_n
    out = {
        "title": str(title), "duration_s": round(duration, 6),
        "fps": int(fps_n) if fps_n > 0 else 0,
        "anticipation_ms": round(antic_n, 6),
        "smoothing": round(smooth_n, 6),
        "latency_ms": round(latency_n, 6),
        "max_latency_ms": round(max_lat_n, 6),
        "latency_headroom_ms": round(max_lat_n - latency_n, 6),
        "on_device": bool(on_device),
        "server_required": bool(server_required),
        "frames": frame_rows, "probes": probe_rows,
        "captions": caption_rows,
        "stats": {
            "frames": len(frame_rows),
            "viseme_mix": viseme_mix,
            "mouth_open_mean": round(sum(
                r["mouth_open"] for r in frame_rows)
                / len(frame_rows), 6) if frame_rows else 0.0,
            "mouth_open_max": max(
                [r["mouth_open"] for r in frame_rows],
                default=0.0),
            "blink_events": blink_events,
            "blink_rate_per_min": blink_rate,
            "held_shut": held_shut,
            "sync_mismatch": sync_mismatch,
            "sync_mismatch_share": mismatch_share,
            "dropped_gaps": dropped,
            "max_gap_s": max(gaps) if gaps else 0.0,
            "probes": len(probe_rows),
            "probes_passed": probes_passed,
            "probes_failed": len(probe_rows) - probes_passed,
            "bad_format": bad_format,
            "bad_frames": sorted(set(bad_frames)),
            "outside": sorted(set(outside)),
            "duplicate_frames": duplicate_frames,
            "duplicate_times": duplicate_times,
            "probe_mismatches": probe_mismatches,
            "probe_unknown": sorted(set(probe_unknown)),
            "probe_outside": probe_outside,
            "timeline_outside": sorted(set(timeline_outside)),
            "unlabelled": [r["id"] for r in frame_rows
                           if not r["label"]],
            "duplicate_label_text": {
                k: v for k, v in sorted(labels.items())
                if len(v) > 1},
            "unsorted": unsorted,
            "no_blink": bool(frame_rows) and duration > 8
            and blink_events == 0,
            "frantic_blink": blink_rate > 30,
            "anticipation_high": antic_n > 120,
            "latency_tight": max_lat_n > 0
            and latency_n > 0.8 * max_lat_n
            and latency_n <= max_lat_n,
            "stream_blocked": stream_blocked,
            "caption_coverage": round(
                _union(cspans) / duration, 6),
            "fast_captions": fast_captions,
            "no_frames": not frame_rows,
            "ship_ready": bool(
                frame_rows and not bad_format
                and not bad_frames and not outside
                and not duplicate_frames
                and not duplicate_times
                and not held_shut
                and mismatch_share <= 0.25
                and not stream_blocked
                and not probe_mismatches
                and not probe_unknown
                and not probe_outside
                and not timeline_outside)}}
    out["sha256"] = _hashlib.sha256(_json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def liveface_at(title, frames, duration_s, t_s, **kwargs):
    """Computed face state at audio time t_s: the mouth
    leads by the declared anticipation, so the frame
    shown is nearest t_s + anticipation; dominant
    viseme, mouth openness, blink, brow and gaze,
    hashed; times outside the duration are refused."""
    req = liveface_compile(title, frames, duration_s,
                           **kwargs)
    t_n = _liveface_num(t_s, "t_s")
    if not 0 <= t_n <= req["duration_s"]:
        raise ValueError("t_s %r outside [0, %s]"
                         % (t_s, req["duration_s"]))
    state = _liveface_state(req["frames"], t_n,
                            req["anticipation_ms"])
    state["title"] = req["title"]
    state["summary"] = {
        "frames": req["stats"]["frames"],
        "blink_events": req["stats"]["blink_events"],
        "sync_mismatch_share":
            req["stats"]["sync_mismatch_share"],
        "probes_passed": req["stats"]["probes_passed"],
        "ship_ready": req["stats"]["ship_ready"]}
    return state


def liveface_export_json_text(title, frames, duration_s,
                              **kwargs):
    """Live-face export as JSON text, frames grouped by
    dominant viseme plus every frame and probe row."""
    import json as _json
    req = liveface_compile(title, frames, duration_s,
                           **kwargs)
    st = req["stats"]
    grouped = {name: [dict(r) for r in req["frames"]
                      if r["dominant"] == name]
               for name in LIVEFACE_VISEMES
               if st["viseme_mix"][name]}
    payload = {"title": req["title"],
               "duration_s": req["duration_s"],
               "fps": req["fps"],
               "anticipation_ms": req["anticipation_ms"],
               "latency_ms": req["latency_ms"],
               "max_latency_ms": req["max_latency_ms"],
               "on_device": req["on_device"],
               "frames": st["frames"],
               "viseme_mix": st["viseme_mix"],
               "blink_events": st["blink_events"],
               "blink_rate_per_min":
                   st["blink_rate_per_min"],
               "sync_mismatch_share":
                   st["sync_mismatch_share"],
               "probes": st["probes"],
               "probes_passed": st["probes_passed"],
               "ship_ready": st["ship_ready"],
               "sha256": req["sha256"],
               "by_viseme": grouped,
               "frame_rows": req["frames"],
               "probe_rows": req["probes"]}
    return _json.dumps(payload, indent=2,
                       ensure_ascii=False) + "\n"


def liveface_export_csv_text(title, frames, duration_s,
                             **kwargs):
    """One row per frame as CSV, plus a totals row."""
    import csv as _csv
    import io as _io
    import json as _json
    payload = _json.loads(liveface_export_json_text(
        title, frames, duration_s, **kwargs))
    buffer = _io.StringIO()
    writer = _csv.writer(buffer, lineterminator="\n")
    writer.writerow(["frame", "label", "t_s", "dominant",
                     "mouth_open", "blink", "brow",
                     "audio_rms"])
    for row in payload["frame_rows"]:
        writer.writerow([row["id"], row["label"],
                         row["t_s"], row["dominant"],
                         row["mouth_open"], row["blink"],
                         row["brow"], row["audio_rms"]])
    writer.writerow(["total", payload["fps"],
                     payload["frames"],
                     payload["blink_events"],
                     payload["blink_rate_per_min"],
                     payload["sync_mismatch_share"],
                     payload["probes_passed"],
                     payload["probes"]])
    return buffer.getvalue()


def liveface_chapters_text(title, frames, duration_s,
                           **kwargs):
    """Per-viseme report markdown: one heading per
    dominant viseme present, one line per frame, then
    every probe verdict."""
    req = liveface_compile(title, frames, duration_s,
                           **kwargs)
    st = req["stats"]
    out_rows = ["# liveface %s %.3fs %dfps"
                % (req["title"], req["duration_s"],
                   req["fps"])]
    for name in LIVEFACE_VISEMES:
        if not st["viseme_mix"][name]:
            continue
        out_rows.append("## viseme %s (%d frames)"
                        % (name, st["viseme_mix"][name]))
        for row in req["frames"]:
            if row["dominant"] != name:
                continue
            out_rows.append(
                "- %s %s t %.3fs open %.2f blink %.2f "
                "brow %.2f rms %.2f"
                % (row["id"], row["label"], row["t_s"],
                   row["mouth_open"], row["blink"],
                   row["brow"], row["audio_rms"]))
    for probe in req["probes"]:
        out_rows.append(
            "probe %s@%.3f dominant %s passed %s"
            % (probe["expect_viseme"], probe["t_s"],
               probe["dominant"], probe["passed"]))
    out_rows.append(
        "frames %d blinks %d rate %.1f/min mismatch "
        "%.0f%% probes %d/%d captions %.0f%%"
        % (st["frames"], st["blink_events"],
           st["blink_rate_per_min"],
           100 * st["sync_mismatch_share"],
           st["probes_passed"], st["probes"],
           100 * st["caption_coverage"]))
    return "\n".join(out_rows) + "\n"


def liveface_manifest_text(title, frames, duration_s,
                           **kwargs):
    """Live-face manifest with every frame/probe row."""
    req = liveface_compile(title, frames, duration_s,
                           **kwargs)
    st = req["stats"]
    out_rows = ["# liveface %s %.3fs %dfps anticipation "
                "%sms latency %s/%sms on-device %s "
                "frames %d blinks %d probes %d/%d "
                "ship %s captions %.0f%% sha %s"
                % (req["title"], req["duration_s"],
                   req["fps"], req["anticipation_ms"],
                   req["latency_ms"],
                   req["max_latency_ms"],
                   req["on_device"], st["frames"],
                   st["blink_events"], st["probes_passed"],
                   st["probes"], st["ship_ready"],
                   100 * st["caption_coverage"],
                   req["sha256"][:16])]
    for row in req["frames"]:
        out_rows.append(
            "frame %s %s t %.3fs %s open %.2f blink "
            "%.2f brow %.2f rms %.2f"
            % (row["id"], row["label"], row["t_s"],
               row["dominant"], row["mouth_open"],
               row["blink"], row["brow"],
               row["audio_rms"]))
    for probe in req["probes"]:
        out_rows.append("probe %s@%.3f passed %s"
                        % (probe["expect_viseme"],
                           probe["t_s"], probe["passed"]))
    out_rows.append(
        "mismatch %s held-shut %s probe-mismatch %s"
        % (st["sync_mismatch"] or "none",
           st["held_shut"] or "none",
           st["probe_mismatches"] or "none"))
    return "\n".join(out_rows) + "\n"


def liveface_png_bytes(title, frames, duration_s, **kwargs):
    """Face-stream sheet: mouth-openness bars over time
    coloured by dominant viseme, blink markers, and
    the computed state at the middle time."""
    import io as _io
    from PIL import Image, ImageDraw
    req = liveface_compile(title, frames, duration_s,
                           **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "liveface %s: %d frames %dfps anticipation "
              "%sms ship %s"
              % (req["title"], st["frames"], req["fps"],
                 req["anticipation_ms"],
                 st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "blinks %d rate %.1f/min mismatch %.0f%% "
              "probes %d/%d latency %s/%sms"
              % (st["blink_events"],
                 st["blink_rate_per_min"],
                 100 * st["sync_mismatch_share"],
                 st["probes_passed"], st["probes"],
                 req["latency_ms"],
                 req["max_latency_ms"]),
              fill=(200, 210, 230))
    colours = [(53, 165, 140), (233, 196, 106),
               (231, 111, 81), (120, 170, 240),
               (190, 140, 230)]
    rows = req["frames"]
    bar_w = 1040.0 / max(len(rows), 1)
    for index, row in enumerate(rows):
        x = 30.0 + index * bar_w
        h = 300.0 * row["mouth_open"]
        colour = colours[LIVEFACE_VISEMES.index(
            row["dominant"]) % len(colours)] \
            if row["dominant"] in LIVEFACE_VISEMES \
            else (90, 100, 128)
        draw.rectangle([x, 380.0 - h,
                        x + max(bar_w - 2, 1), 380.0],
                       fill=colour)
        if row["blink"] >= 0.8:
            draw.ellipse([x, 396, x + 10, 406],
                         fill=(240, 240, 245))
        if index % max(1, len(rows) // 12 or 1) == 0:
            draw.text((x, 416), "%.1fs" % row["t_s"],
                      fill=(180, 190, 210))
            draw.text((x, 436), str(row["dominant"]),
                      fill=(180, 190, 210))
    mid = req["duration_s"] / 2.0
    state = _liveface_state(rows, mid,
                            req["anticipation_ms"])
    notes = ["t %.2fs mouth %.2fs frame %s dominant %s "
             "open %s captions %.0f%%"
             % (mid, state["mouth_t_s"], state["frame"],
                state["dominant"], state["mouth_open"],
                100 * st["caption_coverage"]),
             "liveface sha %s" % req["sha256"][:16]]
    y = 500
    for note in notes:
        draw.text((30, y), note[:96],
                  fill=(180, 240, 200))
        y += 18
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def liveface_svg_text(title, frames, duration_s, **kwargs):
    """Mouth-openness bars coloured by dominant viseme
    as SVG, blink markers included."""
    req = liveface_compile(title, frames, duration_s,
                           **kwargs)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="420">',
           '<rect width="1100" height="420" '
           'fill="#181820"/>']
    palette = ["#35a58c", "#e9c46a", "#e76f51",
               "#78aaf0", "#be8ce6"]
    rows = req["frames"]
    bar_w = 1040.0 / max(len(rows), 1)
    for index, row in enumerate(rows):
        x = 30.0 + index * bar_w
        h = 300.0 * row["mouth_open"]
        colour = palette[LIVEFACE_VISEMES.index(
            row["dominant"]) % len(palette)] \
            if row["dominant"] in LIVEFACE_VISEMES \
            else "#5a6480"
        out.append(
            '<rect id="frame-%s" x="%.0f" y="%.0f" '
            'width="%.0f" height="%.0f" fill="%s"/>'
            % (row["id"], x, 340.0 - h,
               max(bar_w - 2, 1), h, colour))
        if row["blink"] >= 0.8:
            out.append(
                '<circle id="blink-%s" cx="%.0f" '
                'cy="360" r="5" fill="#f0f0f5"/>'
                % (row["id"], x + bar_w / 2.0))
    out.append(
        '<text x="30" y="392" fill="#b4f0c8" '
        'font-size="13">liveface %s: %d frames, '
        'blinks %d, probes %d/%d</text>'
        % (req["title"], req["stats"]["frames"],
           req["stats"]["blink_events"],
           req["stats"]["probes_passed"],
           req["stats"]["probes"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _liveface_kwargs(d):
    return {"probes": d.get("probes"),
            "captions": d.get("captions"),
            "fps": d.get("fps", 30),
            "anticipation_ms": d.get("anticipation_ms", 80),
            "smoothing": d.get("smoothing", 0.5),
            "latency_ms": d.get("latency_ms", 60),
            "max_latency_ms": d.get("max_latency_ms", 150),
            "on_device": d.get("on_device", True),
            "server_required": d.get("server_required",
                                     False)}


def _liveface_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("liveface-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("liveface-licence", "error",
            "licence %r is not contract-only "
            "(interviewflowai/talking-avatar, MIT per "
            "README, streaming talking-face contract; "
            "house pattern contract-only, host outside, "
            "no code, weights or avatar copied)"
            % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = liveface_compile(
            d.get("title"), d.get("frames"),
            d.get("duration_s"), **_liveface_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("liveface-invalid-input", "error", str(exc),
            "declare a face stream the compiler "
            "can hold", "frames")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"frames": st["frames"],
                 "blink_events": st["blink_events"],
                 "sync_mismatch_share":
                     st["sync_mismatch_share"],
                 "probes_passed": st["probes_passed"],
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_frames"]:
            add("liveface-empty", "error",
                "frames must be declared",
                "declare the streamed face frames",
                "frames")
        if st["bad_format"]:
            add("liveface-format", "error",
                "declared fps/anticipation/smoothing/"
                "latency %s is not sane"
                % (st["bad_format"],),
                "declare fps, anticipation 0-250ms, "
                "smoothing 0-1 and a latency budget "
                "honestly", "stream")
        if st["duplicate_frames"]:
            add("liveface-duplicate-id", "error",
                "duplicate frame id %s"
                % (st["duplicate_frames"],),
                "one id per frame", "frames")
        if st["duplicate_times"]:
            add("liveface-duplicate-time", "error",
                "duplicate frame time %s"
                % (st["duplicate_times"],),
                "one frame per t", "frames")
        if st["bad_frames"]:
            add("liveface-bad-input", "error",
                "bad frame %s" % (st["bad_frames"],),
                "known visemes, weights in [0,1] "
                "summing to at most 1, blink/brow/"
                "gaze/rms in range on every frame",
                "visemes")
        if st["outside"]:
            add("liveface-outside", "error",
                "frame outside the %.3fs piece: %s"
                % (proof["duration_s"], st["outside"]),
                "keep frame times inside the duration",
                "frames")
        if st["sync_mismatch_share"] > 0.25:
            add("liveface-sync-mismatch", "error",
                "mouth/audio mismatch on %.0f%% of "
                "frames: %s"
                % (100 * st["sync_mismatch_share"],
                   st["sync_mismatch"][:8]),
                "open the mouth on speech, rest it in "
                "silence", "sync")
        elif st["sync_mismatch"]:
            add("liveface-sync-mismatch", "warning",
                "mouth/audio mismatch on frame(s) %s"
                % (st["sync_mismatch"][:8],),
                "open the mouth on speech, rest it in "
                "silence", "sync")
        if st["held_shut"]:
            add("liveface-held-shut", "error",
                "eyes held shut over 0.6s from %s"
                % (st["held_shut"],),
                "blinks are brief; reopen the eyes",
                "behaviour")
        if st["stream_blocked"]:
            add("liveface-stream-blocked", "error",
                "stream breaks its contract: latency "
                "%sms vs budget %sms, on-device %s, "
                "server required %s"
                % (proof["latency_ms"],
                   proof["max_latency_ms"],
                   proof["on_device"],
                   proof["server_required"]),
                "stay inside the latency budget and "
                "on-device", "stream")
        if st["probe_unknown"] or st["probe_outside"]:
            add("liveface-unknown-ref", "error",
                "unknown or outside probe %s %s"
                % (st["probe_unknown"],
                   st["probe_outside"]),
                "probe declared visemes inside the "
                "duration only", "sync")
        if st["probe_mismatches"]:
            add("liveface-probe-mismatch", "error",
                "probe(s) whose computed dominant "
                "viseme differs from the declared "
                "expectation: %s"
                % (st["probe_mismatches"],),
                "fix the frame weights or the probe; "
                "evaluation is deterministic", "sync")
        if st["timeline_outside"]:
            add("liveface-timeline-outside", "error",
                "caption outside the %.3fs piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep the captions inside the duration",
                "exports")
        if st["caption_coverage"] < 0.5:
            add("liveface-caption-coverage", "error",
                "captions cover only %.0f%% of the "
                "timeline"
                % (100 * st["caption_coverage"],),
                "caption at least half the timeline",
                "exports")
        if st["unlabelled"]:
            add("liveface-unlabelled", "warning",
                "unlabelled frame(s) %s"
                % (st["unlabelled"],),
                "label every frame", "frames")
        if st["duplicate_label_text"]:
            add("liveface-duplicate-label", "warning",
                "label(s) shared: %s"
                % (st["duplicate_label_text"],),
                "one label per frame", "frames")
        if st["unsorted"]:
            add("liveface-unsorted", "warning",
                "frames not declared in time order",
                "declare frames sorted by t_s", "frames")
        if st["dropped_gaps"]:
            add("liveface-dropped", "warning",
                "%d gap(s) over 2.5 frame intervals "
                "(max %.3fs)"
                % (st["dropped_gaps"], st["max_gap_s"]),
                "stream every frame; fill the gaps",
                "frames")
        if st["no_blink"]:
            add("liveface-no-blink", "warning",
                "no blink in a %.1fs piece"
                % proof["duration_s"],
                "natural faces blink; add blinks",
                "behaviour")
        if st["frantic_blink"]:
            add("liveface-frantic-blink", "warning",
                "blink rate %.1f/min is frantic"
                % st["blink_rate_per_min"],
                "calm the blink rate", "behaviour")
        if st["anticipation_high"]:
            add("liveface-anticipation-high", "warning",
                "mouth anticipation %sms is high"
                % proof["anticipation_ms"],
                "keep the mouth lead near 80ms",
                "stream")
        if st["latency_tight"]:
            add("liveface-latency-tight", "warning",
                "latency %sms is over 80%% of its "
                "%sms budget"
                % (proof["latency_ms"],
                   proof["max_latency_ms"]),
                "leave latency headroom", "stream")
        if st["fast_captions"]:
            add("liveface-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed",
                "exports")
        if complete:
            if rendered != proof:
                add("liveface-rendered-mismatch", "error",
                    "rendered liveface compile differs "
                    "from liveface_compile output",
                    "ship liveface_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in LIVEFACE_STATUSES:
        add("liveface-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("liveface-output-failed", "error",
            "liveface marked failed",
            "recompile the face stream; do not ship",
            "declared")
    return findings, complete, verified, facts


def _liveface_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'liveface', raw, accepted, errors_first=True)


def _liveface_evaluate(d):
    return _gate_evaluate(_liveface_raw_findings,
                          _liveface_apply_accepted, d)


def _liveface_normalise(d):
    return _gate_normalise(
        d, 'liveface',
        ('board', 'licence', 'title', 'frames',
         'duration_s'),
        _liveface_kwargs)


def liveface_plan(d):
    """Plan the liveface gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "frames", "duration_s", "probes", "captions",
    "fps", "anticipation_ms", "smoothing",
    "latency_ms", "max_latency_ms", "on_device",
    "server_required", "rendered":
    <liveface_compile output>, "status", "accepted":
    [...]}. Ready needs zero errors AND completeness
    AND verification."""
    return _gate_plan("liveface", _liveface_normalise,
                      _liveface_evaluate, d)


def liveface_check(plan):
    """Validate a :func:`liveface_plan` dict; findings
    are re-derived, never trusted."""
    return _gate_check("liveface", "a", _liveface_evaluate,
                       liveface_coverage, plan)


def liveface_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(liveface_check, liveface_text, plan)


def liveface_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("liveface", liveface_check, plan)


def liveface_coverage():
    """The seven liveface guarantees, all enforced, plus
    honest pipeline coverage: the Pen compiles and
    evaluates the declared streaming talking-face
    contract itself (viseme weights, computed dominant
    shape and mouth openness, mouth/audio sync, blink
    behaviour, anticipation/latency/on-device stream,
    probes, caption coverage); the talking-avatar host
    (MIT per README, contract only), its model, avatar
    and host file write stay outside."""
    return _gate_coverage(
        LIVEFACE_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('frames', 'covered',
          'id, label, t_s, weights, blink'),
         ('visemes', 'covered',
          '15 shapes, dominant computed'),
         ('sync', 'covered',
          'mouth vs audio, probes verified'),
         ('behaviour', 'covered',
          'blinks, brow, gaze measured'),
         ('stream', 'covered',
          'anticipation, latency, on-device'),
         ('exports', 'covered',
          'report, captions, sheet, renders')])


def _handler(payload):
    """حكم film.liveface على حزمة معلنة.

    بحمولة فيها title وframes وduration_s بلا
    rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "liveface needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("frames") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "liveface needs rendered, or "
                "title+frames+duration_s")
        bundle["rendered"] = liveface_compile(
            bundle["title"], bundle["frames"],
            bundle["duration_s"],
            **_liveface_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = liveface_report(liveface_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة وجه الحديث الحي المتدفق: عقد "
        "إطارات وجه بأوزان viseme من 15 شكلًا "
        "ومهيمن وانفتاح فم محسوبين لكل إطار "
        "وblink وbrow وgaze وتزامن فم مع صوت "
        "بنسبة عدم تطابق ومجسّات شكل مهيمن عند "
        "زمن فم مستبق ورمش طبيعي مقاس وعقد بث "
        "fps واستباق وتنعيم وكمون مقابل "
        "ميزانية وتشغيل على الجهاز بلا خادم، "
        "وورقة بث PNG ومخطط SVG وتقرير مجمع "
        "بالشكل وبيان وتصدير JSON وCSV قبل "
        "الشحن (liveface streaming talking face "
        "viseme dominant mouth open blink brow "
        "gaze lip sync anticipation latency "
        "on-device probe ship auditable)",
        "board{name}, licence, title, frames, "
        "duration_s, probes?, captions?, fps?, "
        "anticipation_ms?, smoothing?, "
        "latency_ms?, max_latency_ms?, "
        "on_device?, server_required?, rendered? "
        "| title+frames+duration_s, accepted?"),
}
