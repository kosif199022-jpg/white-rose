"""
بوابة عقد صورة ثابتة طبقات تتنفس وترمش وتتدفق،
تُصدَّر صادقة الإطارات (film.silkmesh).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``silkmesh`` في القلم الحي: محرك متصفح بلا
SDK يحرك رسمة شفافة متعددة الطبقات بشبكات مثلثات
مقسّمة لكل طبقة وتشويه تدفق منحني سلس (أوضاع
خصلة/خطي/صلب) ورمش عين جراحي وتنفس صدر معزول
ورسم دبابيس وأوزان، وتصدير فيديو 60 إطارًا
WYSIWYG، مع خط QA من ثلاث جولات. هنا تُعاد
حسابات ترتيب الطبقات وأعداد رؤوس/مثلثات الشبكات
وأوزان الدبابيس وتوقيت الرمش/التنفس وعدد إطارات
التصدير وجولات QA محليًا، وتُصيَّر لوحة الشبكات
محليًا. نموذج jeffstudio-dev/Jeff-live2d مدروس
منها (MIT كما دوّنها القلم في مسح الاكتشاف
run 223؛ عقد فقط، محرك المضيف وتوليد طبقاته
واعتماداته خارجًا، والتوليد غير مطلوب أبدًا —
الطبقات معلنة محلية غير مدفوعة) — لا كود ولا نص
مضمّن، ولا يُدّعى أن المضيف شُغّل. (بحث silkmesh
في ملفات .md بمجلد القلم لم يجد توثيقًا إضافيًا؛
التوثيق المعتمد هنا هو ما دوّنه القلم في وحدة
البوابة نفسها.)

الفرق عن القدرات القريبة (تحقّق: لا مكافئ
مسجّل؛ بحث silkmesh في white_rose لم يجد
شيئًا): ``film.layerrig`` رسمة واحدة مقسّمة
تجهيزًا بفيزيمات و``film.conformrig`` تجهيز
متماثل على كل وقت تشغيل؛ silkmesh تحكم أن
صورة طبقات ثابتة تتشوه بسلاسة وتُصدَّر بكامل
معدل الإطارات.

- :func:`silkmesh_mesh_counts` أعداد شبكة معادة.
- :func:`silkmesh_layer_hash` بصمة هوية طبقة.
- :func:`silkmesh_model_hash` بصمة نموذج معادة.
- :func:`silkmesh_layer_rows` صفوف طبقات معادة.
- :func:`silkmesh_motion_rows` صفوف حركة معادة.
- :func:`silkmesh_compile` تجميع الجلسة وحكمها.
- :func:`silkmesh_png_bytes` لوحة الشبكات.
- :func:`silkmesh_svg_text` ملخص SVG.
- :func:`silkmesh_manifest_text` بيان الطبقات.
- :func:`silkmesh_export_json_text` تصدير JSON.
- :func:`silkmesh_export_csv_text` تصدير CSV.
البوابة ``silkmesh_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, layers,
session, width, height, rendered, status,
accepted} بعشر ضمانات. الإعفاءات بكود دقيق + سبب.
الفحص مربوط بمصنع ``gate_check_fn`` المشترك،
ومساعدا العدد والبصمة مربوطان بالمشترك (طيّ
تدقيق 210). تحذير واحد خاص بالوردة: وقت تشغيل
أثقل من 64 كيلوبايت يحذّر (القلم لا تحذير عنده؛
موثّق، ولا يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف jeffstudio-dev/Jeff-live2d (MIT
كما دوّنها القلم، عقد فقط) ومحركه وتوليد طبقاته
واعتماداته تبقى خارجًا؛ البوابة تحسب وتصيّر
وتحكم هنا محليًا.
"""
import csv
import hashlib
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

CAPABILITY = "film.silkmesh"

SILKMESH_GUARANTEES = (
    ("declared", "title and contract-only licence declared; "
     "a claimed non-contract licence blocks"),
    ("layers", "at least eight transparent layers with "
     "unique names, known roles and strictly rising z"),
    ("mesh", "every layer carries a subdivided triangle "
     "mesh whose vertex and triangle counts recompute"),
    ("pins", "pin-and-weight painting: pins inside the "
     "layer, weights in (0,1], strand/linear/rigid modes"),
    ("motion", "blink and breath are procedural with sane "
     "periods; blink closes briefly, breath stays subtle"),
    ("flow", "spline flow amplitude and wavelength keep "
     "deformation smooth, never tearing the mesh"),
    ("export", "60 fps WYSIWYG export whose frame count "
     "recomputes from duration and fps"),
    ("qa", "three QA rounds, each with checks, all passed"),
    ("local", "zero-dependency local unpaid runtime, "
     "permissive licence, model hash recomputes"),
    ("ship", "the compile is shipped verbatim and hashed"))
