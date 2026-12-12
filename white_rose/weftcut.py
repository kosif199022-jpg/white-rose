"""
بوابة خط زمني محلي يقوده وكيل خارجي
(film.weftcut).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``weftcut`` في القلم الحي (blob 5884e4a3
مطابق لريموته عند a2cd90b): أفكار سير عمل مدروسة
2026-12-12 من WeftCut/WeftCut (MIT كما دوّنها
القلم، عقد فقط؛ محرر فيديو محلي مجاني يقود وكيل
خارجي خطه الزمني كله عبر خادم أدوات على الحلقة
المحلية: صفوف A/B-roll وصف ترجمات، وقصّات
دقيقة بالإطار، وصوت وفيديو مرتبطان، وتراكبات
حركة مكتوبة بالكود («Motifs») تُقاد إطارًا
بإطار فيتطابق المعاينة والتصدير بكسلًا، وكل
جلسة وكيل تبدأ من نقطة تفتيش مع وسم النطاقات
المتأثرة فرقًا (changed/new/gone) وتراجع بنقرة
واحدة، وتحليل لقطات وصمت يعمل محليًا، وبلا
نموذج مدمج). لا كود ولا نص ولا بيانات منسوخة
عدا بيانات الإثبات الاصطناعية نفسها التي هي
العقد. محرر المضيف ووكيله ونماذجه تبقى خارجًا:
لا خادم يُشغَّل هنا ولا نموذج يُدمج. البوابة
تطبّق عمليات التحرير المعلنة فعلًا على الخط
الزمني قبل الجلسة، وتعيد حساب نطاقات الفرق
وبصمة التراجع، وتأخذ عينات كل موتيف دالةً
نقية في الإطار، وتعيد بناء مكدس رأس التشغيل،
وتغلق فجوات الصمت، وتعيد بصمات المخرجات من
البايتات الحقيقية، وتصيّر لوحة الخط الزمني
محليًا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.coedit`` تحكم تحريرًا تعاونيًا
بعمليات؛ و``film.liveboard`` لوحة حية؛ و
``film.motionstack`` مكدس حركة؛ weftcut تحكم
خطًا زمنيًا محليًا كاملًا يقوده وكيل خارجي
بجلسة نقطة تفتيش وفرق وتراجع وموتيفات نقية
الإطار وتحليل لقطات وصمت.

- :func:`weftcut_timeline` صفوف المقاطع ونهاية الخط.
- :func:`weftcut_apply_ops` تطبيق عمليات الوكيل فعلًا.
- :func:`weftcut_diff` نطاقات changed/new/gone.
- :func:`weftcut_motif_scan` فخاخ نقاء الإطار.
- :func:`weftcut_motif_frame` موتيف عند إطار واحد.
- :func:`weftcut_playhead_stack` طبقات رأس التشغيل.
- :func:`weftcut_shot_cuts` قصّات داخل A-roll.
- :func:`weftcut_close_gaps` إغلاق فجوات الصمت.
- :func:`weftcut_map_frame` خريطة إطار بعد الإغلاق.
- :func:`weftcut_compile` تجميع العقد وحكمه.
- :func:`weftcut_png_bytes` لوحة الخط الزمني.
- :func:`weftcut_outputs` المخرجات وبصماتها.
- :func:`weftcut_manifest_text` بيان العقد.
- :func:`weftcut_export_json_text` تصدير JSON.
- :func:`weftcut_export_csv_text` تصدير CSV.
- :func:`weftcut_demo_bundle` حزمة العرض الواقعية.
البوابة ``weftcut_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem, fps,
width, height, before_clips, clips, motifs, session,
motif_samples, playhead, analysis, tools, export,
renderer, transcription, account, telemetry, api_key,
outputs, compile_hash, rendered, status, accepted}
بتسع ضمانات. الإعفاءات بكود دقيق + سبب. الفحص
مربوط بمصنع ``gate_check_fn`` المشترك، ومساعدا
العدد والبصمة مربوطان بالمشترك. تحذير واحد خاص
بالوردة: غياب محرك نسخ محلي (transcription
none) يجعل مسار الترجمات غير مُختبَر فتحذّر
(القلم لا تحذير عنده؛ موثّق، ولا يغيّر حقائق
الإثبات الجيدة/السيئة).

حد صريح: مضيف WeftCut/WeftCut (MIT كما دوّنها
القلم، عقد فقط) ومحرره ووكيله ونماذجه وخادم
أدواته تبقى خارجًا؛ البوابة تحسب وتصيّر وتحكم
هنا محليًا فقط، ولا يُدّعى أن المضيف شُغّل.
"""
import csv
import io
import json

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.weftcut"

WEFTCUT_GUARANTEES = (
    ("timeline", "A/B-roll, captions, titles, motifs, music "
     "and audio rows; clips frame-aligned, no overlap on a "
     "row, linked audio/video pairs share one span"),
    ("diff", "an agent session starts at a checkpoint, its "
     "ops really apply to the before-timeline and land on "
     "the shipped clips; changed/new/gone diff ranges "
     "recompute and undo restores the checkpoint hash"),
    ("motif", "code overlays are a pure function of frame: "
     "declared parameters, no wall clock/random/timers/"
     "remote refs, same frame same hash in preview and "
     "export"),
    ("playhead", "the playhead stack lists every layer "
     "active at that frame, topmost first, recomputed from "
     "spans and z order"),
    ("analysis", "shot cuts land on detected shot changes "
     "inside the A roll; removing pauses closes the gaps "
     "and the new duration/frame map recompute"),
    ("tools", "the tool surface covers timeline, motion, "
     "captions, audio, analysis, motif, history, review "
     "and export; loopback bind with bearer auth, no "
     "bundled model, the agent stays outside"),
    ("export", "local export at the project size/fps with "
     "frame count = timeline end; project/board/csv "
     "output hashes recompute from real bytes"),
    ("local", "editing, analysis and export run locally; "
     "transcription is a local engine or none, no account, "
     "no telemetry, no remote asset"),
    ("ship", "compile shipped verbatim and hashed"))
