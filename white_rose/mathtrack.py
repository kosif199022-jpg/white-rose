"""بوابة الخط الزمني لدرس الرياضيات (film.mathtrack).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``mathtrack`` في القلم الحي (run172): عقد
خط زمني متعدد المسارات لدرس رياضيات — مسارات
وسائط وLaTeX ورسم بياني وأشكال وصوت وتعليقات،
مقاطع لا تتداخل على مسار واحد وتبقى داخل المدة،
LaTeX متوازن الأقواس وعلامات الدولار، ودالة
f(x) تُعايَن بمقيّم مقيّد القائمة البيضاء فيُحسب
مدى y ونقاط التفرد، وتعديلات سرعة صادقة (مدة
المصدر = مدة الخط × السرعة) مع تحذير غياب حفظ
النغمة، ومجسّات {t_s, expect_clip} تُتحقق ضد
مجموعة المقاطع النشطة المحسوبة، وتغطية تعليقات
مقاسة. نموذج AniMathIO/AniMathIO مدروس منها
(MIT per listing، 13 نجمة كما دوّن القلم؛ محرر
سطح مكتب لفيديوهات رسوم الرياضيات: وسائط وLaTeX
قابل للتحرير ورسوم وأشكال على خط زمني متعدد
المسارات وتعديل سرعة المقاطع مع حفظ النغمة؛
عقد فقط، المضيف خارجًا) — لا مضيف ولا كود ولا
نص مضمّن، ولا يُدّعى أن تصيير المضيف أو كتابة
ملفاته شُغّلا.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث mathtrack وanimath في white_rose لم
يجد شيئًا): ``film.boardtable`` جدول لقطات
ستوري بورد، و``film.frameeval`` إطارات مفتاحية
للطبقات، و``film.isostory`` قصة مخطط أيزومتري؛
لا شيء قبلها جمع مسارات درس رياضيات وLaTeX
متوازنًا ومعاينة f(x) وصدق سرعة/نغمة ومجسّات
مقطع نشط في بوابة واحدة.

- :func:`mathtrack_compile` تجميع العقد.
- :func:`mathtrack_at` حالة الخط عند زمن.
- :func:`mathtrack_export_json_text` تصدير JSON.
- :func:`mathtrack_export_csv_text` تصدير CSV.
- :func:`mathtrack_png_bytes` ورقة مسارات PNG.
- :func:`mathtrack_svg_text` ممرات SVG.
- :func:`mathtrack_chapters_text` فصول المقاطع.
- :func:`mathtrack_manifest_text` بيان الدرس.
- البوابة ``mathtrack_plan/check/report/text/
  coverage`` تحكم على الحزمة {board, licence,
  title, tracks, clips, duration_s, fps, probes,
  captions, rendered, status, accepted} بسبع
  ضمانات. الإعفاءات بكود دقيق + سبب.

حد صريح: مضيف AniMathIO (MIT per listing، عقد
فقط) وتصييره وكتابة ملفات المضيف يبقون خارجًا؛
البوابة تجمّع وتقيّم وتحكم هنا محليًا.
"""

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

CAPABILITY = "film.mathtrack"

MATHTRACK_GUARANTEES = (
    ("declared", "board named and licence contract-only "
     "(AniMathIO/AniMathIO, MIT per listing, 13 stars; "
     "desktop editor for math animation videos: media, "
     "editable LaTeX, graphs and shapes on a multi-track "
     "timeline, clip speed edits maintaining pitch; "
     "house pattern contract-only, host outside, no "
     "code or text copied, and a claimed non-contract "
     "licence blocks)"),
    ("tracks", "tracks are declared with known kinds "
     "(media/latex/graph/shape/audio/caption); clips "
     "bind to declared tracks of their own kind, never "
     "overlap on one track, and stay inside the "
     "duration; duplicate ids block, empty tracks and "
     "unlabelled rows warn"),
    ("latex", "LaTeX clips carry a non-empty expression "
     "with balanced braces and dollar delimiters "
     "(escaped braces and dollars do not count); "
     "unbalanced markup blocks"),
    ("graph", "graph clips declare f(x) over a real "
     "domain x_min<x_max; the function is sampled at "
     "41 points with a whitelisted evaluator (numbers, "
     "x, pi/e, arithmetic, sin/cos/tan/sqrt/exp/log/"
     "abs), the y-range is computed, unparseable or "
     "everywhere-singular functions block and sampled "
     "singularities warn"),
    ("speed", "clip speed edits are honest: declared "
     "source duration matches timeline duration times "
     "speed within 2% or it blocks, and a speed other "
     "than 1 without pitch preservation warns"),
    ("probes", "probes {t_s, expect_clip} are verified "
     "against the computed active-clip set; the state "
     "at any time (active clips, progress, LaTeX reveal "
     "fraction, graph point reached) is deterministic "
     "and hashed, out-of-range refused"),
    ("totals", "totals are measured: tracks, clips by "
     "kind, coverage, graph samples and y-ranges, "
     "caption coverage and reading speed (under half "
     "blocks, over 4 words/s warns); report, sheet, "
     "SVG, chapters, manifest and export JSON/CSV are "
     "compiled deterministically and hashed"),
)
MATHTRACK_STATUSES = ("completed", "failed")
MATHTRACK_MAX_ITEMS = 65536
MATHTRACK_TRACK_KINDS = ("media", "latex", "graph",
                         "shape", "audio", "caption")
