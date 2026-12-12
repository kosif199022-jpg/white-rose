"""
بوابة بينيات من مفتاحين (film.tweenflow).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``tweenflow`` في القلم الحي (blob d1051a22):
أفكار سير عمل مدروسة 2026-12-12 من قائد FrameFlow
في هاكاثون (ارسم أو ارفع، اثنِ نسخة، خذ البينيات؛
توقيت ناعم مقابل خطي؛ ووضع صورة يعوّج عبر شبكة
مسحوبة مثلثًا بمثلث؛ وتصدير GIF؛ وبلا حسابات ولا
مفاتيح ولا خدمات مدفوعة). رخصة المضيف غير موثّقة
عند القلم، فالعقد فقط: لا كود ولا نص ولا رسم عينة
ولا أصل منسوخ عدا بيانات الإثبات الاصطناعية نفسها
التي هي العقد، وفحص الرخصة يطلب إعلان ذلك بالضبط.
مضيف FrameFlow يبقى خارجًا: لا يُشغَّل هنا ولا
يُدمج. البوابة تستوفي نقاط ضربات متطابقة فعلًا
(خطي أو smoothstep)، وتقيس أكبر قفزة لكل إطار
ونسبة التباعد، وتبني شبكة الاعوجاج وتقيس مساحة
كل مثلث المؤشرة فيحظر الاعوجاج المطوي، وتكتب GIF
متحركًا حقيقيًا يعاد عدد إطاراته وبصماته من
البايتات، وتصيّر لوحة الإطارات محليًا. حقل رخصة
المضيف في حزمة القلم (``licence`` قاموس) يُحمل
هنا باسم ``upstream_licence`` لأن ``licence`` في
نمط الوردة هو عقد النقل نفسه؛ تصدير JSON بصيغة
حزمة القلم يعيد التسمية، ولا تتغير أي بصمة إثبات.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.flipbook`` تحكم دفتر تقليب
إطارات؛ و``film.glyphmorph`` تحوّل حروف؛ و
``film.meshdirector`` توجيه شبكة حركة؛ و
``film.springseq`` حركة بنوابض فيزيائية؛
tweenflow تحكم بينيات مستوفاة من مفتاحين
متطابقين ضربة بضربة ونقطة بنقطة بتوقيت مقاس
وشبكة اعوجاج مثلثات وGIF حقيقي.

- :func:`tweenflow_ease` تخفيف خطي أو ناعم.
- :func:`tweenflow_frames` مفتاح أ وبينيات ومفتاح ب.
- :func:`tweenflow_measure` قفزة وتباعد وطيّ مقاسة.
- :func:`tweenflow_grid` شبكة اعوجاج ومساحات مثلثات.
- :func:`tweenflow_gif_bytes` GIF متحرك حقيقي.
- :func:`tweenflow_gif_frames` عدد إطارات من البايتات.
- :func:`tweenflow_png_bytes` لوحة كل الإطارات شريطًا.
- :func:`tweenflow_outputs` المخرجات وبصماتها.
- :func:`tweenflow_compile` تجميع العقد وحكمه.
- :func:`tweenflow_manifest_text` بيان العقد.
- :func:`tweenflow_export_json_text` تصدير JSON.
- :func:`tweenflow_export_csv_text` تصدير CSV.
- :func:`tweenflow_demo_bundle` حزمة العرض الواقعية.
البوابة ``tweenflow_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
key_a, key_b, in_betweens, timing, fps, grid,
measures, upstream_licence, renderer, account,
telemetry, api_key, remote_asset, outputs,
compile_hash, rendered, status, accepted} بثماني
ضمانات. الإعفاءات بكود دقيق + سبب. الفحص مربوط
بمصنع ``gate_check_fn`` المشترك، ومساعدا العدد
والبصمة مربوطان بالمشترك. تحذير واحد خاص
بالوردة: مصيّر mock يجعل مسار التصيير الحقيقي
غير مُختبَر فتحذّر (القلم لا تحذير عنده؛ موثّق،
ولا يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف FrameFlow (رخصته غير موثّقة عند
القلم، عقد فقط) يبقى خارجًا؛ البوابة تحسب وتصيّر
وتحكم هنا محليًا فقط، ولا يُدّعى أن المضيف شُغّل
ولا رخصته عُرفت.
"""
import csv
import io
import json
import math