WEFTCUT_STATUSES = ("completed", "failed")
WEFTCUT_LOCAL = ("local", "mock", "living-pen",
                 "weftcut-local", "headless-local")
WEFTCUT_TRACKS = ("a_roll", "b_roll", "captions", "titles",
                  "motifs", "music", "audio")
WEFTCUT_MOTIFS = ("lower_third", "countdown", "text_fx",
                  "headline", "stamp")
WEFTCUT_OPS = ("trim", "move", "split", "add", "remove",
               "restyle")
WEFTCUT_CATEGORIES = ("timeline", "motion", "captions",
                      "audio", "analysis", "motif",
                      "history", "review", "export")
WEFTCUT_FORMATS = ("h264", "hevc", "av1", "prores", "dnxhr")
WEFTCUT_TRAPS = ("Date.now", "Math.random", "setInterval",
                 "setTimeout", "requestAnimationFrame",
                 "performance.now", "fetch(", "http://",
                 "https://")

_weftcut_num = _gate_num_finite_named
_weftcut_hash = _gate_hash


def _span(clip):
    start = int(clip.get("start_f", 0))
    return start, start + int(clip.get("dur_f", 0))


def weftcut_timeline(bundle):
    """صفوف المقاطع مرتبة، ونهاية الخط الزمني
    بالإطار وبالثانية عند fps المعلن."""
    rows = {kind: [] for kind in WEFTCUT_TRACKS}
    end = 0
    for clip in bundle.get("clips") or []:
        if clip.get("track") in rows:
            rows[clip["track"]].append(clip)
        end = max(end, _span(clip)[1])
    for row in rows.values():
        row.sort(key=lambda c: (_span(c)[0],
                                str(c.get("id"))))
    fps = bundle.get("fps") or 30
    return {"rows": rows, "end_f": end,
            "duration_s": round(end / fps, 3) if fps else 0}


def weftcut_apply_ops(clips, ops):
    """تطبيق عمليات تحرير الوكيل فعلًا على قائمة
    مقاطع؛ ترجع القائمة الجديدة مرتبة بالصف
    ثم البداية ثم المعرّف."""
    out = [dict(c) for c in clips or []]

    def find(cid):
        for clip in out:
            if clip.get("id") == cid:
                return clip
        raise ValueError("op names unknown clip %r" % cid)

    for op in ops or []:
        kind = op.get("op")
        if kind == "trim":
            clip = find(op.get("clip"))
            if op.get("start_f") is not None:
                clip["start_f"] = int(op["start_f"])
            if op.get("dur_f") is not None:
                clip["dur_f"] = int(op["dur_f"])
        elif kind == "move":
            find(op.get("clip"))["start_f"] = \
                int(op.get("start_f", 0))
        elif kind == "split":
            clip = find(op.get("clip"))
            at = int(op.get("at_f", 0))
            start, end = _span(clip)
            if not start < at < end:
                raise ValueError(
                    "split of %r at %d outside %d-%d"
                    % (clip.get("id"), at, start, end))
            right = dict(clip)
            right["id"] = str(clip["id"]) + "b"
            right["start_f"] = at
            right["dur_f"] = end - at
            clip["dur_f"] = at - start
            out.append(right)
        elif kind == "add":
            new = dict(op.get("clip") or {})
            if any(c.get("id") == new.get("id") for c in out):
                raise ValueError("add duplicates clip %r"
                                 % new.get("id"))
            out.append(new)
        elif kind == "remove":
            out.remove(find(op.get("clip")))
        elif kind == "restyle":
            clip = find(op.get("clip"))
            for key in ("text", "style", "z"):
                if op.get(key) is not None:
                    clip[key] = op[key]
        else:
            raise ValueError("unknown op %r" % kind)
    out.sort(key=lambda c: (str(c.get("track")),
                            _span(c)[0], str(c.get("id"))))
    return out


def weftcut_diff(before, after):
    """نطاقات changed/new/gone بين قائمتي مقاطع،
    مرتبة ببداية النطاق ثم المعرّف."""
    old = {c.get("id"): c for c in before or []}
    new = {c.get("id"): c for c in after or []}
    diff = []
    for cid in sorted(set(old) | set(new), key=str):
        if cid not in old:
            kind, clip = "new", new[cid]
            start, end = _span(clip)
        elif cid not in new:
            kind, clip = "gone", old[cid]
            start, end = _span(clip)
        elif old[cid] != new[cid]:
            kind = "changed"
            start = min(_span(old[cid])[0],
                        _span(new[cid])[0])
            end = max(_span(old[cid])[1],
                      _span(new[cid])[1])
        else:
            continue
        diff.append({"clip": cid, "kind": kind,
                     "start_f": start, "end_f": end})
    diff.sort(key=lambda d: (d["start_f"], str(d["clip"])))
    return diff