MATHTRACK_CLIP_KINDS = MATHTRACK_TRACK_KINDS
MATHTRACK_GRAPH_SAMPLES = 41


def _mathtrack_num(value, what):
    if isinstance(value, bool) or value is None:
        raise ValueError("mathtrack %s must be a number"
                         % what)
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValueError("mathtrack %s must be a number"
                         % what)
    if out != out or out in (float("inf"),
                             float("-inf")):
        raise ValueError("mathtrack %s must be finite"
                         % what)
    return out


def _mathtrack_eval(expr, x):
    """Evaluate f(x) through a whitelisted AST walk:
    numeric literals, x, pi/e, + - * / ** %, unary
    sign, and one-argument sin/cos/tan/sqrt/exp/log/
    abs calls. Anything else is refused; arithmetic
    faults propagate for the sampler to record."""
    import ast as _ast
    import math as _math
    tree = _ast.parse(str(expr), mode="eval")
    funcs = {"sin": _math.sin, "cos": _math.cos,
             "tan": _math.tan, "sqrt": _math.sqrt,
             "exp": _math.exp, "log": _math.log,
             "abs": abs}
    names = {"x": x, "pi": _math.pi, "e": _math.e}
    ops = {_ast.Add: lambda a, b: a + b,
           _ast.Sub: lambda a, b: a - b,
           _ast.Mult: lambda a, b: a * b,
           _ast.Div: lambda a, b: a / b,
           _ast.Pow: lambda a, b: a ** b,
           _ast.Mod: lambda a, b: a % b}

    def walk(node):
        if isinstance(node, _ast.Expression):
            return walk(node.body)
        if isinstance(node, _ast.Constant) \
                and isinstance(node.value, (int, float)) \
                and not isinstance(node.value, bool):
            return float(node.value)
        if isinstance(node, _ast.Name) \
                and node.id in names:
            return names[node.id]
        if isinstance(node, _ast.UnaryOp) and isinstance(
                node.op, (_ast.UAdd, _ast.USub)):
            value = walk(node.operand)
            return value if isinstance(node.op, _ast.UAdd) \
                else -value
        if isinstance(node, _ast.BinOp) \
                and type(node.op) in ops:
            return ops[type(node.op)](walk(node.left),
                                      walk(node.right))
        if isinstance(node, _ast.Call) \
                and isinstance(node.func, _ast.Name) \
                and node.func.id in funcs \
                and len(node.args) == 1 \
                and not node.keywords:
            return funcs[node.func.id](walk(node.args[0]))
        raise ValueError("mathtrack graph expression "
                         "not allowed: %s"
                         % type(node).__name__)
    out = walk(tree)
    if isinstance(out, complex) or out != out \
            or out in (float("inf"), float("-inf")):
        raise ArithmeticError("non-finite graph value")
    return float(out)


def _mathtrack_graph(expr, x_min, x_max):
    """Sample f(x) across [x_min, x_max] at 41 points;
    singular samples become None and are counted, and
    the y-range over the finite samples is measured."""
    points, singular = [], 0
    for i in range(MATHTRACK_GRAPH_SAMPLES):
        x = x_min + (x_max - x_min) * i \
            / (MATHTRACK_GRAPH_SAMPLES - 1)
        try:
            y = _mathtrack_eval(expr, x)
        except (ValueError, ArithmeticError,
                OverflowError):
            y = None
            singular += 1
        points.append([round(x, 6),
                       None if y is None
                       else round(y, 6)])
    ys = [p[1] for p in points if p[1] is not None]
    return {"points": points, "singular": singular,
            "y_min": round(min(ys), 6) if ys else None,
            "y_max": round(max(ys), 6) if ys else None}


def _mathtrack_latex_ok(expr):
    depth = 0
    dollars = 0
    prev = ""
    for ch in expr:
        if prev != "\\":
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth < 0:
                    return False
            elif ch == "$":
                dollars += 1
        prev = ch
    return depth == 0 and dollars % 2 == 0