from .gate_report import gate_plan as _gate_plan
from .gate_report import \
    gate_check_fn as _gate_check_fn
from .gate_report import gate_report_fn as _gate_report_fn
from .gate_report import \
    gate_coverage as _gate_coverage
from .gate_report import \
    gate_num_finite_named as _gate_num_finite_named
from .gate_report import gate_hash as _gate_hash

CAPABILITY = "film.tweenflow"

TWEENFLOW_GUARANTEES = (
    ("match", "two key drawings, stroke for stroke and "
     "point for point; unmatched points cannot tween"),
    ("timing", "in-betweens are really interpolated, "
     "linear or smoothstep, and the spacing is measured"),
    ("jump", "no point teleports: the largest per-frame "
     "jump is measured across every generated frame"),
    ("warp", "the dragged grid warps triangle by "
     "triangle; a folded triangle (signed area <= 0) "
     "blocks"),
    ("gif", "a real animated GIF is written locally and "
     "its frame count recomputes from the bytes"),
    ("licence", "upstream licence unverified: "
     "contract-only, no code, sample or asset bundled "
     "or copied"),
    ("local", "interpolation, warp and GIF run locally; "
     "no account, no telemetry, no hosted renderer"),
    ("ship", "compile shipped verbatim and hashed"))
TWEENFLOW_STATUSES = ("completed", "failed")
TWEENFLOW_LOCAL = ("local", "mock", "living-pen",
                   "tweenflow-local", "browser-local")
TWEENFLOW_TIMINGS = ("linear", "smooth")
TWEENFLOW_FPS = (8, 12, 24, 25, 30)
TWEENFLOW_MAX_JUMP = 0.35
TWEENFLOW_MAX_DISPLACE = 0.4

_tweenflow_num = _gate_num_finite_named
_tweenflow_hash = _gate_hash


def tweenflow_ease(timing, t):
    """تخفيف عند t: خطي كما هو، أو smoothstep."""
    if timing == "linear":
        return t
    if timing == "smooth":
        return t * t * (3.0 - 2.0 * t)
    raise ValueError("timing %r; one of %r"
                     % (timing, TWEENFLOW_TIMINGS))


def _strokes(raw, name):
    strokes = []
    for stroke in raw or []:
        pts = [[float(p[0]), float(p[1])] for p in stroke]
        if len(pts) < 2:
            raise ValueError("%s stroke has %d points"
                             % (name, len(pts)))
        strokes.append(pts)
    if not strokes:
        raise ValueError("%s has no strokes" % name)
    return strokes


def tweenflow_frames(bundle):
    """مفتاح أ والبينيات المولدة ومفتاح ب، مستوفاة
    فعلًا نقطة بنقطة عند التوقيت المعلن."""
    a = _strokes(bundle.get("key_a"), "key_a")
    b = _strokes(bundle.get("key_b"), "key_b")
    if len(a) != len(b):
        raise ValueError("%d strokes vs %d; stroke for "
                         "stroke" % (len(a), len(b)))
    for i, (sa, sb) in enumerate(zip(a, b)):
        if len(sa) != len(sb):
            raise ValueError(
                "stroke %d has %d points vs %d; point "
                "for point" % (i, len(sa), len(sb)))
    n = int(bundle.get("in_betweens") or 0)
    if not 1 <= n <= 24:
        raise ValueError("in_betweens %r; 1..24" % n)
    timing = bundle.get("timing")
    frames = []
    for i in range(n + 2):
        e = tweenflow_ease(timing, i / (n + 1.0))
        frames.append([
            [[round(pa[0] + (pb[0] - pa[0]) * e, 6),
              round(pa[1] + (pb[1] - pa[1]) * e, 6)]
             for pa, pb in zip(sa, sb)]
            for sa, sb in zip(a, b)])
    return frames