SILKMESH_STATUSES = ("completed", "failed")
SILKMESH_MAX_ITEMS = 65536
SILKMESH_LICENCES = ("MIT", "Apache-2.0", "BSD-3-Clause",
                     "free")
SILKMESH_ROLES = ("back-hair", "body", "clothes", "face",
                  "eyes", "brows", "mouth", "front-hair",
                  "accessory", "background")
SILKMESH_MODES = ("strand", "linear", "rigid")
SILKMESH_FORMATS = ("mp4", "webm")


_silkmesh_num = _gate_num_finite_named
_silkmesh_hash = _gate_hash

def silkmesh_mesh_counts(cols, rows):
    """Recomputed (vertices, triangles) of a subdivided
    grid mesh."""
    cols, rows = int(cols), int(rows)
    return cols * rows, max(0, (cols - 1) * (rows - 1) * 2)


def silkmesh_layer_hash(layer):
    la = layer if isinstance(layer, dict) else {}
    return _silkmesh_hash({k: la.get(k) for k in
                  ("name", "role", "z", "transparent",
                   "mesh")})


def silkmesh_model_hash(title, layers):
    return _silkmesh_hash({"title": str(title or ""),
                  "layers": [silkmesh_layer_hash(l)
                             for l in layers or []]})


def silkmesh_layer_rows(layers):
    rows = []
    for la in layers or []:
        if not isinstance(la, dict):
            continue
        mesh = la.get("mesh") \
            if isinstance(la.get("mesh"), dict) else {}
        try:
            verts, tris = silkmesh_mesh_counts(
                mesh.get("cols") or 0, mesh.get("rows") or 0)
        except (TypeError, ValueError):
            verts, tris = 0, 0
        rows.append({
            "name": str(la.get("name") or ""),
            "role": str(la.get("role") or ""),
            "z": la.get("z"),
            "mode": str(mesh.get("mode") or ""),
            "vertices": verts, "triangles": tris,
            "pins": len([p for p in mesh.get("pins") or []
                         if isinstance(p, dict)]),
            "hash": silkmesh_layer_hash(la)})
    return rows