def _mathtrack_state(clips, t_s):
    """Computed timeline state at t_s: the active
    clips with progress, the LaTeX reveal fraction and
    the graph point the playhead has reached; hashed,
    deterministic."""
    import hashlib as _hashlib
    import json as _json
    active = []
    for row in sorted(clips, key=lambda r: (r["start_s"],
                                            r["id"])):
        if row["start_s"] <= t_s < row["end_s"] or (
                t_s == row["end_s"] and row["end_s"] > 0
                and not any(c["start_s"] == t_s
                            for c in clips)):
            span = max(row["end_s"] - row["start_s"], 1e-9)
            progress = round(min(max(
                (t_s - row["start_s"]) / span, 0.0), 1.0), 6)
            entry = {"id": row["id"], "track": row["track"],
                     "kind": row["kind"],
                     "progress": progress}
            if row["kind"] == "latex":
                entry["revealed_chars"] = int(
                    progress * len(row["expression"]))
            if row["kind"] == "graph" \
                    and row["graph"]["points"]:
                x = row["x_min"] + progress * (
                    row["x_max"] - row["x_min"])
                try:
                    y = round(_mathtrack_eval(
                        row["expression"], x), 6)
                except (ValueError, ArithmeticError,
                        OverflowError):
                    y = None
                entry["point"] = [round(x, 6), y]
            active.append(entry)
    state = {"t_s": round(t_s, 6), "active": active,
             "active_ids": [a["id"] for a in active]}
    state["sha256"] = _hashlib.sha256(_json.dumps(
        state, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return state


def mathtrack_compile(title, tracks, clips, duration_s,
                      fps=30, probes=None, captions=None):
    """Compile a multi-track math-lesson timeline
    contract: media/LaTeX/graph/shape/audio/caption
    tracks, clips that never overlap on one track,
    balanced LaTeX, graph f(x) sampled by a
    whitelisted evaluator with computed y-range and
    singularities, honest clip-speed/pitch edits,
    probes and caption coverage. Distinct from
    frameeval (layer keyframes) and boardtable (shot
    table): this compiles the math editor's own
    timeline."""
    import hashlib as _hashlib
    import json as _json
    if not str(title or "").strip():
        raise ValueError("mathtrack title required")
    duration = _mathtrack_num(duration_s, "duration_s")
    if duration <= 0:
        raise ValueError("mathtrack duration_s must be > 0")
    fps = _mathtrack_num(fps, "fps")
    for name, value in (("tracks", tracks),
                        ("clips", clips),
                        ("probes", probes),
                        ("captions", captions)):
        if value is not None and (
                not isinstance(value, (list, tuple))
                or len(value) > MATHTRACK_MAX_ITEMS):
            raise ValueError("mathtrack %s must be a list"
                             % name)
    bad_format = [] if fps in (24, 25, 30, 60) else ["fps"]
    track_rows, bad_tracks = [], []
    for item in tracks or []:
        if not isinstance(item, dict):
            raise ValueError("mathtrack track must be a dict")
        tid = str(item.get("id") or "")
        kind = str(item.get("kind") or "").strip().lower()
        if not tid or kind not in MATHTRACK_TRACK_KINDS:
            bad_tracks.append(tid or "?")
        track_rows.append({
            "id": tid,
            "label": str(item.get("label") or ""),
            "kind": kind})
    track_set = {r["id"] for r in track_rows if r["id"]}
    clip_rows, bad_clips, outside = [], [], []
    unknown_ref, kind_mismatch = [], []
    latex_bad, graph_bad, graph_singular = [], [], []
    speed_bad, pitch_warn = [], []
    track_kind = {r["id"]: r["kind"] for r in track_rows}
    for item in clips or []:
        if not isinstance(item, dict):
            raise ValueError("mathtrack clip must be a dict")
        cid = str(item.get("id") or "")
        track = str(item.get("track") or "")
        kind = str(item.get("kind") or "").strip().lower()
        start = round(_mathtrack_num(item.get("start_s"),
                                     "start_s"), 6)
        end = round(_mathtrack_num(item.get("end_s"),
                                   "end_s"), 6)
        expr = str(item.get("expression") or "").strip()
        speed = round(_mathtrack_num(item.get("speed", 1),
                                     "speed"), 6)
        source = item.get("source_duration_s")
        source = None if source is None else round(
            _mathtrack_num(source, "source_duration_s"), 6)
        x_min = round(_mathtrack_num(item.get("x_min", -1),
                                     "x_min"), 6)
        x_max = round(_mathtrack_num(item.get("x_max", 1),
                                     "x_max"), 6)
        if not cid or kind not in MATHTRACK_CLIP_KINDS \
                or end <= start or speed <= 0:
            bad_clips.append(cid or "?")
        if start < 0 or end > duration:
            outside.append(cid or "?")
        if track not in track_set:
            unknown_ref.append(cid or "?")
        elif track_kind.get(track) != kind:
            kind_mismatch.append(cid or "?")
        if kind == "latex" and (not expr
                                or not _mathtrack_latex_ok(expr)):
            latex_bad.append(cid or "?")
        graph = {"points": [], "singular": 0,
                 "y_min": None, "y_max": None}
        if kind == "graph":
            if not expr or x_max <= x_min:
                graph_bad.append(cid or "?")
            else:
                graph = _mathtrack_graph(expr, x_min, x_max)
                if graph["y_min"] is None:
                    graph_bad.append(cid or "?")
                elif graph["singular"]:
                    graph_singular.append(
                        "%s:%d" % (cid, graph["singular"]))
        if source is not None and end > start:
            want = (end - start) * speed
            if abs(source - want) > 0.02 * max(want, 1e-9):
                speed_bad.append(cid or "?")
        if speed != 1 and not item.get("pitch_preserve"):
            pitch_warn.append(cid or "?")
        clip_rows.append({
            "id": cid,
            "label": str(item.get("label") or ""),
            "track": track, "kind": kind,
            "start_s": start, "end_s": end,
            "expression": expr, "speed": speed,
            "source_duration_s": source,
            "pitch_preserve": bool(
                item.get("pitch_preserve")),
            "x_min": x_min, "x_max": x_max,
            "graph": graph})
    overlaps = []
    by_track = {}
    for row in clip_rows:
        by_track.setdefault(row["track"], []).append(row)
    for track, rows in sorted(by_track.items()):
        ordered = sorted(rows, key=lambda r: r["start_s"])
        for a, b in zip(ordered, ordered[1:]):
            if b["start_s"] < a["end_s"]:
                overlaps.append("%s:%s/%s"
                                % (track, a["id"], b["id"]))

    def _dups(values):
        seen = {}
        for value in values:
            if value:
                seen[value] = seen.get(value, 0) + 1
        return sorted(k for k, v in seen.items() if v > 1)

    duplicate_tracks = _dups([r["id"] for r in track_rows])
    duplicate_clips = _dups([r["id"] for r in clip_rows])
    empty_tracks = sorted(
        r["id"] for r in track_rows
        if r["id"] and not by_track.get(r["id"]))
    probe_rows, probe_mismatches = [], []
    probe_unknown, probe_outside = [], []
    clip_set = {r["id"] for r in clip_rows if r["id"]}
    for probe in probes or []:
        if not isinstance(probe, dict):
            raise ValueError("mathtrack probe must be a dict")
        t_s = round(_mathtrack_num(probe.get("t_s"),
                                   "probe t_s"), 6)
        expect = str(probe.get("expect_clip") or "")
        row = {"t_s": t_s, "expect_clip": expect,
               "passed": False, "active_ids": []}
        if expect not in clip_set:
            probe_unknown.append(expect or "?")
        elif t_s < 0 or t_s > duration:
            probe_outside.append("%s@%s" % (expect, t_s))
        else:
            state = _mathtrack_state(clip_rows, t_s)
            row["active_ids"] = state["active_ids"]
            row["passed"] = expect in state["active_ids"]
            if not row["passed"]:
                probe_mismatches.append(
                    "%s@%s" % (expect, t_s))
        probe_rows.append(row)
    caption_rows, cspans, fast_captions = [], [], []
    timeline_outside = []
    for scene in captions or []:
        if not isinstance(scene, dict):
            raise ValueError("caption must be a dict")
        start = _mathtrack_num(scene.get("start_s"),
                               "caption start_s")
        end = _mathtrack_num(scene.get("end_s"),
                             "caption end_s")
        if end <= start:
            raise ValueError("caption needs start < end")
        text = str(scene.get("text") or "")
        caption_rows.append({"start_s": round(start, 6),
                             "end_s": round(end, 6),
                             "text": text})
        cspans.append((max(start, 0.0),
                       min(end, duration)))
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

    covered = _union([(r["start_s"], r["end_s"])
                      for r in clip_rows])
    out = {
        "title": str(title),
        "duration_s": round(duration, 6), "fps": fps,
        "frames": int(round(duration * fps)),
        "tracks": track_rows, "clips": clip_rows,
        "probes": probe_rows, "captions": caption_rows,
        "stats": {
            "tracks": len(track_rows),
            "clips": len(clip_rows),
            "kind_mix": {k: sum(
                1 for r in clip_rows if r["kind"] == k)
                for k in MATHTRACK_CLIP_KINDS},
            "coverage": round(covered / duration, 6),
            "overlaps": overlaps,
            "graph_clips": sum(1 for r in clip_rows
                               if r["kind"] == "graph"),
            "graph_samples": sum(
                len(r["graph"]["points"])
                for r in clip_rows),
            "bad_format": bad_format,
            "bad_tracks": sorted(set(bad_tracks)),
            "bad_clips": sorted(set(bad_clips)),
            "outside": sorted(set(outside)),
            "unknown_ref": sorted(set(unknown_ref)),
            "kind_mismatch": sorted(set(kind_mismatch)),
            "latex_bad": sorted(set(latex_bad)),
            "graph_bad": sorted(set(graph_bad)),
            "graph_singular": graph_singular,
            "speed_bad": sorted(set(speed_bad)),
            "pitch_warn": pitch_warn,
            "duplicate_tracks": duplicate_tracks,
            "duplicate_clips": duplicate_clips,
            "empty_tracks": empty_tracks,
            "unlabelled": [r["id"] for r in track_rows
                           + clip_rows if not r["label"]],
            "probe_mismatches": probe_mismatches,
            "probe_unknown": sorted(set(probe_unknown)),
            "probe_outside": probe_outside,
            "timeline_outside": sorted(
                set(timeline_outside)),
            "caption_coverage": round(
                _union(cspans) / duration, 6),
            "fast_captions": fast_captions,
            "no_tracks": not track_rows,
            "no_clips": not clip_rows,
            "ship_ready": bool(
                track_rows and clip_rows and not bad_format
                and not bad_tracks and not bad_clips
                and not outside and not unknown_ref
                and not kind_mismatch and not latex_bad
                and not graph_bad and not speed_bad
                and not overlaps and not duplicate_tracks
                and not duplicate_clips
                and not probe_mismatches
                and not probe_unknown and not probe_outside
                and not timeline_outside)}}
    out["sha256"] = _hashlib.sha256(_json.dumps(
        out, sort_keys=True,
        separators=(",", ":")).encode()).hexdigest()
    return out


def mathtrack_at(title, tracks, clips, duration_s, t_s,
                 **kwargs):
    """Deterministic timeline state at t_s (active
    clips, progress, LaTeX reveal, graph point),
    hashed; out-of-range refused."""
    req = mathtrack_compile(title, tracks, clips,
                            duration_s, **kwargs)
    t_s = _mathtrack_num(t_s, "t_s")
    if t_s < 0 or t_s > req["duration_s"]:
        raise ValueError("mathtrack t_s outside duration")
    return _mathtrack_state(req["clips"], t_s)


def mathtrack_export_json_text(title, tracks, clips,
                               duration_s, **kwargs):
    """The compiled timeline as deterministic JSON
    text."""
    import json as _json
    req = mathtrack_compile(title, tracks, clips,
                            duration_s, **kwargs)
    return _json.dumps(req, sort_keys=True, indent=2) + "\n"


def mathtrack_export_csv_text(title, tracks, clips,
                              duration_s, **kwargs):
    """One CSV row per clip with its computed graph
    range."""
    req = mathtrack_compile(title, tracks, clips,
                            duration_s, **kwargs)
    lines = ["id,track,kind,start_s,end_s,speed,"
             "expression,y_min,y_max,singular"]
    for r in req["clips"]:
        lines.append("%s,%s,%s,%.3f,%.3f,%s,%s,%s,%s,%d" % (
            r["id"], r["track"], r["kind"], r["start_s"],
            r["end_s"], r["speed"],
            r["expression"].replace(",", ";"),
            r["graph"]["y_min"], r["graph"]["y_max"],
            r["graph"]["singular"]))
    return "\n".join(lines) + "\n"


def mathtrack_chapters_text(title, tracks, clips,
                            duration_s, **kwargs):
    """Chapter lines at each clip start, in time
    order."""
    req = mathtrack_compile(title, tracks, clips,
                            duration_s, **kwargs)
    lines = []
    for r in sorted(req["clips"],
                    key=lambda c: (c["start_s"], c["id"])):
        lines.append("%02d:%02d %s %s (%s on %s)" % (
            int(r["start_s"]) // 60,
            int(r["start_s"]) % 60,
            r["id"], r["label"] or r["kind"], r["kind"],
            r["track"]))
    return "\n".join(lines) + "\n"


def mathtrack_manifest_text(title, tracks, clips,
                            duration_s, **kwargs):
    """Manifest: title, frames, counts, coverage,
    hash."""
    req = mathtrack_compile(title, tracks, clips,
                            duration_s, **kwargs)
    st = req["stats"]
    return ("mathtrack %s\n"
            "duration %.3fs fps %s frames %d\n"
            "tracks %d clips %d coverage %.0f%%\n"
            "graph clips %d samples %d captions %.0f%%\n"
            "ship_ready %s sha256 %s\n"
            % (req["title"], req["duration_s"], req["fps"],
               req["frames"], st["tracks"], st["clips"],
               100 * st["coverage"], st["graph_clips"],
               st["graph_samples"],
               100 * st["caption_coverage"],
               st["ship_ready"], req["sha256"]))


def mathtrack_png_bytes(title, tracks, clips, duration_s,
                        **kwargs):
    """Timeline sheet: one lane per track with clip
    bars, the sampled graph curve, and the mid-time
    state."""
    import io as _io
    from PIL import Image, ImageDraw
    req = mathtrack_compile(title, tracks, clips,
                            duration_s, **kwargs)
    st = req["stats"]
    img = Image.new("RGB", (1100, 560), (24, 24, 32))
    draw = ImageDraw.Draw(img)
    draw.text((30, 20),
              "mathtrack %s: %d tracks %d clips frames %d "
              "ship %s" % (req["title"], st["tracks"],
                           st["clips"], req["frames"],
                           st["ship_ready"]),
              fill=(240, 240, 245))
    draw.text((30, 44),
              "coverage %.0f%% graph %d clips %d samples "
              "captions %.0f%%"
              % (100 * st["coverage"], st["graph_clips"],
                 st["graph_samples"],
                 100 * st["caption_coverage"]),
              fill=(200, 210, 230))
    colours = {"media": (120, 170, 240),
               "latex": (233, 196, 106),
               "graph": (53, 165, 140),
               "shape": (190, 140, 230),
               "audio": (240, 150, 90),
               "caption": (170, 170, 180)}
    lane_y = {}
    for i, track in enumerate(req["tracks"]):
        y = 90 + i * 44
        lane_y[track["id"]] = y
        draw.text((30, y + 6), "%s %s" % (track["id"],
                                          track["kind"]),
                  fill=(200, 210, 230))
        draw.line([170, y + 12, 1060, y + 12],
                  fill=(70, 76, 96), width=1)
    dur = max(req["duration_s"], 1e-9)
    for r in req["clips"]:
        y = lane_y.get(r["track"], 90)
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        draw.rectangle([x1, y, max(x2, x1 + 3), y + 24],
                       fill=colours.get(r["kind"],
                                        (160, 160, 170)))
        draw.text((x1 + 4, y + 6), r["id"][:16],
                  fill=(20, 20, 28))
    graphs = [r for r in req["clips"]
              if r["kind"] == "graph"
              and r["graph"]["y_min"] is not None]
    if graphs:
        g = graphs[0]
        pts = [p for p in g["graph"]["points"]
               if p[1] is not None]
        y_lo, y_hi = g["graph"]["y_min"], g["graph"]["y_max"]
        span = max(y_hi - y_lo, 1e-9)
        xy = [(170 + 890 * (p[0] - g["x_min"])
               / max(g["x_max"] - g["x_min"], 1e-9),
               470 - 90 * (p[1] - y_lo) / span) for p in pts]
        if len(xy) > 1:
            draw.line(xy, fill=(53, 220, 180), width=3)
        draw.text((30, 452), "%s y %.3f..%.3f"
                  % (g["expression"][:28], y_lo, y_hi),
                  fill=(180, 240, 200))
    mid = req["duration_s"] / 2.0
    state = _mathtrack_state(req["clips"], mid)
    draw.text((30, 500),
              "t %.2fs active %s captions %.0f%%"
              % (mid, ",".join(state["active_ids"]),
                 100 * st["caption_coverage"]),
              fill=(180, 240, 200))
    draw.text((30, 522), "sha %s" % req["sha256"][:16],
              fill=(180, 240, 200))
    buffer = _io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()


def mathtrack_svg_text(title, tracks, clips, duration_s,
                       **kwargs):
    """Track lanes and clip bars as SVG."""
    req = mathtrack_compile(title, tracks, clips,
                            duration_s, **kwargs)
    colours = {"media": "#78aaf0", "latex": "#e9c46a",
               "graph": "#35a58c", "shape": "#be8ce6",
               "audio": "#f0965a", "caption": "#aaaab4"}
    out = ['<svg xmlns="http://www.w3.org/2000/svg" '
           'width="1100" height="420">',
           '<rect width="1100" height="420" '
           'fill="#181820"/>']
    lane_y = {}
    for i, track in enumerate(req["tracks"]):
        y = 60 + i * 44
        lane_y[track["id"]] = y
        out.append('<text x="30" y="%d" fill="#c8d2e6" '
                   'font-size="12">%s %s</text>'
                   % (y + 16, track["id"], track["kind"]))
    dur = max(req["duration_s"], 1e-9)
    for r in req["clips"]:
        y = lane_y.get(r["track"], 60)
        x1 = 170 + 890 * r["start_s"] / dur
        x2 = 170 + 890 * r["end_s"] / dur
        out.append(
            '<rect id="clip-%s" x="%.0f" y="%d" '
            'width="%.0f" height="24" fill="%s"/>'
            % (r["id"], x1, y, max(x2 - x1, 3),
               colours.get(r["kind"], "#a0a0aa")))
        out.append('<text x="%.0f" y="%d" fill="#14141c" '
                   'font-size="12">%s</text>'
                   % (x1 + 4, y + 16, r["id"]))
    out.append(
        '<text x="30" y="392" fill="#b4f0c8" '
        'font-size="13">mathtrack %s: %d tracks, '
        '%d clips, frames %d</text>'
        % (req["title"], req["stats"]["tracks"],
           req["stats"]["clips"], req["frames"]))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def _mathtrack_kwargs(d):
    return {"fps": d.get("fps", 30),
            "probes": d.get("probes"),
            "captions": d.get("captions")}


def _mathtrack_raw_findings(d):
    findings = []
    add = _gate_finding_adder_declared(findings)
    board = d.get("board") if isinstance(d, dict) else None
    if not isinstance(board, dict) \
            or not str(board.get("name") or "").strip():
        add("mathtrack-board-undeclared", "error",
            "storyboard name not declared",
            "declare board {name}")
    licence = str(d.get("licence") or "").strip().lower()
    if licence != "contract-only":
        add("mathtrack-licence", "error",
            "licence %r is not contract-only "
            "(AniMathIO/AniMathIO, MIT per listing, "
            "math-lesson timeline contract; house pattern "
            "contract-only, host outside, no code or "
            "text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = mathtrack_compile(
            d.get("title"), d.get("tracks"),
            d.get("clips"), d.get("duration_s"),
            **_mathtrack_kwargs(d))
    except (ValueError, TypeError) as exc:
        add("mathtrack-invalid-input", "error", str(exc),
            "declare a timeline the compiler can hold",
            "tracks")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"tracks": st["tracks"],
                 "clips": st["clips"],
                 "frames": proof["frames"],
                 "graph_clips": st["graph_clips"],
                 "probes_passed": sum(
                     1 for r in proof["probes"]
                     if r["passed"]),
                 "ship_ready": st["ship_ready"],
                 "sha256": proof["sha256"]}
        if st["no_tracks"] or st["no_clips"]:
            add("mathtrack-empty", "error",
                "tracks and clips must be declared",
                "declare the timeline", "tracks")
        if st["bad_format"]:
            add("mathtrack-format", "error",
                "declared fps %s is not sane"
                % (st["bad_format"],),
                "fps 24|25|30|60", "tracks")
        if st["duplicate_tracks"] or st["duplicate_clips"]:
            add("mathtrack-duplicate-id", "error",
                "duplicate track/clip %s %s"
                % (st["duplicate_tracks"],
                   st["duplicate_clips"]),
                "one id per row", "tracks")
        if st["bad_tracks"] or st["bad_clips"]:
            add("mathtrack-bad-input", "error",
                "bad track/clip %s %s"
                % (st["bad_tracks"], st["bad_clips"]),
                "known kinds, start<end, speed>0", "tracks")
        if st["outside"]:
            add("mathtrack-outside", "error",
                "clip outside the %.3fs piece: %s"
                % (proof["duration_s"], st["outside"]),
                "keep clips inside the duration", "tracks")
        if st["overlaps"]:
            add("mathtrack-overlap", "error",
                "clips overlap on one track: %s"
                % (st["overlaps"],),
                "one clip at a time per track", "tracks")
        if st["unknown_ref"] or st["kind_mismatch"]:
            add("mathtrack-unknown-ref", "error",
                "clip on unknown or wrong-kind track %s %s"
                % (st["unknown_ref"],
                   st["kind_mismatch"]),
                "bind clips to declared tracks of their "
                "kind", "tracks")
        if st["latex_bad"]:
            add("mathtrack-latex", "error",
                "LaTeX clip(s) empty or unbalanced: %s"
                % (st["latex_bad"],),
                "balanced braces and dollars", "latex")
        if st["graph_bad"]:
            add("mathtrack-graph", "error",
                "graph clip(s) unparseable, bad domain or "
                "everywhere singular: %s"
                % (st["graph_bad"],),
                "declare f(x) over x_min<x_max", "graph")
        if st["speed_bad"]:
            add("mathtrack-speed", "error",
                "source duration disagrees with timeline "
                "duration times speed: %s"
                % (st["speed_bad"],),
                "source = (end-start) * speed", "speed")
        if st["probe_unknown"] or st["probe_outside"]:
            add("mathtrack-unknown-probe", "error",
                "unknown or outside probe %s %s"
                % (st["probe_unknown"],
                   st["probe_outside"]),
                "probe declared clips inside the duration",
                "probes")
        if st["probe_mismatches"]:
            add("mathtrack-probe-mismatch", "error",
                "probe clip not active at its time: %s"
                % (st["probe_mismatches"],),
                "fix clip windows or the probe; evaluation "
                "is deterministic", "probes")
        if st["timeline_outside"]:
            add("mathtrack-timeline-outside", "error",
                "caption outside the %.3fs piece: %s"
                % (proof["duration_s"],
                   st["timeline_outside"][:8]),
                "keep captions inside the duration",
                "totals")
        if st["caption_coverage"] < 0.5:
            add("mathtrack-caption-coverage", "error",
                "captions cover only %.0f%% of the timeline"
                % (100 * st["caption_coverage"],),
                "caption at least half the timeline",
                "totals")
        if st["graph_singular"]:
            add("mathtrack-graph-singular", "warning",
                "graph clip(s) singular at sampled points: "
                "%s" % (st["graph_singular"],),
                "narrow the domain around singularities",
                "graph")
        if st["pitch_warn"]:
            add("mathtrack-pitch", "warning",
                "speed edit without pitch preservation: %s"
                % (st["pitch_warn"],),
                "declare pitch_preserve on speed edits",
                "speed")
        if st["empty_tracks"]:
            add("mathtrack-empty-track", "warning",
                "track(s) with no clips %s"
                % (st["empty_tracks"],),
                "fill or drop empty tracks", "tracks")
        if st["unlabelled"]:
            add("mathtrack-unlabelled", "warning",
                "unlabelled row(s) %s" % (st["unlabelled"],),
                "label every track and clip", "tracks")
        if st["fast_captions"]:
            add("mathtrack-fast-caption", "warning",
                "caption(s) over 4 words/s: %s"
                % (st["fast_captions"],),
                "slow captions to reading speed", "totals")
        if complete:
            if rendered != proof:
                add("mathtrack-rendered-mismatch", "error",
                    "rendered mathtrack compile differs "
                    "from mathtrack_compile output",
                    "ship mathtrack_compile(...) verbatim",
                    "rendered")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in MATHTRACK_STATUSES:
        add("mathtrack-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "declared")
    elif status == "failed":
        add("mathtrack-output-failed", "error",
            "mathtrack marked failed",
            "recompile the timeline; do not ship",
            "declared")
    return findings, complete, verified, facts


def _mathtrack_apply_accepted(raw, accepted):
    return _gate_apply_accepted(
        'mathtrack', raw, accepted, errors_first=True)


def _mathtrack_evaluate(d):
    return _gate_evaluate(_mathtrack_raw_findings,
                          _mathtrack_apply_accepted, d)


def _mathtrack_normalise(d):
    return _gate_normalise(
        d, 'mathtrack',
        ('board', 'licence', 'title', 'tracks',
         'clips', 'duration_s'),
        _mathtrack_kwargs)


def mathtrack_plan(d):
    """Plan the mathtrack gate. ``d`` is {"board":
    {"name"}, "licence": "contract-only", "title",
    "tracks", "clips", "duration_s", "fps", "probes",
    "captions", "rendered": <mathtrack_compile
    output>, "status", "accepted": [...]}. Ready
    needs zero errors AND completeness AND
    verification."""
    return _gate_plan("mathtrack", _mathtrack_normalise,
                      _mathtrack_evaluate, d)


def mathtrack_check(plan):
    """Validate a :func:`mathtrack_plan` dict;
    findings are re-derived, never trusted."""
    return _gate_check("mathtrack", "a",
                       _mathtrack_evaluate,
                       mathtrack_coverage, plan)


def mathtrack_report(plan):
    """Gate result + per-code counts for one piece."""
    return _gate_report(mathtrack_check, mathtrack_text,
                        plan)


def mathtrack_text(plan):
    """One-line summary + one line per finding."""
    return _gate_text("mathtrack", mathtrack_check, plan)


def mathtrack_coverage():
    """The seven mathtrack guarantees, all enforced,
    plus honest pipeline coverage: White Rose compiles
    and evaluates the declared math-lesson timeline
    contract itself (track lanes, balanced LaTeX,
    sampled graph f(x), speed/pitch honesty, probes,
    caption coverage); the AniMathIO host (MIT per
    listing, contract only), its rendering and host
    file write stay outside."""
    return _gate_coverage(
        MATHTRACK_GUARANTEES,
        [('declared', 'covered',
          'storyboard, contract-only licence'),
         ('tracks', 'covered',
          'lanes, overlap, bounds'),
         ('latex', 'covered',
          'balanced braces and dollars'),
         ('graph', 'covered',
          'whitelisted f(x) sampling, y-range'),
         ('speed', 'covered',
          'source duration, pitch preservation'),
         ('probes', 'covered',
          'active set, deterministic state'),
         ('totals', 'covered',
          'report, captions, sheet, renders')])


def _handler(payload):
    """حكم film.mathtrack على حزمة معلنة.

    بحمولة فيها title وtracks وclips وduration_s
    بلا rendered يُجمَّع العقد هنا أولًا (mode:
    "measure")؛ بلا مخرج تُحكم الحزمة كما هي
    (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError(
            "mathtrack needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("tracks") is None \
                or bundle.get("clips") is None \
                or bundle.get("duration_s") is None:
            raise ValueError(
                "mathtrack needs rendered, or "
                "title+tracks+clips+duration_s")
        bundle["rendered"] = mathtrack_compile(
            bundle["title"], bundle["tracks"],
            bundle["clips"], bundle["duration_s"],
            **_mathtrack_kwargs(bundle))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = mathtrack_report(mathtrack_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "بوابة الخط الزمني لدرس الرياضيات: مسارات "
        "وسائط وLaTeX ورسم بياني وأشكال وصوت "
        "وتعليقات بمقاطع لا تتداخل على مسار واحد "
        "وتبقى داخل المدة، وLaTeX متوازن الأقواس "
        "والدولار، ودالة f(x) تُعايَن بمقيّم مقيّد "
        "فيُحسب مدى y والتفرد، وتعديلات سرعة صادقة "
        "مع حفظ النغمة، ومجسّات مقطع نشط عند زمن "
        "تُتحقق ضد المحسوب، وورقة مسارات PNG "
        "وممرات SVG وفصول وبيان وتصدير JSON وCSV "
        "قبل الشحن (mathtrack math lesson timeline "
        "tracks clips latex graph function sample "
        "speed pitch probe ship auditable)",
        "board{name}, licence, title, tracks, "
        "clips, duration_s, fps?, probes?, "
        "captions?, rendered? | "
        "title+tracks+clips+duration_s, accepted?"),
}