def tweenflow_grid(bundle):
    """شبكة اعوجاج مسحوبة: مساحة كل مثلث مؤشرة،
    والمطوي منها، وأكبر إزاحة عن الشبكة المنتظمة."""
    g = bundle.get("grid") or {}
    cols, rows = int(g.get("cols") or 0), \
        int(g.get("rows") or 0)
    pts = [[float(p[0]), float(p[1])]
           for p in (g.get("points") or [])]
    if cols < 2 or rows < 2 or len(pts) != cols * rows:
        raise ValueError(
            "grid %dx%d with %d points; points must "
            "fill it" % (cols, rows, len(pts)))
    base = [[c / (cols - 1.0), r / (rows - 1.0)]
            for r in range(rows) for c in range(cols)]
    displace = max(math.hypot(p[0] - q[0], p[1] - q[1])
                   for p, q in zip(pts, base))

    def area(p, q, r):
        return 0.5 * ((q[0] - p[0]) * (r[1] - p[1])
                      - (r[0] - p[0]) * (q[1] - p[1]))

    areas = []
    for r in range(rows - 1):
        for c in range(cols - 1):
            tl = pts[r * cols + c]
            tr = pts[r * cols + c + 1]
            bl = pts[(r + 1) * cols + c]
            br = pts[(r + 1) * cols + c + 1]
            areas.append(area(tl, tr, bl))
            areas.append(area(tr, br, bl))
    return {"triangles": len(areas),
            "folded": sum(1 for x in areas if x <= 0),
            "min_area": round(min(areas), 6),
            "max_displace": round(displace, 6)}


def tweenflow_measure(bundle):
    """قياس البينيات والشبكة: إطارات ونقاط وأكبر
    قفزة ونسبة تباعد ومثلثات مطوية وأصغر مساحة
    وأكبر إزاحة، كلها معادة من الاستيفاء نفسه."""
    frames = tweenflow_frames(bundle)
    jumps, steps = [], []
    for prev, cur in zip(frames, frames[1:]):
        frame_max = 0.0
        for sp, sc in zip(prev, cur):
            for pp, pc in zip(sp, sc):
                d = math.hypot(pc[0] - pp[0],
                               pc[1] - pp[1])
                jumps.append(d)
                frame_max = max(frame_max, d)
        if frame_max > 1e-9:
            steps.append(frame_max)
    grid = tweenflow_grid(bundle)
    return {
        "frames": len(frames),
        "points": sum(len(s) for s in frames[0]),
        "max_jump": round(max(jumps), 6) if jumps else 0.0,
        "spacing_ratio": round(max(steps) / min(steps), 4)
        if steps else 1.0,
        "folded": grid["folded"],
        "min_area": grid["min_area"],
        "max_displace": grid["max_displace"]}


def _draw_frame(draw, frame, ox, oy, w, h, colour):
    for stroke in frame:
        pts = [(ox + p[0] * w, oy + p[1] * h)
               for p in stroke]
        draw.line(pts, fill=colour, width=3)
        for x, y in pts:
            draw.ellipse([x - 2, y - 2, x + 2, y + 2],
                         fill=colour)


def tweenflow_gif_bytes(bundle):
    """GIF متحرك حقيقي: كل إطار مولد مرسوم محليًا
    عند fps المعلن، بحلقة لا تنتهي."""
    from PIL import Image, ImageDraw
    frames = tweenflow_frames(bundle)
    fps = int(bundle.get("fps") or 12)
    imgs = []
    for frame in frames:
        img = Image.new("RGB", (240, 180), (246, 240, 226))
        _draw_frame(ImageDraw.Draw(img), frame, 12, 12,
                    216, 156, (90, 60, 130))
        imgs.append(img)
    buf = io.BytesIO()
    imgs[0].save(buf, format="GIF", save_all=True,
                 append_images=imgs[1:],
                 duration=int(round(1000.0 / fps)), loop=0)
    return buf.getvalue()


