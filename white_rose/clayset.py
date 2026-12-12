"""
بوابة صلصال إيقاف-حركة منحوت بالكود
(film.clayset).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``clayset`` في القلم الحي (blob cc103306،
sha256 ‏4b0a6504): أفكار سير عمل مدروسة
2026-12-12 من fournarin/claymation (MIT كما
دوّنها القلم، عقد فقط؛ مهارة وكيل تصنع مشاهد
صلصال إيقاف-حركة في three.js: القطع أشكال
مسافة موقعة تذوب معًا عند الوصلات وتُنحت
بنتوءات وبصمات إبهام فلا شيء دائري تمامًا،
وسطح شمعي مطفي لا يلمع فيه إلا العيون
والخرز، والوضعيات تتبدل 12 مرة في الثانية
والسطح يزحف قليلًا بين الإطارات، ومجموعة
مصغرة بخلفية ورقية تحت مفتاح دافئ وعدسة
ماكرو tilt-shift، ولقطات وورقة تماس تُراجع
ضد قائمة فحص — لمعة بلاستيك، وصلات ذائبة،
قدم عائمة، إطار فارغ جدًا). لا كود ولا نص
ولا مشهد ولا رسم منسوخ عدا بيانات الإثبات
الاصطناعية نفسها التي هي العقد. مضيف three.js
يبقى خارجًا: لا نموذج ولا خامة ولا مشهد
يُدمج هنا. البوابة تقيّم حقل المسافة الموقعة
فعلًا: وصلات smooth-min، وإزاحة بصمات
ونتوءات، وتوقيت 12 وضعية متدرج، وزحف سطح
بين الوضعيات، وتغطية ظل وتماس أرضي مقاسين
على شبكة، وتعيد بصمات المخرجات من البايتات
الحقيقية، وتصيّر ورقة التماس محليًا. حقل
رخصة المضيف في حزمة القلم (``licence``
قاموس) يُحمل هنا باسم ``host_licence`` لأن
``licence`` في نمط الوردة هو عقد النقل نفسه؛
تصدير JSON بصيغة حزمة القلم يعيد التسمية،
ولا تتغير أي بصمة إثبات.

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل): ``film.flipbook`` تحكم دفتر إطارات
مرقمة؛ و``film.toonpose`` وضعية كرتون بهيكل
وIK؛ و``film.xsheet`` ورقة تعريض؛ clayset
تحكم صلصال إيقاف-حركة منحوتًا بحقل مسافة
موقعة ووصلات ذائبة وبصمات إبهام وزحف سطح
وتماس أرضي مقاس.

- :func:`clayset_smin` وصلة الذوبان smooth-min.
- :func:`clayset_sdf` مسافة موقعة للشخصية.
- :func:`clayset_pose_at` وضعية عند زمن متدرج.
- :func:`clayset_measure` تغطية وتماس على شبكة.
- :func:`clayset_crawl` زحف السطح بين الوضعيات.
- :func:`clayset_dent_depth` عمق البصمات مقاسًا.
- :func:`clayset_compile` تجميع العقد وحكمه.
- :func:`clayset_png_bytes` ورقة التماس.
- :func:`clayset_outputs` المخرجات وبصماتها.
- :func:`clayset_manifest_text` بيان العقد.
- :func:`clayset_export_json_text` تصدير JSON.
- :func:`clayset_export_csv_text` تصدير CSV.
- :func:`clayset_demo_bundle` حزمة العرض الواقعية.
البوابة ``clayset_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, stem,
pieces, poses, sculpt, timing, set, frame,
crawl_probes, measures, crawl, pose_probes,
host_licence, renderer, account, telemetry,
api_key, remote_asset, outputs, compile_hash,
rendered, status, accepted} بثماني ضمانات.
الإعفاءات بكود دقيق + سبب. الفحص مربوط بمصنع
``gate_check_fn`` المشترك، ومساعدا العدد
والبصمة مربوطان بالمشترك. تحذير واحد خاص
بالوردة: حبيبات أثقل من 0.1 تخفي ملمس
الصلصال فتحذّر (القلم لا تحذير عنده؛ موثّق،
ولا يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف fournarin/claymation (MIT كما
دوّنها القلم، عقد فقط) ومشهد three.js
وخاماته تبقى خارجًا؛ البوابة تحسب وتصيّر
وتحكم هنا محليًا فقط، ولا يُدّعى أن المضيف
شُغّل.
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

CAPABILITY = "film.clayset"

CLAYSET_GUARANTEES = (
    ("sculpt", "pieces are signed-distance shapes melted with "
     "a smooth-min join; lumps and thumb dents break perfection"),
    ("material", "clay is waxy and matte; only eyes and beads "
     "are allowed to shine"),
    ("time", "poses step 12 times a second, held not "
     "interpolated, surface crawling slightly between poses"),
    ("set", "miniature set: paper backdrop, warm key light, "
     "tilt-shift band and grain declared and measured"),
    ("contact", "the figure touches the ground and fills the "
     "frame measurably — no floating foot, no empty frame"),
    ("licence", "contract MIT; no model, texture or scene "
     "file bundled or copied here"),
    ("local", "sculpt, timing and measurement run locally; "
     "no account, no telemetry, no remote asset"),
    ("ship", "compile shipped verbatim and hashed"))
CLAYSET_STATUSES = ("completed", "failed")
CLAYSET_LOCAL = ("local", "mock", "living-pen",
                 "clayset-local", "headless-local")
CLAYSET_KINDS = ("sphere", "capsule", "box")
CLAYSET_SHINY = ("eye", "bead")

_clayset_num = _gate_num_finite_named
_clayset_hash = _gate_hash


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _len(a):
    return math.sqrt(_dot(a, a))


def clayset_smin(a, b, k):
    """وصلة الذوبان بين قطعتين (smooth-min)."""
    if k <= 0:
        return min(a, b)
    h = max(0.0, min(1.0, 0.5 + 0.5 * (b - a) / k))
    return b * (1.0 - h) + a * h - k * h * (1.0 - h)


def _prepared(piece, pose):
    """قطعة بإزاحات الوضعية مطبقة، جاهزة للقياس."""
    off = (pose.get("offsets") or {}).get(piece["name"],
                                         [0, 0, 0])
    kind = piece["kind"]
    if kind == "sphere":
        return (kind,
                [piece["center"][i] + off[i]
                 for i in range(3)], piece["radius"])
    if kind == "capsule":
        oa = (pose.get("offsets_a") or {}).get(
            piece["name"], off)
        ob = (pose.get("offsets_b") or {}).get(
            piece["name"], off)
        return (kind,
                [piece["a"][i] + oa[i] for i in range(3)],
                [piece["b"][i] + ob[i] for i in range(3)],
                piece["radius"])
    if kind == "box":
        return (kind,
                [piece["center"][i] + off[i]
                 for i in range(3)], piece["half"])
    raise ValueError("unknown piece kind %r" % kind)


def _prepared_sdf(prep, p):
    kind = prep[0]
    if kind == "sphere":
        return _len(_sub(p, prep[1])) - prep[2]
    if kind == "capsule":
        a, b = prep[1], prep[2]
        pa, ba = _sub(p, a), _sub(b, a)
        t = max(0.0, min(1.0, _dot(pa, ba) /
                         max(1e-9, _dot(ba, ba))))
        q = [a[i] + ba[i] * t for i in range(3)]
        return _len(_sub(p, q)) - prep[3]
    c, half = prep[1], prep[2]
    d = [abs(p[i] - c[i]) - half[i] for i in range(3)]
    outside = _len([max(v, 0.0) for v in d])
    return outside + min(max(d), 0.0)


def _figure_prepared(bundle, pose):
    return [_prepared(piece, pose)
            for piece in bundle.get("pieces") or []
            if piece.get("role", "figure") == "figure"]


def _prepared_sculpt(bundle, pose, crawl_phase=None):
    sculpt = bundle.get("sculpt") or {}
    phase = pose.get("index", 0) if crawl_phase is None \
        else crawl_phase
    return (sculpt.get("join_k") or 0.0,
            tuple((d["center"], d["radius"], d["depth"])
                  for d in sculpt.get("dents") or []),
            sculpt.get("lump_amp") or 0.0,
            sculpt.get("lump_freq") or 3.0,
            sculpt.get("crawl_amp") or 0.0, phase)


def _sdf_prepared(bundle, pose, figure, p,
                  crawl_phase=None, sculpt=None,
                  row=None):
    if sculpt is None:
        sculpt = _prepared_sculpt(bundle, pose, crawl_phase)
    k, dents, amp, freq, crawl, phase = sculpt
    d = None
    for prep in figure:
        kind = prep[0]
        if kind == "sphere":
            c = prep[1]
            dx, dy, dz = p[0] - c[0], p[1] - c[1], p[2] - c[2]
            pd = math.sqrt(dx * dx + dy * dy + dz * dz) \
                - prep[2]
        elif kind == "capsule":
            a, b = prep[1], prep[2]
            pa = (p[0] - a[0], p[1] - a[1], p[2] - a[2])
            ba = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
            t = max(0.0, min(1.0, _dot(pa, ba) /
                             max(1e-9, _dot(ba, ba))))
            q = [a[i] + ba[i] * t for i in range(3)]
            pd = _len(_sub(p, q)) - prep[3]
        else:
            c, half = prep[1], prep[2]
            dd = [abs(p[i] - c[i]) - half[i]
                  for i in range(3)]
            outside = _len([max(v, 0.0) for v in dd])
            pd = outside + min(max(dd), 0.0)
        if d is None:
            d = pd
        elif k <= 0:
            d = min(d, pd)
        else:
            h = max(0.0, min(1.0, 0.5 + 0.5 * (pd - d) / k))
            d = pd * (1.0 - h) + d * h - k * h * (1.0 - h)
    if d is None:
        raise ValueError("no figure pieces")
    for center, r, depth in dents:
        dist = _len(_sub(p, center))
        if dist < r:
            fall = 0.5 * (1.0 + math.cos(math.pi * dist / r))
            d += depth * fall
    if row is None:
        lump_b = math.sin(freq * 0.8 * p[1] - 1.3 * p[2])
        crawl_b = math.sin(7.0 * p[1] - 1.71 * phase)
    else:
        lump_b, crawl_b = row
    d += amp * math.sin(freq * p[0] + 1.7 * p[1]) * lump_b
    d += crawl * math.sin(9.0 * p[0] + 2.39 * phase) * crawl_b
    return d


def clayset_sdf(bundle, pose, p, crawl_phase=None):
    """مسافة موقعة إلى الشخصية المنحوتة عند p:
    وصلات ذائبة، ثم بصمات تدفع السطح للداخل
    ونتوءات/زحف حتميان يخشنانه. السالب داخل
    الصلصال."""
    return _sdf_prepared(bundle, pose,
                         _figure_prepared(bundle, pose), p,
                         crawl_phase)


def clayset_pose_at(bundle, t_s):
    """زمن إيقاف-حركة متدرج: وضعية ممسوكة،
    لا مزج أبدًا."""
    rate = (bundle.get("timing") or {}).get(
        "poses_per_second")
    poses = bundle.get("poses") or []
    if not poses or not rate:
        raise ValueError("poses/rate undeclared")
    index = int(math.floor(t_s * rate)) % len(poses)
    return {"t_s": t_s, "pose": index,
            "name": poses[index].get("name")}


def clayset_measure(bundle, pose):
    """تغطية الظل وصندوقه والتماس الأرضي على شبكة."""
    frame = bundle.get("frame") or {}
    x0, x1 = frame.get("x", [-2.0, 2.0])
    y0, y1 = frame.get("y", [0.0, 3.0])
    step = frame.get("step", 0.08)
    figure = _figure_prepared(bundle, pose)
    sculpt = _prepared_sculpt(bundle, pose)
    feet = [_prepared(pc, pose)
            for pc in bundle.get("pieces") or []
            if pc.get("name", "").startswith("foot")]
    inside, lowest, sx, sy = 0, None, 0.0, 0.0
    foot_lowest = None
    total = 0
    y = y0
    while y <= y1 + 1e-9:
        row = (math.sin(sculpt[3] * 0.8 * y - 1.3 * 0.0),
               math.sin(7.0 * y - 1.71 * sculpt[5]))
        x = x0
        while x <= x1 + 1e-9:
            total += 1
            if any(_prepared_sdf(pc, (x, y, 0.0)) < 0
                   for pc in feet):
                foot_lowest = y if foot_lowest is None \
                    else min(foot_lowest, y)
            if _sdf_prepared(bundle, pose, figure,
                             (x, y, 0.0), sculpt=sculpt,
                             row=row) < 0:
                inside += 1
                sx += x
                sy += y
                lowest = y if lowest is None else min(lowest, y)
            x += step
        y += step
    return {
        "coverage": round(inside / total, 6) if total else 0,
        "inside": inside, "samples": total,
        "lowest_y": None if lowest is None else round(lowest, 4),
        "foot_lowest_y": None if foot_lowest is None
        else round(foot_lowest, 4),
        "centroid": [round(sx / inside, 4),
                     round(sy / inside, 4)] if inside else None}


def clayset_crawl(bundle):
    """متوسط |إزاحة السطح| بين طوري زحف متتاليين."""
    pose = (bundle.get("poses") or [{}])[0]
    probes = bundle.get("crawl_probes") or []
    deltas = []
    for p in probes:
        a = clayset_sdf(bundle, pose, p, crawl_phase=0)
        b = clayset_sdf(bundle, pose, p, crawl_phase=1)
        deltas.append(abs(b - a))
    return {"mean": round(sum(deltas) / len(deltas), 6)
            if deltas else 0.0,
            "max": round(max(deltas), 6) if deltas else 0.0,
            "probes": len(deltas)}


def clayset_dent_depth(bundle):
    """بصمة مقاسة: sdf عند مركزها ناقص الحقل بلا بصمات."""
    sculpt = bundle.get("sculpt") or {}
    pose = (bundle.get("poses") or [{}])[0]
    bare = dict(bundle)
    bare["sculpt"] = dict(sculpt, dents=[])
    out = []
    for dent in sculpt.get("dents") or []:
        p = dent["center"]
        out.append(round(clayset_sdf(bundle, pose, p) -
                         clayset_sdf(bare, pose, p), 6))
    return out


def clayset_png_bytes(bundle):
    """ورقة تماس: ظل منحوت لكل وضعية."""
    from PIL import Image, ImageDraw
    poses = bundle.get("poses") or []
    cell_w, cell_h, label = 150, 190, 22
    img = Image.new("RGB", (cell_w * max(1, len(poses)),
                            cell_h + label), (238, 226, 205))
    draw = ImageDraw.Draw(img)
    draw.text((8, 5), "clayset %s 12 poses/s"
              % bundle.get("title"), fill=(60, 45, 35))
    frame = bundle.get("frame") or {}
    x0, x1 = frame.get("x", [-2.0, 2.0])
    y0, y1 = frame.get("y", [0.0, 3.0])
    clay = (176, 96, 72)
    for i, pose in enumerate(poses):
        figure = _figure_prepared(bundle, pose)
        sculpt = _prepared_sculpt(bundle, pose)
        ox = i * cell_w
        for py in range(cell_h):
            y = y1 - (y1 - y0) * py / cell_h
            row = (math.sin(sculpt[3] * 0.8 * y - 1.3 * 0.0),
                   math.sin(7.0 * y - 1.71 * sculpt[5]))
            for px in range(0, cell_w, 2):
                x = x0 + (x1 - x0) * px / cell_w
                d = _sdf_prepared(bundle, pose, figure,
                                  (x, y, 0.0), sculpt=sculpt,
                                  row=row)
                if d < 0:
                    shade = max(0.45, min(1.0, 1.0 + d * 0.9))
                    col = tuple(int(c * shade) for c in clay)
                    draw.rectangle([ox + px, label + py,
                                    ox + px + 1, label + py],
                                   fill=col)
        ground_py = label + cell_h - 1
        draw.line([ox, ground_py, ox + cell_w, ground_py],
                  fill=(120, 95, 70), width=2)
        draw.text((ox + 6, label + 4), str(pose.get("name")),
                  fill=(60, 45, 35))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def clayset_outputs(bundle):
    """ورقة + CSV وضعيات + مشهد، بصمات معادة."""
    stem = bundle.get("stem") or "project"
    return {
        "sheet": {"file": stem + "_sheet.png",
                  "hash": _clayset_hash(
                      clayset_png_bytes(bundle).hex())},
        "poses": {"file": stem + "_poses.csv",
                  "hash": _clayset_hash(
                      clayset_export_csv_text(bundle))},
        "scene": {"file": stem + ".clay.json",
                  "hash": _clayset_hash({
                      "pieces": bundle.get("pieces"),
                      "sculpt": bundle.get("sculpt"),
                      "poses": [p.get("name") for p in
                                bundle.get("poses") or []]})}}


def clayset_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    body = {"title": title,
            "pieces": len(bundle.get("pieces") or []),
            "poses": len(bundle.get("poses") or []),
            "coverage": [clayset_measure(bundle, p)["coverage"]
                         for p in bundle.get("poses") or []],
            "crawl": clayset_crawl(bundle),
            "outputs": {k: v["file"] for k, v in
                        clayset_outputs(bundle).items()}}
    body["compile_hash"] = _clayset_hash(body)
    return body


def _clayset_compile_bundle(b):
    return clayset_compile(b.get("title"), b)


def clayset_manifest_text(bundle):
    compiled = _clayset_compile_bundle(bundle)
    outputs = clayset_outputs(bundle)
    lines = ["clayset %s" % compiled["title"],
             "pieces %d poses %d crawl %.4f"
             % (compiled["pieces"], compiled["poses"],
                compiled["crawl"]["mean"])]
    for i, cov in enumerate(compiled["coverage"]):
        lines.append("pose %d coverage %.4f" % (i, cov))
    for kind in ("sheet", "poses", "scene"):
        lines.append("%s %s %s" % (kind,
                                   outputs[kind]["file"],
                                   outputs[kind]["hash"]))
    lines.append("compile %s" % compiled["compile_hash"])
    return "\n".join(lines) + "\n"


def clayset_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def clayset_export_csv_text(bundle):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["pose", "name", "coverage", "lowest_y",
                     "centroid_x", "centroid_y"])
    for i, pose in enumerate(bundle.get("poses") or []):
        m = clayset_measure(bundle, pose)
        writer.writerow([i, pose.get("name"), m["coverage"],
                         m["lowest_y"], m["centroid"][0],
                         m["centroid"][1]])
    return buf.getvalue()


def _clayset_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("clayset-invalid-input", "error",
            "clayset bundle must be a dict",
            "declare a clayset bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("clayset-board-undeclared", "error",
            "clayset name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("clayset-licence", "error",
            "licence %r is not contract-only "
            "(fournarin/claymation, MIT as Pen documented "
            "2026-12-12; stop-motion clay sculpted in "
            "code; house pattern contract-only, host "
            "three.js scene outside, no code, text, "
            "scene or drawing copied)" % (d.get("licence"),),
            "declare contract-only; no code copied",
            "licence")
    pieces = d.get("pieces") or []
    figure = [p for p in pieces
              if p.get("role", "figure") == "figure"]
    if len(figure) < 4:
        add("clayset-sculpt", "error",
            "%d figure pieces; a sculpted cast, "
            "not a blob" % len(figure),
            "sculpt at least four figure pieces", "sculpt")
    for piece in pieces:
        if piece.get("kind") not in CLAYSET_KINDS:
            add("clayset-sculpt", "error",
                "piece %r kind %r is not a "
                "signed-distance shape"
                % (piece.get("name"), piece.get("kind")),
                "use sphere, capsule or box", "sculpt")
    sculpt = d.get("sculpt") or {}
    k = sculpt.get("join_k")
    try:
        k_num = _clayset_num(k, "join_k")
    except ValueError as exc:
        add("clayset-sculpt", "error", str(exc),
            "declare a finite join_k", "sculpt")
        k_num = None
    if k_num is not None and not 0.02 <= k_num <= 0.4:
        add("clayset-sculpt", "error",
            "join_k %r; joins melt a little, "
            "they do not dissolve the figure" % k,
            "melt joins a little", "sculpt")
    if not (sculpt.get("lump_amp") or 0) > 0:
        add("clayset-sculpt", "error",
            "lump_amp %r; nothing is perfectly "
            "round" % sculpt.get("lump_amp"),
            "roughen the surface with lumps", "sculpt")
    dents = sculpt.get("dents") or []
    if len(dents) < 2:
        add("clayset-sculpt", "error",
            "%d thumb dents; hands touched this"
            % len(dents),
            "press at least two thumb dents", "sculpt")
    try:
        measured_dents = clayset_dent_depth(d)
    except (ValueError, TypeError, KeyError):
        measured_dents = []
    for dent, measured in zip(dents, measured_dents):
        if abs(measured - dent.get("depth", 0)) > 1e-6:
            add("clayset-sculpt", "error",
                "dent at %r measures %.4f, "
                "declared depth %r"
                % (dent.get("center"), measured,
                   dent.get("depth")),
                "ship the measured dent depth", "sculpt")
    for piece in pieces:
        mat = piece.get("material") or {}
        if piece.get("role") in CLAYSET_SHINY:
            continue
        if (mat.get("roughness") or 0) < 0.75 \
                or (mat.get("shine") or 0) > 0.25:
            add("clayset-material", "error",
                "piece %r roughness %r shine %r; "
                "plastic shine — clay is waxy and matte, "
                "only eyes and beads shine"
                % (piece.get("name"), mat.get("roughness"),
                   mat.get("shine")),
                "keep clay waxy and matte", "material")
    if not any(p.get("role") in CLAYSET_SHINY for p in pieces):
        add("clayset-material", "error",
            "no eye/bead piece; the one allowed "
            "shine is missing",
            "declare an eye or bead piece", "material")
    timing = d.get("timing") or {}
    if timing.get("poses_per_second") != 12:
        add("clayset-time", "error",
            "poses_per_second %r; stop-motion steps "
            "12 times a second"
            % timing.get("poses_per_second"),
            "step 12 poses a second", "time")
    if timing.get("interpolate"):
        add("clayset-time", "error",
            "interpolation declared; poses are held, "
            "not blended",
            "hold poses, never blend", "time")
    for probe in d.get("pose_probes") or []:
        try:
            got = clayset_pose_at(d, probe.get("t_s"))
        except (ValueError, TypeError):
            got = {"pose": None}
        if probe.get("pose") != got["pose"]:
            add("clayset-time", "error",
                "t=%ss shows pose %r, declared %r"
                % (probe.get("t_s"), got["pose"],
                   probe.get("pose")),
                "ship the recomputed pose probes", "time")
    if len(d.get("pose_probes") or []) < 3:
        add("clayset-time", "error",
            "fewer than 3 pose probes",
            "probe at least three times", "time")
    try:
        crawl = clayset_crawl(d)
    except (ValueError, TypeError, KeyError):
        crawl = {"mean": 0.0, "max": 0.0, "probes": 0}
    declared_crawl = d.get("crawl") or {}
    if declared_crawl.get("mean") != crawl["mean"] \
            or declared_crawl.get("max") != crawl["max"]:
        add("clayset-time", "error",
            "crawl declares %r, surface measures %r"
            % (declared_crawl, crawl),
            "ship the measured crawl", "time")
    if not 0 < crawl["mean"] <= 0.05:
        add("clayset-time", "error",
            "crawl mean %.4f; the surface crawls "
            "slightly, it does not swim" % crawl["mean"],
            "crawl slightly between poses", "time")
    stage = d.get("set") or {}
    if stage.get("backdrop") != "paper":
        add("clayset-set", "error",
            "backdrop %r; a miniature paper set"
            % stage.get("backdrop"),
            "use a paper backdrop", "set")
    if not 2500 <= (stage.get("key_kelvin") or 0) <= 4500:
        add("clayset-set", "error",
            "key_kelvin %r; a warm tabletop key"
            % stage.get("key_kelvin"),
            "light with a warm key", "set")
    band = stage.get("tiltshift_band") or []
    if len(band) != 2 or not 0 <= band[0] < band[1] <= 1:
        add("clayset-set", "error",
            "tiltshift_band %r; a sharp macro band "
            "inside the frame" % band,
            "declare a tilt-shift band", "set")
    if not (stage.get("grain") or 0) > 0:
        add("clayset-set", "error",
            "grain %r; a photographed miniature "
            "has grain" % stage.get("grain"),
            "declare grain", "set")
    elif stage["grain"] > 0.1:
        add("clayset-heavy-grain", "warning",
            "grain %s is heavy; it hides the clay "
            "surface the gate measures" % (stage["grain"],),
            "lighten the grain or accept the "
            "heavy-grained bundle", "set")
    poses = d.get("poses") or []
    if len(poses) < 4:
        add("clayset-contact", "error",
            "%d poses; a contact sheet, not a "
            "still" % len(poses),
            "declare at least four poses", "contact")
    try:
        measures = [clayset_measure(d, p) for p in poses]
    except (ValueError, TypeError, KeyError):
        measures = []
    for pose, m, declared in zip(poses, measures,
                                 d.get("measures") or []):
        if declared.get("coverage") != m["coverage"] \
                or declared.get("lowest_y") != m["lowest_y"] \
                or declared.get("foot_lowest_y") != \
                m["foot_lowest_y"]:
            add("clayset-contact", "error",
                "pose %r declares %r, grid "
                "measures %r" % (pose.get("name"), declared, m),
                "ship the grid measures", "contact")
        if m["foot_lowest_y"] is None \
                or m["foot_lowest_y"] > 0.12:
            add("clayset-contact", "error",
                "pose %r lowest foot at y=%r; a "
                "floating foot (a grounded prop does not "
                "count)" % (pose.get("name"),
                            m["foot_lowest_y"]),
                "ground the figure's feet", "contact")
        if not 0.05 <= m["coverage"] <= 0.6:
            add("clayset-contact", "error",
                "pose %r coverage %.3f; a frame "
                "that is too empty (or all clay)"
                % (pose.get("name"), m["coverage"]),
                "fill the frame measurably", "contact")
    host_licence = d.get("host_licence") or {}
    if host_licence.get("code") != "MIT":
        add("clayset-host-licence", "error",
            "host licence %r; contract is MIT"
            % host_licence,
            "keep the MIT contract separate", "licence")
    if host_licence.get("assets_bundled"):
        add("clayset-host-licence", "error",
            "model/texture assets bundled; the "
            "gate carries the contract, not the scene",
            "do not bundle assets", "licence")
    try:
        outputs = clayset_outputs(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("clayset-invalid-input", "error", str(exc),
            "declare a bundle outputs can hold", "ship")
        outputs = {}
    declared = d.get("outputs") or {}
    for kind in ("sheet", "poses", "scene"):
        got = declared.get(kind) or {}
        want = outputs.get(kind) or {}
        if got.get("file") != want.get("file"):
            add("clayset-ship", "error",
                "%s output %r, gate writes %r"
                % (kind, got.get("file"), want.get("file")),
                "write sheet + poses + scene", "ship")
        elif got.get("hash") != want.get("hash"):
            add("clayset-ship", "error",
                "%s hash does not recompute from "
                "the real bytes" % kind,
                "ship the recomputed output hashes", "ship")
    if d.get("renderer") not in CLAYSET_LOCAL:
        add("clayset-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "render locally", "local")
    for key in ("account", "telemetry", "api_key",
                "remote_asset"):
        if d.get(key):
            add("clayset-local", "error",
                "%s %r declared; local means local"
                % (key, d.get(key)),
                "drop account, telemetry, api key and "
                "remote asset", "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _clayset_compile_bundle(d)
    except (ValueError, TypeError, KeyError) as exc:
        add("clayset-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold",
            "ship")
        compiled = None
    if compiled is not None:
        facts = {"pieces": compiled["pieces"],
                 "poses": compiled["poses"],
                 "crawl_mean": compiled["crawl"]["mean"],
                 "compile_hash": compiled["compile_hash"],
                 "clayset_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("clayset-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["clayset_ready"] = False
        if complete:
            if rendered != compiled:
                add("clayset-rendered-mismatch", "error",
                    "rendered clayset compile differs "
                    "from clayset_compile output",
                    "ship clayset_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in CLAYSET_STATUSES:
        add("clayset-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("clayset-output-failed", "error",
            "clayset marked failed",
            "resculpt the set; do not ship", "ship")
    return findings, complete, verified, facts


def _clayset_evaluate(d):
    raw, complete, verified, facts = \
        _clayset_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "clayset-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "clayset-accept-unknown-code",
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


def _clayset_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("clayset bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "stem", "pieces",
            "poses", "sculpt", "timing", "set", "frame",
            "crawl_probes", "measures", "crawl",
            "pose_probes", "host_licence", "renderer",
            "account", "telemetry", "api_key",
            "remote_asset", "outputs", "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def clayset_plan(d):
    """تخطّط بوابة clayset: board/licence/title/
    stem/pieces/poses/sculpt/timing/set/
    host_licence/renderer + rendered/status/accepted.
    الجاهزية تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("clayset", _clayset_normalise,
                      _clayset_evaluate, d)