def weftcut_motif_scan(source):
    """فخاخ نقاء الإطار الموجودة في كود موتيف."""
    return [trap for trap in WEFTCUT_TRAPS
            if trap in (source or "")]


def _ease(p):
    p = min(1.0, max(0.0, p))
    return round(1.0 - (1.0 - p) ** 3, 6)


def weftcut_motif_frame(motif, frame):
    """موتيف واحد عند إطار واحد: دالة نقية في
    الإطار، بصمتها تعاد من الحالة نفسها."""
    start = int(motif.get("start_f", 0))
    dur = max(1, int(motif.get("dur_f", 1)))
    local = int(frame) - start
    progress = min(1.0, max(0.0, local / dur))
    params = motif.get("params") or {}
    kind = motif.get("kind")
    state = {"motif": motif.get("id"), "kind": kind,
             "frame": int(frame), "local_f": local,
             "progress": round(progress, 6),
             "visible": 0 <= local < dur}
    if kind == "countdown":
        total = int(params.get("from", 3))
        state["number"] = max(
            1, total - int(progress * total)) \
            if state["visible"] else None
        state["text"] = str(state["number"] or "")
    elif kind == "text_fx":
        text = str(params.get("text") or "")
        shown = int(_ease(progress) * len(text))
        state["text"] = text[:shown]
    else:                       # lower_third/headline/stamp
        slide = _ease(min(1.0, local / 15.0)) \
            if local >= 0 else 0.0
        fade = _ease(min(1.0, (dur - local) / 15.0)) \
            if local < dur else 0.0
        state["text"] = str(params.get("text") or "")
        state["x"] = round(-320 + 360 * slide, 3)
        state["opacity"] = round(min(slide, fade), 6)
    state["hash"] = _weftcut_hash(state)
    return state


def weftcut_playhead_stack(bundle, frame):
    """الطبقات النشطة عند إطار، الأعلى z أولًا."""
    active = [c for c in bundle.get("clips") or []
              if _span(c)[0] <= int(frame) < _span(c)[1]]
    active.sort(key=lambda c: (-int(c.get("z", 0)),
                               str(c.get("id"))))
    return [c.get("id") for c in active]


def weftcut_shot_cuts(bundle):
    """لقطات مكتشفة داخل امتداد مقطع A-roll حصرًا."""
    shots = (bundle.get("analysis") or {}).get("shots") or []
    spans = [_span(c) for c in bundle.get("clips") or []
             if c.get("track") == "a_roll"]
    return sorted(int(s) for s in shots
                  if any(a < int(s) < b for a, b in spans))


def weftcut_close_gaps(duration_f, pauses):
    """إزالة الصمت: مقاطع محفوظة والمدة الجديدة."""
    cuts = sorted((int(p["start_f"]), int(p["end_f"]))
                  for p in pauses or [])
    segments, cursor, shift = [], 0, 0
    for start, end in cuts:
        if start > cursor:
            segments.append({"old_start": cursor,
                             "old_end": start,
                             "new_start": cursor - shift})
        shift += max(0, end - max(start, cursor))
        cursor = max(cursor, end)
    if cursor < int(duration_f):
        segments.append({"old_start": cursor,
                         "old_end": int(duration_f),
                         "new_start": cursor - shift})
    return {"segments": segments,
            "new_duration_f": int(duration_f) - shift,
            "removed_f": shift}


def weftcut_map_frame(closed, frame):
    """إطار قديم إلى جديد بعد إزالة الصمت (أو None)."""
    for seg in closed["segments"]:
        if seg["old_start"] <= int(frame) < seg["old_end"]:
            return seg["new_start"] + int(frame) \
                - seg["old_start"]
    return None


def weftcut_png_bytes(bundle):
    """لوحة الخط الزمني: صفوف ومقاطع وألوان فرق."""
    from PIL import Image, ImageDraw
    timeline = weftcut_timeline(bundle)
    end = max(1, timeline["end_f"])
    diff = {d["clip"]: d["kind"] for d in weftcut_diff(
        bundle.get("before_clips"), bundle.get("clips"))}
    colours = {"changed": (250, 204, 21),
               "new": (34, 197, 94),
               "gone": (239, 68, 68),
               None: (96, 140, 200)}
    width, row_h = 960, 34
    kinds = [k for k in WEFTCUT_TRACKS
             if timeline["rows"][k]]
    height = 30 + row_h * max(1, len(kinds))
    img = Image.new("RGB", (width, height), (18, 20, 28))
    draw = ImageDraw.Draw(img)
    draw.text((10, 8), "weftcut %s end=%df"
              % (bundle.get("title"), end),
              fill=(240, 240, 245))

    def x(frame):
        return 110 + int((width - 130) * frame / end)
    for i, kind in enumerate(kinds):
        y = 30 + i * row_h
        draw.text((10, y + 8), kind, fill=(200, 205, 220))
        for clip in timeline["rows"][kind]:
            start, stop = _span(clip)
            colour = colours[diff.get(clip.get("id"))]
            draw.rounded_rectangle(
                [x(start), y + 4, max(x(start) + 3, x(stop)),
                 y + row_h - 6], radius=4, fill=colour)
            draw.text((x(start) + 4, y + 9),
                      str(clip.get("id"))[:14],
                      fill=(10, 10, 16))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def weftcut_outputs(bundle):
    """مشروع + لوحة + CSV خط زمني، بصمات معادة."""
    stem = bundle.get("stem") or "project"
    return {
        "project": {"file": stem + ".weft.json",
                    "hash": _weftcut_hash({
                        "clips": bundle.get("clips"),
                        "motifs": bundle.get("motifs"),
                        "fps": bundle.get("fps")})},
        "board": {"file": stem + "_board.png",
                  "hash": _weftcut_hash(
                      weftcut_png_bytes(bundle).hex())},
        "timeline": {"file": stem + "_timeline.csv",
                     "hash": _weftcut_hash(
                         weftcut_export_csv_text(bundle))}}