def silkmesh_motion_rows(session):
    """Recomputed blink/breath schedule over the export
    duration: blink count and breath cycles."""
    se = session if isinstance(session, dict) else {}
    motion = se.get("motion") \
        if isinstance(se.get("motion"), dict) else {}
    export = se.get("export") \
        if isinstance(se.get("export"), dict) else {}
    try:
        duration = _silkmesh_num(export.get("duration_s"), "duration")
    except (ValueError, TypeError):
        duration = 0.0
    out = []
    for kind in ("blink", "breath"):
        spec = motion.get(kind) \
            if isinstance(motion.get(kind), dict) else {}
        try:
            period = _silkmesh_num(spec.get("period_s"), "period")
        except (ValueError, TypeError):
            period = 0.0
        out.append({"kind": kind, "period_s": period,
                    "cycles": int(duration // period)
                    if period > 0 else 0})
    return out


def silkmesh_compile(title, layers, session=None,
                     width=540, height=960):
    """Compile one silkmesh session: layers, meshes, pins,
    procedural motion, flow, export, QA, local runtime."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    if not isinstance(layers, list) or not layers:
        raise ValueError("layers must be a non-empty list")
    if len(layers) > SILKMESH_MAX_ITEMS:
        raise ValueError("too many layers")
    width = int(_silkmesh_num(width, "width"))
    height = int(_silkmesh_num(height, "height"))
    if width < 90 or height < 160 \
            or abs(width * 16 - height * 9) > 16:
        raise ValueError("frame must be 9:16, at least 90x160")
    se = session if isinstance(session, dict) else {}

    layers_p, mesh_p, pins_p = [], [], []
    rows = silkmesh_layer_rows(layers)
    names = [r["name"] for r in rows]
    if len(rows) < 8 or not all(names) \
            or len(names) != len(set(names)):
        layers_p.append("bad-layers")
    zs = []
    for la, row in zip([l for l in layers
                        if isinstance(l, dict)], rows):
        if row["role"] not in SILKMESH_ROLES:
            layers_p.append("bad-role:" + row["name"])
        if la.get("transparent") is not True:
            layers_p.append("not-transparent:" + row["name"])
        try:
            zs.append(_silkmesh_num(la.get("z"), "z"))
        except (ValueError, TypeError):
            layers_p.append("bad-z:" + row["name"])
        mesh = la.get("mesh") \
            if isinstance(la.get("mesh"), dict) else {}
        try:
            cols = int(_silkmesh_num(mesh.get("cols"), "cols"))
            rws = int(_silkmesh_num(mesh.get("rows"), "rows"))
            sane = 2 <= cols <= 64 and 2 <= rws <= 64
        except (ValueError, TypeError):
            sane = False
        if not sane or row["triangles"] <= 0:
            mesh_p.append("bad-mesh:" + row["name"])
        if row["mode"] not in SILKMESH_MODES:
            pins_p.append("bad-mode:" + row["name"])
        pins = [p for p in mesh.get("pins") or []
                if isinstance(p, dict)]
        if row["mode"] != "rigid" and not pins:
            pins_p.append("no-pins:" + row["name"])
        for pin in pins:
            try:
                x = _silkmesh_num(pin.get("x"), "x")
                y = _silkmesh_num(pin.get("y"), "y")
                w = _silkmesh_num(pin.get("weight"), "weight")
                ok = 0.0 <= x <= 1.0 and 0.0 <= y <= 1.0 \
                    and 0.0 < w <= 1.0
            except (ValueError, TypeError):
                ok = False
            if not ok:
                pins_p.append("bad-pin:" + row["name"])
    if zs != sorted(zs) or len(zs) != len(set(zs)):
        layers_p.append("z-not-rising")
    roles = {r["role"] for r in rows}
    for needed in ("face", "eyes", "mouth", "body"):
        if needed not in roles:
            layers_p.append("missing-role:" + needed)
    modes = {r["mode"] for r in rows}
    if "strand" not in modes:
        pins_p.append("no-strand-layer")

    motion = se.get("motion") \
        if isinstance(se.get("motion"), dict) else {}
    motion_p = []
    blink = motion.get("blink") \
        if isinstance(motion.get("blink"), dict) else {}
    breath = motion.get("breath") \
        if isinstance(motion.get("breath"), dict) else {}
    try:
        bp = _silkmesh_num(blink.get("period_s"), "blink period")
        bc = _silkmesh_num(blink.get("close_s"), "blink close")
        blink_ok = 1.5 <= bp <= 8.0 and 0.05 <= bc <= 0.5 \
            and bc < bp / 4.0
    except (ValueError, TypeError):
        blink_ok = False
    if not blink_ok:
        motion_p.append("bad-blink")
    try:
        rp = _silkmesh_num(breath.get("period_s"), "breath period")
        ra = _silkmesh_num(breath.get("amp"), "breath amp")
        breath_ok = 2.0 <= rp <= 8.0 and 0.0 < ra <= 0.05
    except (ValueError, TypeError):
        breath_ok = False
    if not breath_ok:
        motion_p.append("bad-breath")
    if breath.get("isolated") is not True:
        motion_p.append("breath-not-isolated")

    flow = motion.get("flow") \
        if isinstance(motion.get("flow"), dict) else {}
    flow_p = []
    try:
        amp = _silkmesh_num(flow.get("amp"), "flow amp")
        wave = _silkmesh_num(flow.get("wavelength"), "wavelength")
        # Smoothness: slope amp*2pi/wavelength stays < 1 so
        # neighbouring vertices never fold over each other.
        flow_ok = 0.0 < amp <= 0.2 and wave > 0 \
            and amp * 2.0 * math.pi / wave < 1.0
    except (ValueError, TypeError):
        flow_ok = False
    if not flow_ok:
        flow_p.append("flow-tears-mesh")

    export = se.get("export") \
        if isinstance(se.get("export"), dict) else {}
    export_p = []
    try:
        fps = _silkmesh_num(export.get("fps"), "fps")
        duration = _silkmesh_num(export.get("duration_s"), "duration")
        frames = int(_silkmesh_num(export.get("frames"), "frames"))
        export_ok = fps == 60.0 and duration > 0 \
            and frames == int(round(duration * fps))
    except (ValueError, TypeError):
        fps, duration, frames, export_ok = 0, 0, 0, False
    if not export_ok:
        export_p.append("bad-export-frames")
    if str(export.get("format") or "") not in SILKMESH_FORMATS:
        export_p.append("bad-export-format")
    if export.get("wysiwyg") is not True:
        export_p.append("not-wysiwyg")

    qa = [q for q in se.get("qa") or [] if isinstance(q, dict)]
    qa_p = []
    if len(qa) != 3 or [q.get("round") for q in qa] != [1, 2, 3]:
        qa_p.append("qa-not-three-rounds")
    for rnd in qa:
        checks = [str(c or "") for c in rnd.get("checks") or []]
        if not checks or not all(checks) \
                or rnd.get("passed") is not True:
            qa_p.append("qa-round-failed:%s" % rnd.get("round"))

    local_p = []
    runtime = se.get("runtime") \
        if isinstance(se.get("runtime"), dict) else {}
    if runtime.get("local") is not True or runtime.get("paid"):
        local_p.append("runtime-not-local-unpaid")
    if runtime.get("dependencies") != 0:
        local_p.append("runtime-has-dependencies")
    try:
        size = _silkmesh_num(runtime.get("size_kb"), "size")
        if not 0 < size <= 128:
            local_p.append("runtime-too-big")
    except (ValueError, TypeError):
        local_p.append("runtime-too-big")
    if str(runtime.get("licence") or "") not in SILKMESH_LICENCES:
        local_p.append("bad-licence")
    if str(se.get("model_sha256") or "") != \
            silkmesh_model_hash(title, layers):
        local_p.append("model-hash-mismatch")

    problems = {"layers": sorted(set(layers_p)),
                "mesh": sorted(set(mesh_p)),
                "pins": sorted(set(pins_p)),
                "motion": sorted(set(motion_p)),
                "flow": sorted(set(flow_p)),
                "export": sorted(set(export_p)),
                "qa": sorted(set(qa_p)),
                "local": sorted(set(local_p))}
    motion_rows = silkmesh_motion_rows(se)
    stats = {"layers": len(rows),
             "vertices": sum(r["vertices"] for r in rows),
             "triangles": sum(r["triangles"] for r in rows),
             "pins": sum(r["pins"] for r in rows),
             "fps": fps, "frames": frames,
             "blinks": motion_rows[0]["cycles"],
             "breaths": motion_rows[1]["cycles"],
             "qa_rounds": len(qa),
             "problems": problems,
             "silk_ready": not any(problems.values())}
    body = {"kind": "silkmesh-compile", "title": str(title),
            "width": width, "height": height,
            "layers": layers, "session": se,
            "layer_rows": rows, "motion_rows": motion_rows,
            "stats": stats}
    body["render_sha256"] = hashlib.sha256(
        silkmesh_png_bytes(title, layers, session, width,
                           height, _compiled=body)).hexdigest()
    body["sha256"] = _silkmesh_hash(body)
    return body


def silkmesh_png_bytes(title, layers, session=None,
                       width=540, height=960, _compiled=None):
    """Render the mesh board: one row per layer with its
    mode, mesh size and pin count."""
    from PIL import Image, ImageDraw
    body = _compiled or silkmesh_compile(
        title, layers, session, width, height)
    img = Image.new("RGB", (720, 900), (16, 14, 22))
    draw = ImageDraw.Draw(img)
    draw.text((20, 14), "silkmesh %s" % body["title"],
              fill=(255, 255, 255))
    st = body["stats"]
    for i, row in enumerate(body["layer_rows"][:12]):
        y = 48 + i * 54
        draw.rectangle([20, y, 700, y + 46],
                       fill=(64, 46, 110),
                       outline=(240, 240, 240))
        draw.text((28, y + 4),
                   "%s (%s) z %s %s"
                   % (row["name"], row["role"], row["z"],
                      row["mode"]),
                   fill=(255, 255, 255))
        draw.text((28, y + 24),
                   "verts %d tris %d pins %d"
                   % (row["vertices"], row["triangles"],
                      row["pins"]),
                   fill=(235, 215, 255))
    draw.text((20, 720),
              "layers %d tris %d frames %d"
              % (st["layers"], st["triangles"], st["frames"]),
              fill=(255, 220, 120))
    draw.text((20, 750),
              "blinks %d breaths %d qa %d"
              % (st["blinks"], st["breaths"], st["qa_rounds"]),
              fill=(160, 255, 200))
    draw.text((20, 780), "silk_ready %s" % st["silk_ready"],
              fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _silkmesh_args(d):
    return (d.get("title"), d.get("layers"),
            d.get("session"),
            d.get("width", 540), d.get("height", 960))


def silkmesh_svg_text(title, layers, session=None, **kw):
    proof = silkmesh_compile(title, layers, session, **kw)
    bars = []
    for i, row in enumerate(proof["layer_rows"]):
        bars.append(
            '<rect x="20" y="%d" width="%d" height="18" '
            'fill="#40306e"/><text x="20" y="%d" '
            'font-size="13">%s %s tris %d</text>'
            % (30 + i * 30, min(600, row["triangles"]),
               44 + i * 30, row["name"], row["mode"],
               row["triangles"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="640" height="%d">%s<text x="20" y="%d" '
            'font-size="14">layers %d ready %s</text></svg>'
            % (70 + 30 * len(bars), "".join(bars),
               60 + 30 * len(bars), proof["stats"]["layers"],
               proof["stats"]["silk_ready"]))


def silkmesh_manifest_text(title, layers, session=None, **kw):
    proof = silkmesh_compile(title, layers, session, **kw)
    st = proof["stats"]
    lines = ["silkmesh %s" % title,
             "layers %d tris %d frames %d"
             % (st["layers"], st["triangles"], st["frames"]),
             "blinks %d breaths %d qa %d"
             % (st["blinks"], st["breaths"], st["qa_rounds"]),
             "ready %s render %s sha256 %s"
             % (st["silk_ready"], proof["render_sha256"],
                proof["sha256"])]
    return "\n".join(lines) + "\n"


def silkmesh_export_json_text(title, layers, session=None,
                              **kw):
    return json.dumps(silkmesh_compile(
        title, layers, session, **kw),
        indent=2, sort_keys=True) + "\n"


def silkmesh_export_csv_text(title, layers, session=None,
                             **kw):
    proof = silkmesh_compile(title, layers, session, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["name", "role", "z", "mode",
                     "vertices", "triangles", "pins"])
    for row in proof["layer_rows"]:
        writer.writerow([row["name"], row["role"], row["z"],
                         row["mode"], row["vertices"],
                         row["triangles"], row["pins"]])
    return buf.getvalue()


def _silkmesh_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("silkmesh-invalid-input", "error",
            "silkmesh bundle must be a dict",
            "declare a silkmesh bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("silkmesh-board-undeclared", "error",
            "silkmesh name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("silkmesh-licence", "error",
            "licence %r is not contract-only "
            "(jeffstudio-dev/Jeff-live2d, MIT verified; "
            "layered still, mesh deformation, blink/breath, "
            "60 fps export; house pattern contract-only, "
            "host engine and layer generation outside, no "
            "code or text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = silkmesh_compile(*_silkmesh_args(d))
    except (ValueError, TypeError) as exc:
        add("silkmesh-invalid-input", "error", str(exc),
            "declare layers the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"layers": st["layers"],
                 "triangles": st["triangles"],
                 "pins": st["pins"], "frames": st["frames"],
                 "blinks": st["blinks"],
                 "breaths": st["breaths"],
                 "silk_ready": st["silk_ready"]}
        labels = {
            "layers": ("silkmesh-layers",
                       "eight-plus transparent layers, "
                       "rising z, face/eyes/mouth/body"),
            "mesh": ("silkmesh-mesh",
                     "subdivided meshes, counts recomputed"),
            "pins": ("silkmesh-pins",
                     "pins in-layer, weights in (0,1], "
                     "known modes, a strand layer"),
            "motion": ("silkmesh-motion",
                       "sane blink/breath, isolated chest"),
            "flow": ("silkmesh-flow",
                     "flow slope below one, no tearing"),
            "export": ("silkmesh-export",
                       "60 fps WYSIWYG, frames recomputed"),
            "qa": ("silkmesh-qa",
                   "three QA rounds, all passed"),
            "local": ("silkmesh-local",
                      "zero-dependency local unpaid "
                      "runtime, hash recomputed")}
        for key, (code, fix) in labels.items():
            if st["problems"][key]:
                add(code, "error",
                    "%s problems %s"
                    % (key, st["problems"][key]),
                    fix, key)
        session = d.get("session") \
            if isinstance(d.get("session"), dict) else {}
        runtime = session.get("runtime") \
            if isinstance(session.get("runtime"), dict) \
            else {}
        try:
            heavy = _silkmesh_num(
                runtime.get("size_kb"), "size") > 64
        except (ValueError, TypeError):
            heavy = False
        if heavy:
            add("silkmesh-heavy-runtime", "warning",
                "runtime is heavier than 64 KB; the "
                "zero-SDK lightness is at risk",
                "shrink the runtime or accept the "
                "heavier bundle", "local")
        if complete:
            if rendered != proof:
                add("silkmesh-rendered-mismatch", "error",
                    "rendered silkmesh compile differs from "
                    "silkmesh_compile output",
                    "ship silkmesh_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SILKMESH_STATUSES:
        add("silkmesh-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("silkmesh-output-failed", "error",
            "silkmesh marked failed",
            "recompile the still; do not ship")
    return findings, complete, verified, facts


def _silkmesh_evaluate(d):
    raw, complete, verified, facts = _silkmesh_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "silkmesh-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "silkmesh-accept-unknown-code",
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



def _silkmesh_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("silkmesh bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "layers",
            "session")}
    out.update({"width": d.get("width", 540),
                "height": d.get("height", 960),
                "rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def silkmesh_plan(d):
    """تخطّط بوابة silkmesh: board/licence/title/layers/session +
    width/height/rendered/status/accepted. الجاهزية
    تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("silkmesh", _silkmesh_normalise,
                      _silkmesh_evaluate, d)


silkmesh_check = _gate_check_fn(
    "silkmesh", "a", _silkmesh_evaluate,
    "silkmesh_coverage",
    doc="تتحقق من قاموس :func:`silkmesh_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


silkmesh_report = _gate_report_fn(
    "silkmesh", silkmesh_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def silkmesh_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة silkmesh
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = silkmesh_check(plan)
    lines = ["silkmesh: %d error(s), %d warning(s), "
             "silkmesh_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["silkmesh_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def silkmesh_coverage():
    """ضمانات silkmesh العشر، كلها مفروضة، مع تغطية
    خط صادقة: الوردة البيضاء تعيد الحساب بنفسها
    (طبقات شفافة صاعدة z، شبكات مقسّمة بأعداد
    معادة، دبابيس وأوزان داخل الطبقة، رمش وتنفس
    سليمان، تدفق سلس لا يمزق، تصدير 60 إطارًا
    بعدد معاد، ثلاث جولات QA ناجحة، وقت تشغيل
    محلي بلا اعتمادات وبصمة معادة)؛ محرك المضيف
    وتوليد طبقاته واعتماداته (MIT كما دوّنها
    القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(SILKMESH_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in SILKMESH_GUARANTEES])


def _handler(payload):
    """حكم film.silkmesh على حزمة معلنة.

    بحمولة فيها title وlayers بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("silkmesh needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("layers") is None:
            raise ValueError(
                "silkmesh needs rendered, or "
                "title+layers")
        bundle["rendered"] = silkmesh_compile(
            bundle["title"], bundle["layers"],
            bundle.get("session"),
            bundle.get("width", 540),
            bundle.get("height", 960))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = silkmesh_report(silkmesh_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد صورة ثابتة طبقات تتنفس وترمش وتتدفق وتُصدَّر صادقة الإطارات: ثماني طبقات شفافة على الأقل بأسماء فريدة وأدوار معروفة وz صاعد بصرامة، وكل طبقة شبكة مثلثات مقسّمة أعداد رؤوسها ومثلثاتها معاد حسابها، ورسم دبابيس وأوزان داخل الطبقة بأوزان في (0,1] وأوضاع خصلة وخطي وصلب، ورمش وتنفس إجرائيان بدورات سليمة رمش يغلق باختصار وتنفس خفيف، وسعة تدفق منحني وطول موجته يبقيان التشويه سلسًا لا يمزق الشبكة أبدًا، وتصدير 60 إطارًا WYSIWYG عدد إطاراته معاد حسابه من المدة والمعدل، وثلاث جولات QA كلها بفحوص وكلها ناجحة، ووقت تشغيل محلي غير مدفوع بلا اعتمادات برخصة متساهلة وبصمة نموذج معاد حسابها، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (silkmesh layered still mesh pins blink breath flow 60 fps export qa ship auditable)',
        'board{name}, licence, title, layers, session?, width?, height?, rendered? | title+layers, accepted?'),
}