def tweenflow_gif_frames(data):
    """عدد إطارات GIF معادًا من بايتاته نفسها."""
    from PIL import Image
    img = Image.open(io.BytesIO(data))
    return getattr(img, "n_frames", 1)


def tweenflow_png_bytes(bundle):
    """لوحة: كل إطار مولد في شريط واحد موسوم."""
    from PIL import Image, ImageDraw
    frames = tweenflow_frames(bundle)
    cell_w, cell_h, label = 150, 130, 24
    img = Image.new("RGB", (cell_w * len(frames),
                            cell_h + label), (240, 232, 216))
    draw = ImageDraw.Draw(img)
    draw.text((8, 5), "tweenflow %s %s"
              % (bundle.get("title"), bundle.get("timing")),
              fill=(60, 45, 35))
    for i, frame in enumerate(frames):
        ox = i * cell_w
        draw.rectangle([ox + 4, label + 4, ox + cell_w - 4,
                        label + cell_h - 4],
                       outline=(140, 115, 90), width=2)
        _draw_frame(draw, frame, ox + 14, label + 14,
                    cell_w - 28, cell_h - 28, (90, 60, 130))
        draw.text((ox + 10, label + 8), "f%d" % i,
                  fill=(60, 45, 35))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def tweenflow_outputs(bundle):
    """لوحة + GIF + CSV إطارات، بصمات معادة من
    البايتات والنص الحقيقيين."""
    stem = bundle.get("stem") or "project"
    gif = tweenflow_gif_bytes(bundle)
    return {
        "board": {"file": stem + "_board.png",
                  "hash": _tweenflow_hash(
                      tweenflow_png_bytes(bundle).hex())},
        "gif": {"file": stem + ".gif",
                "hash": _tweenflow_hash(gif.hex()),
                "frames": tweenflow_gif_frames(gif)},
        "frames": {"file": stem + "_frames.csv",
                   "hash": _tweenflow_hash(
                       tweenflow_export_csv_text(bundle))}}