def weftcut_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    timeline = weftcut_timeline(bundle)
    body = {"title": title, "fps": bundle.get("fps"),
            "clips": len(bundle.get("clips") or []),
            "motifs": len(bundle.get("motifs") or []),
            "end_f": timeline["end_f"],
            "duration_s": timeline["duration_s"],
            "diff": weftcut_diff(bundle.get("before_clips"),
                                 bundle.get("clips")),
            "outputs": {k: v["file"] for k, v in
                        weftcut_outputs(bundle).items()}}
    body["compile_hash"] = _weftcut_hash(body)
    return body


def _weftcut_compile_bundle(b):
    return weftcut_compile(b.get("title"), b)


def weftcut_manifest_text(bundle):
    compiled = _weftcut_compile_bundle(bundle)
    outputs = weftcut_outputs(bundle)
    lines = ["weftcut %s" % compiled["title"],
             "fps %s clips %d motifs %d end %df %.3fs"
             % (compiled["fps"], compiled["clips"],
                compiled["motifs"], compiled["end_f"],
                compiled["duration_s"])]
    for entry in compiled["diff"]:
        lines.append("diff %s %s %d-%d"
                     % (entry["kind"], entry["clip"],
                        entry["start_f"], entry["end_f"]))
    for kind in ("project", "board", "timeline"):
        lines.append("%s %s %s" % (kind,
                                   outputs[kind]["file"],
                                   outputs[kind]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def weftcut_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def weftcut_export_csv_text(bundle):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["clip", "track", "start_f", "end_f",
                     "dur_f", "z", "diff"])
    diff = {d["clip"]: d["kind"] for d in weftcut_diff(
        bundle.get("before_clips"), bundle.get("clips"))}
    for clip in sorted(bundle.get("clips") or [],
                       key=lambda c: (_span(c)[0],
                                      str(c.get("id")))):
        start, end = _span(clip)
        writer.writerow([clip.get("id"), clip.get("track"),
                         start, end, clip.get("dur_f"),
                         clip.get("z", 0),
                         diff.get(clip.get("id"), "")])
    return buf.getvalue()


def _weftcut_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("weftcut-invalid-input", "error",
            "weftcut bundle must be a dict",
            "declare a weftcut bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("weftcut-board-undeclared", "error",
            "weftcut name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("weftcut-licence", "error",
            "licence %r is not contract-only "
            "(WeftCut/WeftCut, MIT as Pen documented "
            "2026-12-12; agent-driven local timeline; "
            "house pattern contract-only, host editor/"
            "agent/models/tool server outside, no code "
            "or text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied", "local")
    clips = d.get("clips") or []
    timeline = weftcut_timeline(d)
    if not isinstance(d.get("fps"), int) \
            or isinstance(d.get("fps"), bool) \
            or d["fps"] <= 0:
        add("weftcut-timeline", "error",
            "fps %r is not a positive integer"
            % d.get("fps"),
            "declare a positive integer fps", "timeline")
    for need in ("a_roll", "b_roll", "captions"):
        if not timeline["rows"][need]:
            add("weftcut-timeline", "error",
                "no %s row; A/B roll plus captions is "
                "the story layout" % need,
                "declare a_roll, b_roll and captions rows",
                "timeline")
    ids = [c.get("id") for c in clips]
    if len(set(ids)) != len(ids):
        add("weftcut-timeline", "error",
            "duplicate clip ids %r" % ids,
            "give every clip a unique id", "timeline")
    for clip in clips:
        if clip.get("track") not in WEFTCUT_TRACKS:
            add("weftcut-timeline", "error",
                "clip %r on unknown row %r"
                % (clip.get("id"), clip.get("track")),
                "use a declared timeline row", "timeline")
        for key in ("start_f", "dur_f"):
            if not isinstance(clip.get(key), int) \
                    or isinstance(clip.get(key), bool):
                add("weftcut-timeline", "error",
                    "clip %r %s %r is not a frame integer"
                    % (clip.get("id"), key, clip.get(key)),
                    "align clips to frame integers",
                    "timeline")
        if isinstance(clip.get("dur_f"), int) \
                and clip["dur_f"] <= 0:
            add("weftcut-timeline", "error",
                "clip %r has no duration" % clip.get("id"),
                "give every clip a duration", "timeline")
    for kind, row in timeline["rows"].items():
        for prev, nxt in zip(row, row[1:]):
            if _span(nxt)[0] < _span(prev)[1]:
                add("weftcut-timeline", "error",
                    "%s clips %r and %r overlap"
                    % (kind, prev.get("id"), nxt.get("id")),
                    "tile clips on a row without overlap",
                    "timeline")
    links = {}
    for clip in clips:
        if clip.get("link"):
            links.setdefault(clip["link"], []).append(clip)
    for link, pair in links.items():
        spans = {_span(c) for c in pair}
        if len(pair) != 2 or len(spans) != 1:
            add("weftcut-timeline", "error",
                "link %r pairs %d clips over %d spans; "
                "linked A/V trims as one"
                % (link, len(pair), len(spans)),
                "pair linked audio/video on one span",
                "timeline")
    session = d.get("session") or {}
    before = d.get("before_clips") or []
    checkpoint = _weftcut_hash(sorted(
        (dict(c) for c in before),
        key=lambda c: str(c.get("id"))))
    if session.get("checkpoint_hash") != checkpoint:
        add("weftcut-diff", "error",
            "checkpoint hash does not recompute from "
            "the before-timeline",
            "ship the recomputed checkpoint hash", "diff")
    if session.get("undo_hash") != checkpoint:
        add("weftcut-diff", "error",
            "undo does not restore the checkpoint",
            "restore the checkpoint hash on undo", "diff")
    ops = session.get("ops") or []
    if len(ops) < 3:
        add("weftcut-diff", "error",
            "agent session declares %d ops; a real "
            "session edits, it does not wave" % len(ops),
            "declare a real editing session", "diff")
    for op in ops:
        if op.get("op") not in WEFTCUT_OPS:
            add("weftcut-diff", "error",
                "unknown edit op %r" % op.get("op"),
                "use trim/move/split/add/remove/restyle",
                "diff")
    try:
        landed = weftcut_apply_ops(before, ops)
        shipped = sorted((dict(c) for c in clips),
                         key=lambda c: (str(c.get("track")),
                                        _span(c)[0],
                                        str(c.get("id"))))
        if landed != shipped:
            add("weftcut-diff", "error",
                "applying the session ops does not land "
                "on the shipped clips",
                "ship the clips the ops land on", "diff")
    except (ValueError, TypeError) as exc:
        add("weftcut-diff", "error",
            "session ops do not apply: %s" % exc,
            "declare ops that apply", "diff")
    diff = weftcut_diff(before, clips)
    if session.get("diff") != diff:
        add("weftcut-diff", "error",
            "declared diff %r, recomputed %r"
            % (session.get("diff"), diff),
            "ship the recomputed diff", "diff")
    if {x["kind"] for x in diff} != {"changed", "new",
                                     "gone"}:
        add("weftcut-diff", "error",
            "diff kinds %r; the audit marks changed, "
            "new and gone"
            % sorted({x["kind"] for x in diff}),
            "mark changed, new and gone ranges", "diff")
    motifs = {m.get("id"): m for m in d.get("motifs") or []}
    if len(motifs) < 2:
        add("weftcut-motif", "error",
            "%d motifs; code overlays are the point"
            % len(motifs),
            "declare at least two motifs", "motif")
    for motif in motifs.values():
        if motif.get("kind") not in WEFTCUT_MOTIFS:
            add("weftcut-motif", "error",
                "motif %r kind %r unknown"
                % (motif.get("id"), motif.get("kind")),
                "use a declared motif kind", "motif")
        if not (motif.get("params") or {}):
            add("weftcut-motif", "error",
                "motif %r declares no parameters; "
                "editable means parameterised"
                % motif.get("id"),
                "parameterise every motif", "motif")
        traps = weftcut_motif_scan(motif.get("source"))
        if traps:
            add("weftcut-motif", "error",
                "motif %r source uses %s; a motif is a "
                "pure function of frame"
                % (motif.get("id"), ", ".join(traps)),
                "drive motifs from the frame only", "motif")
    for clip in timeline["rows"]["motifs"]:
        if clip.get("motif") not in motifs:
            add("weftcut-motif", "error",
                "motif clip %r names unknown motif %r"
                % (clip.get("id"), clip.get("motif")),
                "name a declared motif", "motif")
    for sample in d.get("motif_samples") or []:
        motif = motifs.get(sample.get("motif"))
        if motif is None:
            add("weftcut-motif", "error",
                "sample names unknown motif %r"
                % sample.get("motif"),
                "sample declared motifs", "motif")
            continue
        frame = weftcut_motif_frame(motif,
                                    sample.get("frame"))
        again = weftcut_motif_frame(motif,
                                    sample.get("frame"))
        if frame["hash"] != again["hash"]:
            add("weftcut-motif", "error",
                "motif %r frame %s is not deterministic"
                % (motif.get("id"), sample.get("frame")),
                "make the motif deterministic", "motif")
        if sample.get("preview_hash") != frame["hash"] \
                or sample.get("export_hash") != frame["hash"]:
            add("weftcut-motif", "error",
                "motif %r frame %s differs between "
                "preview and export"
                % (motif.get("id"), sample.get("frame")),
                "preview and export must agree", "motif")
    if len(d.get("motif_samples") or []) < 3:
        add("weftcut-motif", "error",
            "fewer than 3 motif frame samples; scrub, "
            "preview and export must agree",
            "sample at least three motif frames", "motif")
    playhead = d.get("playhead") or {}
    stack = weftcut_playhead_stack(d,
                                   playhead.get("frame", 0))
    if playhead.get("stack") != stack:
        add("weftcut-playhead", "error",
            "declared stack %r, recomputed %r at frame %s"
            % (playhead.get("stack"), stack,
               playhead.get("frame")),
            "ship the recomputed playhead stack",
            "playhead")
    if len(stack) < 3:
        add("weftcut-playhead", "error",
            "playhead stack has %d layers; reordering "
            "needs layers" % len(stack),
            "stack at least three layers", "playhead")
    analysis = d.get("analysis") or {}
    cuts = weftcut_shot_cuts(d)
    if analysis.get("shot_cuts") != cuts:
        add("weftcut-analysis", "error",
            "declared shot cuts %r, detected shots "
            "inside the A roll give %r"
            % (analysis.get("shot_cuts"), cuts),
            "ship the recomputed shot cuts", "analysis")
    closed = weftcut_close_gaps(timeline["end_f"],
                                analysis.get("pauses"))
    if analysis.get("new_duration_f") != \
            closed["new_duration_f"]:
        add("weftcut-analysis", "error",
            "pause removal declares %s frames, closing "
            "the gaps gives %d"
            % (analysis.get("new_duration_f"),
               closed["new_duration_f"]),
            "ship the recomputed duration", "analysis")
    if analysis.get("removed_f") != closed["removed_f"]:
        add("weftcut-analysis", "error",
            "removed pause frames %r, recomputed %d"
            % (analysis.get("removed_f"),
               closed["removed_f"]),
            "ship the recomputed removed frames",
            "analysis")
    for probe in analysis.get("map_probes") or []:
        if weftcut_map_frame(closed, probe.get("old_f")) \
                != probe.get("new_f"):
            add("weftcut-analysis", "error",
                "frame %s maps to %r after pause "
                "removal, declared %r"
                % (probe.get("old_f"),
                   weftcut_map_frame(closed,
                                     probe.get("old_f")),
                   probe.get("new_f")),
                "ship the recomputed frame map", "analysis")
    tools = d.get("tools") or {}
    missing = [c for c in WEFTCUT_CATEGORIES
               if c not in (tools.get("categories") or [])]
    if missing:
        add("weftcut-tools", "error",
            "tool surface misses %s; the agent gets "
            "the whole editor" % ", ".join(missing),
            "cover every tool category", "tools")
    if tools.get("bind") != "127.0.0.1":
        add("weftcut-tools", "error",
            "tool server binds %r, not loopback"
            % tools.get("bind"),
            "bind the tool server to loopback", "tools")
    if tools.get("auth") != "bearer":
        add("weftcut-tools", "error",
            "tool server auth %r is not bearer"
            % tools.get("auth"),
            "use bearer auth", "tools")
    if tools.get("model_bundled"):
        add("weftcut-tools", "error",
            "a model is bundled; intelligence lives "
            "in the connected agent",
            "keep models outside", "tools")
    if tools.get("agent") not in ("external", "none"):
        add("weftcut-tools", "error",
            "agent %r is not external" % tools.get("agent"),
            "keep the agent external", "tools")
    export = d.get("export") or {}
    if export.get("format") not in WEFTCUT_FORMATS:
        add("weftcut-export", "error",
            "export format %r unknown" % export.get("format"),
            "use a declared export format", "export")
    if export.get("frames") != timeline["end_f"]:
        add("weftcut-export", "error",
            "export declares %s frames, timeline ends "
            "at %d" % (export.get("frames"),
                       timeline["end_f"]),
            "export every timeline frame", "export")
    if (export.get("width"), export.get("height"),
            export.get("fps")) != (d.get("width"),
                                   d.get("height"),
                                   d.get("fps")):
        add("weftcut-export", "error",
            "export size/fps differ from project",
            "export at the project size/fps", "export")
    try:
        outputs = weftcut_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("weftcut-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "export")
        outputs = {}
    declared = d.get("outputs") or {}
    for kind in ("project", "board", "timeline"):
        got = declared.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("weftcut-export", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write project + board + timeline",
                "export")
        elif got.get("hash") != want.get("hash"):
            add("weftcut-export", "error",
                "%s hash does not recompute from the "
                "real bytes" % kind,
                "ship the recomputed output hashes",
                "export")
    if d.get("renderer") not in WEFTCUT_LOCAL:
        add("weftcut-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "render locally", "local")
    if d.get("transcription") not in ("local", "none"):
        add("weftcut-local", "error",
            "transcription %r is not a local engine"
            % d.get("transcription"),
            "transcribe locally or not at all", "local")
    elif d.get("transcription") == "none":
        add("weftcut-no-transcription", "warning",
            "no local transcription engine declared; "
            "the captions path is untested",
            "declare a local transcription engine or "
            "accept the caption-free bundle", "local")
    for key in ("account", "telemetry", "api_key"):
        if d.get(key):
            add("weftcut-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry and api key",
                "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _weftcut_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("weftcut-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold",
            "ship")
        compiled = None
    if compiled is not None:
        facts = {"clips": compiled["clips"],
                 "motifs": compiled["motifs"],
                 "end_f": compiled["end_f"],
                 "diff": len(compiled["diff"]),
                 "compile_hash": compiled["compile_hash"],
                 "weftcut_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("weftcut-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["weftcut_ready"] = False
        if complete:
            if rendered != compiled:
                add("weftcut-rendered-mismatch", "error",
                    "rendered weftcut compile differs "
                    "from weftcut_compile output",
                    "ship weftcut_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in WEFTCUT_STATUSES:
        add("weftcut-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("weftcut-output-failed", "error",
            "weftcut marked failed",
            "recompile the timeline; do not ship", "ship")
    return findings, complete, verified, facts


def _weftcut_evaluate(d):
    raw, complete, verified, facts = \
        _weftcut_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "weftcut-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "weftcut-accept-unknown-code",
                 "severity": "error",
                 "message": "accepted unknown code %r"
                            % (entry.get("code"),),
                 "hint": "waive only findings that exist",
                 "guarantee": "accepted"})
            continue
        waived.add(entry["code"])
    final = extra + [f for f in raw
                     if f["code"] not in waived]
    return final, sorted(waived), complete, verified, facts


def _weftcut_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("weftcut bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "fps",
            "width", "height", "before_clips", "clips",
            "motifs", "session", "motif_samples",
            "playhead", "analysis", "tools", "export",
            "renderer", "transcription", "account",
            "telemetry", "api_key", "outputs",
            "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def weftcut_plan(d):
    """تخطّط بوابة weftcut: board/licence/title/
    stem/fps/clips/motifs/session/analysis/tools/
    export/renderer + rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("weftcut", _weftcut_normalise,
                      _weftcut_evaluate, d)


weftcut_check = _gate_check_fn(
    "weftcut", "a", _weftcut_evaluate,
    "weftcut_coverage",
    doc="تتحقق من قاموس :func:`weftcut_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


weftcut_report = _gate_report_fn(
    "weftcut", weftcut_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def weftcut_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    weftcut الخاصة (الكود ثم الشدة بين قوسين)."""
    result = weftcut_check(plan)
    lines = ["weftcut: %d error(s), %d warning(s), "
             "weftcut_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["weftcut_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def weftcut_coverage():
    """ضمانات weftcut التسع، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (صفوف A/B-roll وترجمات وعناوين
    وموتيفات وموسيقى وصوت ومقاطع محاذاة بالإطار
    بلا تداخل على صف وأزواج صوت/فيديو مرتبطة
    بامتداد واحد، جلسة وكيل تبدأ من نقطة تفتيش
    وعملياتها تطبّق فعلًا على ما قبل الخط وتهبط
    على المقاطع المشحونة ونطاقات فرق
    changed/new/gone تعاد والتراجع يستعيد بصمة
    نقطة التفتيش، تراكبات كود دالة نقية في
    الإطار بمعاملات معلنة وبلا ساعة حائط ولا
    عشوائية ولا مؤقتات ولا مراجع بعيدة والإطار
    نفسه بالبصمة نفسها في المعاينة والتصدير،
    مكدس رأس التشغيل يسرد كل طبقة نشطة عند
    الإطار الأعلى أولًا معادًا من الامتدادات
    وترتيب z، قصّات لقطات تهبط على تغيرات
    مكتشفة داخل A-roll وإزالة الصمت تغلق
    الفجوات والمدة وخريطة الإطار الجديدتان
    تعادان، سطح أدوات يغطي الخط الزمني والحركة
    والترجمات والصوت والتحليل والموتيف والتاريخ
    والمراجعة والتصدير بربط حلقة محلية ومصادقة
    bearer وبلا نموذج مدمج والوكيل خارجًا،
    تصدير محلي بحجم المشروع وfps وعدد إطارات
    يساوي نهاية الخط وبصمات مشروع ولوحة وCSV
    تعاد من البايتات الحقيقية، تحرير وتحليل
    وتصدير محلية ونسخ بمحرك محلي أو لا شيء وبلا
    حساب ولا قياس ولا أصل بعيد)؛ محرر المضيف
    ووكيله ونماذجه وخادم أدواته
    (WeftCut/WeftCut، MIT كما دوّنها القلم، عقد
    فقط) تبقى خارجًا."""
    return _gate_coverage(WEFTCUT_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in WEFTCUT_GUARANTEES])


def _handler(payload):
    """حكم film.weftcut على حزمة معلنة.

    بحمولة فيها title وclips بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("weftcut needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("clips") is None:
            raise ValueError(
                "weftcut needs rendered, or title+clips")
        bundle["rendered"] = _weftcut_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = weftcut_report(weftcut_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة خط زمني محلي يقوده وكيل خارجي: صفوف A/B-roll وترجمات وعناوين وموتيفات وموسيقى وصوت ومقاطع محاذاة بالإطار بلا تداخل على صف وأزواج صوت وفيديو مرتبطة تشارك امتدادًا واحدًا، وجلسة وكيل تبدأ من نقطة تفتيش وعملياتها تطبّق فعلًا على ما قبل الخط الزمني وتهبط على المقاطع المشحونة ونطاقات فرق changed/new/gone تعاد الحساب والتراجع يستعيد بصمة نقطة التفتيش، وتراكبات كود دالة نقية في الإطار بمعاملات معلنة وبلا ساعة حائط ولا عشوائية ولا مؤقتات ولا مراجع بعيدة والإطار نفسه بالبصمة نفسها في المعاينة والتصدير، ومكدس رأس تشغيل يسرد كل طبقة نشطة عند الإطار الأعلى أولًا معادًا من الامتدادات وترتيب z، وقصّات لقطات تهبط على تغيرات مكتشفة داخل A-roll وإزالة الصمت تغلق الفجوات والمدة وخريطة الإطار الجديدتان تعادان، وسطح أدوات يغطي الخط الزمني والحركة والترجمات والصوت والتحليل والموتيف والتاريخ والمراجعة والتصدير بربط حلقة محلية ومصادقة bearer وبلا نموذج مدمج والوكيل يبقى خارجًا، وتصدير محلي بحجم المشروع وfps وعدد إطارات يساوي نهاية الخط وبصمات مشروع ولوحة وCSV تعاد من البايتات الحقيقية، وتحرير وتحليل وتصدير محلية ونسخ بمحرك محلي أو لا شيء وبلا حساب ولا قياس عن بُعد ولا أصل بعيد، والتجميع يُشحن حرفيًا مبصومًا ولوحة خط زمني PNG وبيان وتصدير JSON وCSV قبل الشحن (weftcut timeline diff motif playhead analysis tools export local ship agent checkpoint undo captions)',
        'board{name}, licence, title, stem, fps, width, height, before_clips, clips, motifs, session, motif_samples, playhead, analysis, tools, export, renderer, transcription, account, telemetry, api_key, outputs, compile_hash, rendered? | title+clips, accepted?'),
}


def weftcut_demo_bundle():
    before = [
        {"id": "a1", "track": "a_roll", "start_f": 0,
         "dur_f": 360, "z": 1, "link": "pair-a1"},
        {"id": "a1a", "track": "audio", "start_f": 0,
         "dur_f": 360, "z": 0, "link": "pair-a1"},
        {"id": "b1", "track": "b_roll", "start_f": 60,
         "dur_f": 120, "z": 2},
        {"id": "c1", "track": "captions", "start_f": 0,
         "dur_f": 120, "z": 5, "text": "harbour opens"},
        {"id": "c2", "track": "captions", "start_f": 120,
         "dur_f": 120, "z": 5, "text": "boats come home"},
        {"id": "c3", "track": "captions", "start_f": 240,
         "dur_f": 120, "z": 5, "text": "lights on water"},
        {"id": "t1", "track": "titles", "start_f": 0,
         "dur_f": 90, "z": 6, "text": "Harbour",
         "style": "plain"},
        {"id": "m1", "track": "motifs", "start_f": 90,
         "dur_f": 120, "z": 7, "motif": "lower"},
        {"id": "m2", "track": "motifs", "start_f": 270,
         "dur_f": 90, "z": 7, "motif": "count"},
        {"id": "mu1", "track": "music", "start_f": 0,
         "dur_f": 360, "z": 0},
        {"id": "t-old", "track": "titles", "start_f": 300,
         "dur_f": 60, "z": 6, "text": "old closing",
         "style": "plain"},
    ]
    ops = [
        {"op": "trim", "clip": "b1", "dur_f": 90},
        {"op": "restyle", "clip": "t1",
         "text": "Harbour at dusk", "style": "serif-gold"},
        {"op": "remove", "clip": "t-old"},
        {"op": "add", "clip": {
            "id": "t2", "track": "titles", "start_f": 300,
            "dur_f": 60, "z": 6, "text": "fin",
            "style": "serif-gold"}},
    ]
    clips = weftcut_apply_ops(before, ops)
    motifs = [
        {"id": "lower", "kind": "lower_third",
         "start_f": 90, "dur_f": 120,
         "params": {"text": "the harbour keeper",
                    "accent": "#c9a227"},
         "source": "draw(frame){ x=ease(frame/15) }"},
        {"id": "count", "kind": "countdown",
         "start_f": 270, "dur_f": 90,
         "params": {"from": 3},
         "source": "draw(frame){ n=3-floor(frame/30) }"},
    ]
    checkpoint = _weftcut_hash(sorted(
        (dict(c) for c in before),
        key=lambda c: str(c.get("id"))))
    bundle = {
        "board": {"name": "weftcut-harbour-demo"},
        "licence": "contract-only",
        "title": "weftcut-harbour-demo",
        "stem": "weft/harbour-cut",
        "fps": 30, "width": 1920, "height": 1080,
        "before_clips": before, "clips": clips,
        "motifs": motifs,
        "session": {"checkpoint_hash": checkpoint,
                    "undo_hash": checkpoint, "ops": ops,
                    "diff": weftcut_diff(before, clips)},
        "motif_samples": [
            {"motif": m["id"], "frame": f,
             "preview_hash":
                 weftcut_motif_frame(m, f)["hash"],
             "export_hash":
                 weftcut_motif_frame(m, f)["hash"]}
            for m, f in ((motifs[0], 100), (motifs[0], 150),
                         (motifs[1], 285))],
        "playhead": {"frame": 100},
        "analysis": {"shots": [90, 180, 270],
                     "pauses": [{"start_f": 200,
                                 "end_f": 230}]},
        "tools": {"bind": "127.0.0.1", "auth": "bearer",
                  "categories": list(WEFTCUT_CATEGORIES),
                  "model_bundled": False,
                  "agent": "external"},
        "export": {"format": "h264", "width": 1920,
                   "height": 1080, "fps": 30, "frames": 360},
        "renderer": "weftcut-local",
        "transcription": "local",
        "account": None, "telemetry": None,
        "api_key": None}
    bundle["playhead"]["stack"] = weftcut_playhead_stack(
        bundle, 100)
    closed = weftcut_close_gaps(360,
                                bundle["analysis"]["pauses"])
    bundle["analysis"]["shot_cuts"] = weftcut_shot_cuts(bundle)
    bundle["analysis"]["new_duration_f"] = \
        closed["new_duration_f"]
    bundle["analysis"]["removed_f"] = closed["removed_f"]
    bundle["analysis"]["map_probes"] = [
        {"old_f": f, "new_f": weftcut_map_frame(closed, f)}
        for f in (100, 240, 359)]
    bundle["outputs"] = weftcut_outputs(bundle)
    compiled = _weftcut_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