clayset_check = _gate_check_fn(
    "clayset", "a", _clayset_evaluate,
    "clayset_coverage",
    doc="تتحقق من قاموس :func:`clayset_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


clayset_report = _gate_report_fn(
    "clayset", clayset_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def clayset_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    clayset الخاصة (الكود ثم الشدة بين قوسين)."""
    result = clayset_check(plan)
    lines = ["clayset: %d error(s), %d warning(s), "
             "clayset_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["clayset_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"],
                                     f["severity"],
                                     f["message"]))
    return "\n".join(lines)


def clayset_coverage():
    """ضمانات clayset الثماني، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (القطع أشكال مسافة موقعة تذوب بوصلة
    smooth-min والنتوءات وبصمات الإبهام تكسر
    الكمال، الصلصال شمعي مطفي ولا يلمع إلا
    العيون والخرز، الوضعيات تتدرج 12 مرة في
    الثانية ممسوكة لا مستكملة والسطح يزحف
    قليلًا بين الوضعيات، مجموعة مصغرة بخلفية
    ورقية ومفتاح دافئ وشريط tilt-shift
    وحبيبات معلنة ومقاسة، الشخصية تلمس الأرض
    وتملأ الإطار قياسًا فلا قدم عائمة ولا
    إطار فارغ، عقد MIT وبلا ملف نموذج أو
    خامة أو مشهد مدمج أو منسوخ هنا، نحت
    وتوقيت وقياس محلية وبلا حساب ولا قياس
    ولا أصل بعيد)؛ مشهد three.js للمضيف
    (fournarin/claymation، MIT كما دوّنها
    القلم، عقد فقط) يبقى خارجًا."""
    return _gate_coverage(CLAYSET_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in CLAYSET_GUARANTEES])


def _handler(payload):
    """حكم film.clayset على حزمة معلنة.

    بحمولة فيها title وpieces بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("clayset needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("pieces") is None:
            raise ValueError(
                "clayset needs rendered, or title+pieces")
        bundle["rendered"] = _clayset_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = clayset_report(clayset_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة صلصال إيقاف-حركة منحوت بالكود: القطع أشكال مسافة موقعة تذوب بوصلة smooth-min والنتوءات وبصمات الإبهام تكسر الكمال فلا شيء دائري تمامًا، والصلصال شمعي مطفي ولا يلمع إلا العيون والخرز، والوضعيات تتدرج 12 مرة في الثانية ممسوكة لا مستكملة والسطح يزحف قليلًا بين الوضعيات، ومجموعة مصغرة بخلفية ورقية ومفتاح دافئ وشريط tilt-shift وحبيبات معلنة ومقاسة، والشخصية تلمس الأرض وتملأ الإطار قياسًا فلا قدم عائمة ولا إطار فارغ، وعقد MIT وبلا ملف نموذج أو خامة أو مشهد مدمج أو منسوخ هنا، ونحت وتوقيت وقياس محلية وبلا حساب ولا قياس عن بُعد ولا أصل بعيد، والتجميع يُشحن حرفيًا مبصومًا وورقة تماس PNG وبيان وتصدير JSON وCSV قبل الشحن (clayset sculpt material time set contact licence local ship stop-motion signed-distance thumb dent crawl)',
        'board{name}, licence, title, stem, pieces, poses, sculpt, timing, set, frame, crawl_probes, measures, crawl, pose_probes, host_licence, renderer, account, telemetry, api_key, remote_asset, outputs, compile_hash, rendered? | title+pieces, accepted?'),
}


def clayset_demo_bundle():
    matte = {"roughness": 0.9, "shine": 0.08}
    shiny = {"roughness": 0.15, "shine": 0.9}
    pieces = [
        {"name": "body", "kind": "sphere", "role": "figure",
         "center": [0, 0.85, 0], "radius": 0.62,
         "material": dict(matte)},
        {"name": "head", "kind": "sphere", "role": "figure",
         "center": [0, 1.85, 0], "radius": 0.45,
         "material": dict(matte)},
        {"name": "arm_l", "kind": "capsule", "role": "figure",
         "a": [-0.5, 1.15, 0], "b": [-1.05, 0.75, 0],
         "radius": 0.16, "material": dict(matte)},
        {"name": "arm_r", "kind": "capsule", "role": "figure",
         "a": [0.5, 1.15, 0], "b": [1.05, 0.75, 0],
         "radius": 0.16, "material": dict(matte)},
        {"name": "foot_l", "kind": "sphere", "role": "figure",
         "center": [-0.32, 0.18, 0], "radius": 0.22,
         "material": dict(matte)},
        {"name": "foot_r", "kind": "sphere", "role": "figure",
         "center": [0.32, 0.18, 0], "radius": 0.22,
         "material": dict(matte)},
        {"name": "eye_l", "kind": "sphere", "role": "eye",
         "center": [-0.16, 1.95, 0.4], "radius": 0.07,
         "material": dict(shiny)},
        {"name": "eye_r", "kind": "sphere", "role": "eye",
         "center": [0.16, 1.95, 0.4], "radius": 0.07,
         "material": dict(shiny)},
        {"name": "ball", "kind": "sphere", "role": "figure",
         "center": [1.25, 0.3, 0], "radius": 0.3,
         "material": dict(matte)},
        {"name": "backdrop", "kind": "box", "role": "set",
         "center": [0, 1.5, -0.9], "half": [2.0, 1.5, 0.05],
         "material": dict(matte)}]
    poses = []
    for i in range(6):
        lift = [0.0, 0.35, 0.6, 0.6, 0.35, 0.0][i]
        poses.append({
            "name": "wave%d" % i, "index": i,
            "offsets": {"head": [0.03 * math.sin(i), 0, 0]},
            "offsets_b": {"arm_r": [0.1 * lift, lift, 0]}})
    bundle = {
        "board": {"name": "clayset-harbour-demo"},
        "licence": "contract-only",
        "title": "clayset-harbour-demo",
        "stem": "clay/harbour-wave",
        "pieces": pieces, "poses": poses,
        "sculpt": {"join_k": 0.12, "lump_amp": 0.012,
                   "lump_freq": 3.0, "crawl_amp": 0.008,
                   "dents": [
                       {"center": [0.45, 1.0, 0.35],
                        "radius": 0.3, "depth": 0.05},
                       {"center": [-0.3, 2.1, 0.3],
                        "radius": 0.25, "depth": 0.04},
                       {"center": [1.25, 0.55, 0.15],
                        "radius": 0.22, "depth": 0.035}]},
        "timing": {"poses_per_second": 12,
                   "interpolate": False},
        "set": {"backdrop": "paper", "key_kelvin": 3200,
                "tiltshift_band": [0.3, 0.75], "grain": 0.04},
        "frame": {"x": [-2.0, 2.0], "y": [0.0, 3.0],
                  "step": 0.08},
        "crawl_probes": [[0.62, 0.85, 0], [0, 2.3, 0],
                         [-0.62, 0.85, 0], [1.25, 0.6, 0],
                         [0.45, 1.4, 0]],
        "host_licence": {"code": "MIT",
                         "assets_bundled": False},
        "renderer": "clayset-local",
        "account": None, "telemetry": None,
        "api_key": None, "remote_asset": None}
    bundle["measures"] = [
        {k: clayset_measure(bundle, p)[k]
         for k in ("coverage", "lowest_y",
                   "foot_lowest_y")} for p in poses]
    bundle["crawl"] = {k: clayset_crawl(bundle)[k]
                       for k in ("mean", "max")}
    bundle["pose_probes"] = [
        {"t_s": t, "pose": clayset_pose_at(bundle, t)["pose"]}
        for t in (0.0, 0.09, 0.25, 0.51)]
    bundle["outputs"] = clayset_outputs(bundle)
    compiled = _clayset_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