def tweenflow_compile(title, bundle):
    """تجميع عقد البينيات: قياسات معادة وأسماء
    مخرجات وبصمة تجميع."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    m = tweenflow_measure(bundle)
    body = {"title": title, "timing": bundle.get("timing"),
            "fps": bundle.get("fps"), "frames": m["frames"],
            "points": m["points"],
            "max_jump": m["max_jump"],
            "spacing_ratio": m["spacing_ratio"],
            "folded": m["folded"],
            "outputs": {k: v["file"] for k, v in
                        tweenflow_outputs(bundle).items()}}
    body["compile_hash"] = _tweenflow_hash(body)
    return body


def _tweenflow_compile_bundle(b):
    return tweenflow_compile(b.get("title"), b)


def tweenflow_manifest_text(bundle):
    compiled = _tweenflow_compile_bundle(bundle)
    outputs = tweenflow_outputs(bundle)
    lines = ["tweenflow %s" % compiled["title"],
             "frames %d points %d timing %s fps %s "
             "max_jump %.3f spacing %.3f folded %d"
             % (compiled["frames"], compiled["points"],
                compiled["timing"], compiled["fps"],
                compiled["max_jump"],
                compiled["spacing_ratio"],
                compiled["folded"])]
    for kind in ("board", "gif", "frames"):
        lines.append("%s %s %s" % (kind,
                                   outputs[kind]["file"],
                                   outputs[kind]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def tweenflow_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def tweenflow_export_csv_text(bundle):
    frames = tweenflow_frames(bundle)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["frame", "stroke", "point", "x", "y"])
    for fi, frame in enumerate(frames):
        for si, stroke in enumerate(frame):
            for pi, p in enumerate(stroke):
                writer.writerow([fi, si, pi, p[0], p[1]])
    return buf.getvalue()


def _tweenflow_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("tweenflow-invalid-input", "error",
            "tweenflow bundle must be a dict",
            "declare a tweenflow bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("tweenflow-board-undeclared", "error",
            "tweenflow name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("tweenflow-licence", "error",
            "licence %r is not contract-only "
            "(FrameFlow hackathon lead, upstream licence "
            "unverified as Pen documented 2026-12-12; "
            "in-betweens from two keys; house pattern "
            "contract-only, host outside, no code, text, "
            "sample or asset copied)" % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    try:
        m = tweenflow_measure(d)
    except (ValueError, TypeError, IndexError) as exc:
        add("tweenflow-match", "error",
            "keys do not tween: %s" % exc,
            "match strokes and points key for key",
            "match")
        m = None
    if m is not None:
        declared = d.get("measures") or {}
        for key in ("frames", "points", "max_jump",
                    "spacing_ratio", "folded"):
            if declared.get(key) != m[key]:
                add("tweenflow-timing", "error",
                    "measures declare %s=%r, interpolation "
                    "measures %r"
                    % (key, declared.get(key), m[key]),
                    "ship the recomputed measures",
                    "timing")
        if d.get("fps") not in TWEENFLOW_FPS:
            add("tweenflow-timing", "error",
                "fps %r undeclared or unusual"
                % d.get("fps"),
                "declare a usual fps", "timing")
        if d.get("timing") == "smooth" \
                and m["spacing_ratio"] < 1.2:
            add("tweenflow-timing", "error",
                "smooth timing but spacing ratio %.3f; "
                "the ease is not easing"
                % m["spacing_ratio"],
                "ease the in-betweens or declare linear",
                "timing")
        if m["max_jump"] > TWEENFLOW_MAX_JUMP:
            add("tweenflow-jump", "error",
                "a point jumps %.3f in one frame; that "
                "teleports — add in-betweens"
                % m["max_jump"],
                "add in-betweens until no point teleports",
                "jump")
        if m["folded"]:
            add("tweenflow-warp", "error",
                "%d grid triangles folded inside-out "
                "(min signed area %.6f); the warp tears "
                "the image" % (m["folded"], m["min_area"]),
                "drag the grid without folding triangles",
                "warp")
        if m["max_displace"] > TWEENFLOW_MAX_DISPLACE:
            add("tweenflow-warp", "error",
                "grid point dragged %.3f; bend, do not "
                "tear" % m["max_displace"],
                "bend the grid, do not tear it", "warp")
    licence = d.get("upstream_licence") or {}
    if licence.get("code") != "unverified-contract-only":
        add("tweenflow-licence", "error",
            "upstream licence %r; upstream unverified, "
            "contract-only" % (licence,),
            "declare unverified-contract-only", "licence")
    if licence.get("assets_bundled"):
        add("tweenflow-licence", "error",
            "sample/code assets bundled; the gate carries "
            "the contract, not the drawing",
            "bundle no sample or code assets", "licence")
    try:
        outputs = tweenflow_outputs(d)
    except (ValueError, TypeError, IndexError, KeyError) \
            as exc:
        add("tweenflow-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "gif")
        outputs = {}
    declared_out = d.get("outputs") or {}
    for kind in ("board", "gif", "frames"):
        got = declared_out.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("tweenflow-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write board + gif + frames", "ship")
        elif got.get("hash") != want.get("hash"):
            add("tweenflow-ship", "error",
                "%s hash does not recompute from the real "
                "bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if outputs and (declared_out.get("gif") or {}).get(
            "frames") != outputs["gif"]["frames"]:
        add("tweenflow-gif", "error",
            "gif declares %r frames, the bytes hold %d"
            % ((declared_out.get("gif") or {}).get("frames"),
               outputs["gif"]["frames"]),
            "ship the frame count the bytes hold", "gif")
    if d.get("renderer") not in TWEENFLOW_LOCAL:
        add("tweenflow-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "render locally", "local")
    elif d.get("renderer") == "mock":
        add("tweenflow-mock-renderer", "warning",
            "mock renderer declared; the real render "
            "path is untested",
            "declare a real local renderer or accept "
            "the mock bundle", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("tweenflow-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry, api key and "
                "remote asset", "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _tweenflow_compile_bundle(d)
    except (ValueError, TypeError, IndexError, KeyError) \
            as exc:
        add("tweenflow-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold",
            "ship")
        compiled = None
    if compiled is not None:
        facts = {"frames": compiled["frames"],
                 "points": compiled["points"],
                 "max_jump": compiled["max_jump"],
                 "spacing_ratio":
                     compiled["spacing_ratio"],
                 "folded": compiled["folded"],
                 "compile_hash": compiled["compile_hash"],
                 "tweenflow_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("tweenflow-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["tweenflow_ready"] = False
        if complete:
            if rendered != compiled:
                add("tweenflow-rendered-mismatch", "error",
                    "rendered tweenflow compile differs "
                    "from tweenflow_compile output",
                    "ship tweenflow_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in TWEENFLOW_STATUSES:
        add("tweenflow-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("tweenflow-output-failed", "error",
            "tweenflow marked failed",
            "recompile the in-betweens; do not ship",
            "ship")
    return findings, complete, verified, facts


def _tweenflow_evaluate(d):
    raw, complete, verified, facts = \
        _tweenflow_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "tweenflow-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "tweenflow-accept-unknown-code",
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


def _tweenflow_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("tweenflow bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "key_a",
            "key_b", "in_betweens", "timing", "fps",
            "grid", "measures", "upstream_licence",
            "renderer", "account", "telemetry", "api_key",
            "remote_asset", "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def tweenflow_plan(d):
    """تخطّط بوابة tweenflow: board/licence/title/
    stem/key_a/key_b/in_betweens/timing/fps/grid/
    measures/upstream_licence/renderer +
    rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("tweenflow", _tweenflow_normalise,
                      _tweenflow_evaluate, d)


tweenflow_check = _gate_check_fn(
    "tweenflow", "a", _tweenflow_evaluate,
    "tweenflow_coverage",
    doc="تتحقق من قاموس :func:`tweenflow_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


tweenflow_report = _gate_report_fn(
    "tweenflow", tweenflow_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def tweenflow_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    tweenflow الخاصة (الكود ثم الشدة بين قوسين)."""
    result = tweenflow_check(plan)
    lines = ["tweenflow: %d error(s), %d warning(s), "
             "tweenflow_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["tweenflow_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def tweenflow_coverage():
    """ضمانات tweenflow الثماني، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (رسما مفتاحين ضربة بضربة ونقطة بنقطة
    والنقاط غير المتطابقة لا تُستوفى، بينيات
    مستوفاة فعلًا خطيًا أو smoothstep والتباعد
    مقاس، لا نقطة تنتقل آنيًا فأكبر قفزة لكل
    إطار مقاسة عبر كل إطار مولد، الشبكة المسحوبة
    تعوّج مثلثًا بمثلث والمثلث المطوي بمساحة
    مؤشرة صفر أو أقل يحظر، GIF متحرك حقيقي يُكتب
    محليًا وعدد إطاراته يعاد من البايتات، رخصة
    مضيف غير موثقة فعقد فقط وبلا كود أو عينة أو
    أصل مدمج أو منسوخ، استيفاء واعوجاج وGIF
    محلية وبلا حساب ولا قياس ولا مصيّر مستضاف)؛
    مضيف FrameFlow (رخصته غير موثّقة عند القلم،
    عقد فقط) يبقى خارجًا."""
    return _gate_coverage(TWEENFLOW_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in TWEENFLOW_GUARANTEES])


def tweenflow_coverage_summary():
    return {"guarantees": len(TWEENFLOW_GUARANTEES)}


def _handler(payload):
    """حكم film.tweenflow على حزمة معلنة.

    بحمولة فيها title وkey_a بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("tweenflow needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("key_a") is None:
            raise ValueError(
                "tweenflow needs rendered, or title+key_a")
        bundle["rendered"] = \
            _tweenflow_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = tweenflow_report(tweenflow_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة بينيات من مفتاحين: رسما مفتاحين ضربة بضربة ونقطة بنقطة والنقاط غير المتطابقة لا تُستوفى، وبينيات مستوفاة فعلًا خطيًا أو smoothstep والتباعد مقاس، ولا نقطة تنتقل آنيًا فأكبر قفزة لكل إطار مقاسة عبر كل إطار مولد، وشبكة مسحوبة تعوّج مثلثًا بمثلث والمثلث المطوي بمساحة مؤشرة صفر أو أقل يحظر، وGIF متحرك حقيقي يُكتب محليًا وعدد إطاراته يعاد من البايتات، ورخصة مضيف غير موثقة فعقد فقط وبلا كود أو عينة أو أصل مدمج أو منسوخ، واستيفاء واعوجاج وGIF محلية وبلا حساب ولا قياس عن بُعد ولا مصيّر مستضاف، والتجميع يُشحن حرفيًا مبصومًا ولوحة إطارات PNG وبيان وتصدير JSON وCSV قبل الشحن (tweenflow match timing jump warp gif licence local ship in-betweens smoothstep keyframes)',
        'board{name}, licence, title, stem, key_a, key_b, in_betweens, timing, fps, grid, measures, upstream_licence, renderer, account, telemetry, api_key, remote_asset, outputs, compile_hash, rendered? | title+key_a, accepted?'),
}


def tweenflow_demo_bundle():
    # A wing flapping: two keys, three matched strokes.
    key_a = [
        [[0.15, 0.55], [0.35, 0.40], [0.55, 0.35],
         [0.75, 0.40], [0.90, 0.55]],
        [[0.30, 0.65], [0.50, 0.60], [0.70, 0.65]],
        [[0.45, 0.75], [0.55, 0.72], [0.65, 0.75]]]
    key_b = [
        [[0.15, 0.45], [0.35, 0.20], [0.55, 0.12],
         [0.75, 0.20], [0.90, 0.45]],
        [[0.30, 0.55], [0.50, 0.42], [0.70, 0.55]],
        [[0.45, 0.70], [0.55, 0.66], [0.65, 0.70]]]
    cols, rows = 5, 4
    points = []
    for r in range(rows):
        for c in range(cols):
            x, y = c / (cols - 1.0), r / (rows - 1.0)
            points.append([round(x + 0.04 * math.sin(
                y * math.pi), 6),
                round(y - 0.03 * math.sin(x * math.pi), 6)])
    bundle = {
        "board": {"name": "tweenflow-wing-demo"},
        "licence": "contract-only",
        "title": "tweenflow-wing-demo",
        "stem": "tween/wing",
        "key_a": key_a, "key_b": key_b,
        "in_betweens": 5, "timing": "smooth", "fps": 12,
        "grid": {"cols": cols, "rows": rows,
                 "points": points},
        "renderer": "tweenflow-local",
        "upstream_licence": {
            "code": "unverified-contract-only",
            "assets_bundled": False},
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    m = tweenflow_measure(bundle)
    bundle["measures"] = {k: m[k] for k in (
        "frames", "points", "max_jump", "spacing_ratio",
        "folded")}
    bundle["outputs"] = tweenflow_outputs(bundle)
    compiled = _tweenflow_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
