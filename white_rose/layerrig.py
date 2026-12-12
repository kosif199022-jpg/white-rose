"""
بوابة عقد رسمة واحدة مقسّمة طبقات ومجهّزة شخصية
2.5D حية (film.layerrig).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``layerrig`` في القلم الحي: عدّة مفتوحة
المصدر تحوّل رسمة واحدة إلى شخصية 2.5D — تقسّم
الفن طبقات وتجهّزها شبكات متحركة بفيزياء شعر
وتعبيرات ومزامنة شفاه (21 فيزيمة) ورمش ونظر،
وتعليقات مراجعة مثبّتة على أجزاء النموذج، وكل
شيء يعمل محليًا فلا تغادر الكاميرا والميكروفون
الجهاز أبدًا. هنا تُعاد حسابات بصمات هوية
الطبقات وأوزان ربط الشبكة ومجاميعها ومديات
فيزياء الشعر وحالات الوجه وخريطة الفيزيمات الـ21
والتعليقات المثبّتة وبصمة النموذج محليًا،
وتُصيَّر لوحة الطبقات محليًا. نموذج
hyperlogue/catchlight مدروس منها (MIT /
Apache-2.0 حسب قائمة البحث كما دوّنها القلم في
مسح الاكتشاف run 221؛ عقد فقط، تقسيم/توليد صور
المضيف وتتبّع وجهه وأوقات تشغيله واعتماداته
خارجًا) — لا كود ولا نص مضمّن، ولا يُدّعى أن
المضيف شُغّل. (بحث layerrig في ملفات .md بمجلد
القلم لم يجد توثيقًا إضافيًا؛ التوثيق المعتمد
هنا هو ما دوّنه القلم في وحدة البوابة نفسها.)

الفرق عن القدرات القريبة (تحقّق: لا مكافئ مسجّل؛
بحث layerrig في white_rose لم يجد شيئًا):
``film.toonpose`` تحكم على مفاتيح وضعية
و``film.motionstack`` على طبقات حركة؛ layerrig
تحكم على التجهيز المبني من رسمة واحدة قبل
تحريكه.

- :func:`layerrig_layer_hash` بصمة هوية طبقة.
- :func:`layerrig_model_hash` بصمة نموذج معاد حسابها.
- :func:`layerrig_mesh_rows` صفوف شبكة معاد حسابها.
- :func:`layerrig_viseme_rows` صفوف فيزيمات قانونية.
- :func:`layerrig_compile` تجميع الجلسة وحكمها.
- :func:`layerrig_png_bytes` لوحة الطبقات.
- :func:`layerrig_svg_text` ملخص SVG.
- :func:`layerrig_manifest_text` بيان الطبقات.
- :func:`layerrig_export_json_text` تصدير JSON.
- :func:`layerrig_export_csv_text` تصدير CSV.
البوابة ``layerrig_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, layers,
session, width, height, rendered, status,
accepted} بعشر ضمانات. الإعفاءات بكود دقيق + سبب.
الفحص مربوط بمصنع ``gate_check_fn`` المشترك،
ومساعدا العدد والبصمة مربوطان بالمشترك (طيّ
تدقيق 210). تحذير واحد خاص بالوردة: تجهيز بلا
تعليقات مراجعة مثبّتة يجعل مراجعة الأجزاء غير
مُختبَرة فيحذّر (القلم لا تحذير عنده؛ موثّق،
ولا يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف hyperlogue/catchlight (MIT /
Apache-2.0 كما دوّنها القلم، عقد فقط) وتقسيمه
وتوليده وتتبّع وجهه وأوقات تشغيله واعتماداته
تبقى خارجًا؛ البوابة تحسب وتصيّر وتحكم هنا
محليًا.
"""
import csv
import hashlib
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

CAPABILITY = "film.layerrig"

LAYERRIG_GUARANTEES = (
    ("declared", "title and contract-only licence declared; "
     "a claimed non-contract licence blocks"),
    ("layers", "the illustration is split into uniquely "
     "identified, z-ordered layers of known kinds inside "
     "the frame, each with a hash the Pen recomputes, and "
     "hair/face/eye/mouth/body are all present"),
    ("mesh", "every layer is rigged into a mesh whose "
     "bone-binding weights sum to one, and the declared "
     "vertex/triangle totals equal the recomputed sums"),
    ("physics", "hair layers carry physics (stiffness, "
     "damping, gravity) inside sane ranges"),
    ("face", "at least three expressions with bounded "
     "parameters, distinct open/half/closed blink layers, "
     "and a bounded gaze range"),
    ("visemes", "exactly the 21 lip-sync visemes are "
     "mapped to distinct mouth shapes, driven by mic, "
     "audio or call with no transcript required"),
    ("comments", "review comments are pinned to existing "
     "layers inside the frame with a note"),
    ("local", "the rig runs locally and unpaid under a "
     "permissive licence, camera and microphone never "
     "leave the machine, and the model hash recomputes"),
    ("rendered", "the layer board is really rendered "
     "locally and hashed"),
    ("ship", "the compile is shipped verbatim and hashed"))
LAYERRIG_STATUSES = ("completed", "failed")
LAYERRIG_MAX_ITEMS = 65536
LAYERRIG_LICENCES = ("MIT", "Apache-2.0", "BSD-3-Clause",
                     "free")
LAYERRIG_KINDS = ("hair", "face", "eye", "mouth", "body",
                  "cloth", "background", "prop")
LAYERRIG_REQUIRED = ("hair", "face", "eye", "mouth",
                     "body")
LAYERRIG_VISEMES = (
    "sil", "PP", "FF", "TH", "DD", "kk", "CH", "SS",
    "nn", "RR", "aa", "E", "ih", "oh", "ou", "WQ",
    "MM", "BB", "VV", "LL", "UU")
LAYERRIG_SOURCES = ("mic", "audio", "call")
_EPS = 1e-6

_layerrig_num = _gate_num_finite_named
_layerrig_hash = _gate_hash


def layerrig_layer_hash(layer):
    """Recomputed layer identity hash over id, kind, z
    order and bounding box."""
    lay = layer if isinstance(layer, dict) else {}
    return _layerrig_hash({
        "id": str(lay.get("id") or ""),
        "kind": str(lay.get("kind") or ""),
        "z": lay.get("z"),
        "bbox": lay.get("bbox")})


def layerrig_model_hash(title, layers):
    """Recomputed model hash over the title and every
    layer identity hash in z order."""
    rows = _layerrig_layer_rows(layers)
    return _layerrig_hash({
        "title": str(title or ""),
        "layers": [layerrig_layer_hash(r) for r in rows]})


def _layerrig_layer_rows(layers):
    rows = []
    for lay in layers or []:
        if not isinstance(lay, dict):
            continue
        rows.append({
            "id": str(lay.get("id") or ""),
            "kind": str(lay.get("kind") or ""),
            "z": lay.get("z"),
            "bbox": lay.get("bbox"),
            "hash": str(lay.get("hash") or ""),
            "mesh": lay.get("mesh")
            if isinstance(lay.get("mesh"), dict) else {},
            "physics": lay.get("physics")
            if isinstance(lay.get("physics"), dict)
            else None})
    return rows


def layerrig_mesh_rows(layers):
    """Recomputed mesh rows: layer, vertices, triangles,
    binding weight sum."""
    rows = []
    for row in _layerrig_layer_rows(layers):
        mesh = row["mesh"]
        weights = []
        for binding in mesh.get("bindings") or []:
            if isinstance(binding, dict):
                try:
                    weights.append(_layerrig_num(
                        binding.get("weight"), "weight"))
                except (ValueError, TypeError):
                    weights.append(-1.0)
        rows.append({
            "layer": row["id"], "kind": row["kind"],
            "vertices": mesh.get("vertices"),
            "triangles": mesh.get("triangles"),
            "weight_sum": round(sum(weights), 6)})
    return rows


def layerrig_viseme_rows(session):
    """Recomputed viseme rows in canonical order: viseme
    and its mapped mouth shape."""
    se = session if isinstance(session, dict) else {}
    mapping = se.get("visemes") \
        if isinstance(se.get("visemes"), dict) else {}
    return [{"viseme": v,
             "shape": str(mapping.get(v) or "")}
            for v in LAYERRIG_VISEMES]


def layerrig_compile(title, layers, session=None,
                     width=540, height=960):
    """Compile one layerrig session: split layers, mesh
    bindings, hair physics, face states, 21 visemes,
    pinned comments, local model. Returns hashed
    compile."""
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    if not isinstance(layers, list) or not layers:
        raise ValueError("layers must be a non-empty list")
    if len(layers) > LAYERRIG_MAX_ITEMS:
        raise ValueError("too many layers")
    width = int(_layerrig_num(width, "width"))
    height = int(_layerrig_num(height, "height"))
    if width < 90 or height < 160 \
            or abs(width * 16 - height * 9) > 16:
        raise ValueError("frame must be 9:16, at least 90x160")
    se = session if isinstance(session, dict) else {}
    rows = _layerrig_layer_rows(layers)

    layers_p, mesh_p, physics_p = [], [], []
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)) or not all(ids):
        layers_p.append("layer-ids-not-unique")
    if [r["z"] for r in rows] != list(range(len(rows))):
        layers_p.append("z-not-sequential")
    kinds = [r["kind"] for r in rows]
    for kind in LAYERRIG_REQUIRED:
        if kind not in kinds:
            layers_p.append("missing-kind:" + kind)
    total_v = total_t = 0
    for row in rows:
        if row["kind"] not in LAYERRIG_KINDS:
            layers_p.append("bad-kind:" + row["id"])
        bbox = row["bbox"]
        try:
            x, y, w, h = [_layerrig_num(v, "bbox") for v in bbox]
            inside = 0.0 <= x and 0.0 <= y and w > 0 \
                and h > 0 and x + w <= 1.0 + _EPS \
                and y + h <= 1.0 + _EPS
        except (ValueError, TypeError):
            inside = False
        if not inside:
            layers_p.append("bbox-outside:" + row["id"])
        if row["hash"] != layerrig_layer_hash(row):
            layers_p.append("layer-mutated:" + row["id"])
        mesh = row["mesh"]
        verts, tris = mesh.get("vertices"), \
            mesh.get("triangles")
        if not isinstance(verts, int) or verts < 3 \
                or not isinstance(tris, int) or tris < 1:
            mesh_p.append("bad-mesh:" + row["id"])
        else:
            total_v += verts
            total_t += tris
        bindings = [b for b in mesh.get("bindings") or []
                    if isinstance(b, dict)]
        bones = [str(b.get("bone") or "") for b in bindings]
        try:
            weights = [_layerrig_num(b.get("weight"), "weight")
                       for b in bindings]
        except (ValueError, TypeError):
            weights = []
        if not bindings or not all(bones) \
                or len(bones) != len(set(bones)) \
                or len(weights) != len(bindings) \
                or any(not 0.0 <= w <= 1.0
                       for w in weights) \
                or abs(sum(weights) - 1.0) > _EPS:
            mesh_p.append("bad-bindings:" + row["id"])
        phys = row["physics"]
        if row["kind"] == "hair" and phys is None:
            physics_p.append("hair-no-physics:" + row["id"])
        if phys is not None:
            try:
                stiff = _layerrig_num(phys.get("stiffness"),
                             "stiffness")
                damp = _layerrig_num(phys.get("damping"), "damping")
                grav = _layerrig_num(phys.get("gravity"), "gravity")
                sane = 0.0 <= stiff <= 1.0 \
                    and 0.0 <= damp <= 1.0 and grav >= 0.0
            except (ValueError, TypeError):
                sane = False
            if not sane:
                physics_p.append("bad-physics:" + row["id"])
    totals = se.get("mesh_totals") \
        if isinstance(se.get("mesh_totals"), dict) else {}
    if totals.get("vertices") != total_v \
            or totals.get("triangles") != total_t:
        mesh_p.append("mesh-totals-mismatch")

    face_p = []
    expressions = se.get("expressions") \
        if isinstance(se.get("expressions"), dict) else {}
    if len(expressions) < 3:
        face_p.append("too-few-expressions")
    for name, params in expressions.items():
        if not isinstance(params, dict) or not params:
            face_p.append("bad-expression:" + str(name))
            continue
        for value in params.values():
            try:
                bounded = -1.0 <= _layerrig_num(value, "param") <= 1.0
            except (ValueError, TypeError):
                bounded = False
            if not bounded:
                face_p.append("param-out-of-range:"
                              + str(name))
    blink = se.get("blink") \
        if isinstance(se.get("blink"), dict) else {}
    states = [str(blink.get(s) or "")
              for s in ("open", "half", "closed")]
    eye_ids = {r["id"] for r in rows if r["kind"] == "eye"}
    if len(set(states)) != 3 \
            or not all(s in eye_ids for s in states):
        face_p.append("bad-blink-states")
    gaze = se.get("gaze") \
        if isinstance(se.get("gaze"), dict) else {}
    try:
        gx = [_layerrig_num(v, "gaze x") for v in gaze.get("x")]
        gy = [_layerrig_num(v, "gaze y") for v in gaze.get("y")]
        gaze_ok = len(gx) == len(gy) == 2 \
            and -1.0 <= gx[0] < gx[1] <= 1.0 \
            and -1.0 <= gy[0] < gy[1] <= 1.0
    except (ValueError, TypeError):
        gaze_ok = False
    if not gaze_ok:
        face_p.append("bad-gaze-range")

    visemes_p = []
    mapping = se.get("visemes") \
        if isinstance(se.get("visemes"), dict) else {}
    if set(mapping) != set(LAYERRIG_VISEMES):
        visemes_p.append("viseme-set-not-21")
    shapes = [str(mapping.get(v) or "")
              for v in LAYERRIG_VISEMES]
    if not all(shapes) or len(set(shapes)) != len(shapes):
        visemes_p.append("viseme-shapes-not-distinct")
    lip = se.get("lip_sync") \
        if isinstance(se.get("lip_sync"), dict) else {}
    if str(lip.get("source") or "") not in LAYERRIG_SOURCES:
        visemes_p.append("bad-lip-source")
    if lip.get("transcript_required"):
        visemes_p.append("transcript-required")

    comments_p = []
    for pin in se.get("comments") or []:
        if not isinstance(pin, dict):
            comments_p.append("bad-comment")
            continue
        try:
            x = _layerrig_num(pin.get("x"), "comment x")
            y = _layerrig_num(pin.get("y"), "comment y")
        except (ValueError, TypeError):
            x = y = -1.0
        if str(pin.get("layer") or "") not in ids \
                or not (0.0 <= x <= 1.0
                        and 0.0 <= y <= 1.0) \
                or not str(pin.get("note") or "").strip():
            comments_p.append("bad-comment-pin")

    local_p = []
    studio = se.get("studio") \
        if isinstance(se.get("studio"), dict) else {}
    if studio.get("local_first") is not True:
        local_p.append("not-local-first")
    if studio.get("camera_local") is not True:
        local_p.append("camera-not-local")
    if studio.get("mic_local") is not True:
        local_p.append("mic-not-local")
    if studio.get("paid"):
        local_p.append("paid")
    if str(studio.get("licence") or "") \
            not in LAYERRIG_LICENCES:
        local_p.append("bad-licence")
    model = se.get("model") \
        if isinstance(se.get("model"), dict) else {}
    if not str(model.get("file") or "").endswith(".rig.json"):
        local_p.append("bad-model-file")
    if str(model.get("sha256") or "") != \
            layerrig_model_hash(title, layers):
        local_p.append("model-hash-mismatch")

    problems = {
        "layers": sorted(set(layers_p)),
        "mesh": sorted(set(mesh_p)),
        "physics": sorted(set(physics_p)),
        "face": sorted(set(face_p)),
        "visemes": sorted(set(visemes_p)),
        "comments": sorted(set(comments_p)),
        "local": sorted(set(local_p))}
    stats = {"layers": len(rows),
             "vertices": total_v,
             "triangles": total_t,
             "expressions": len(expressions),
             "visemes": len(mapping),
             "problems": problems,
             "rig_ready": not any(problems.values())}
    body = {"kind": "layerrig-compile",
            "title": str(title), "width": width,
            "height": height, "layers": rows,
            "session": se,
            "mesh_rows": layerrig_mesh_rows(layers),
            "viseme_rows": layerrig_viseme_rows(se),
            "stats": stats}
    body["render_sha256"] = hashlib.sha256(
        layerrig_png_bytes(title, layers, session,
                           width, height,
                           _compiled=body)).hexdigest()
    body["sha256"] = _layerrig_hash(body)
    return body


def layerrig_png_bytes(title, layers, session=None,
                       width=540, height=960,
                       _compiled=None):
    """Render the layer board: each layer's bounding box
    in z order with kind, mesh size and physics."""
    from PIL import Image, ImageDraw
    body = _compiled or layerrig_compile(
        title, layers, session, width, height)
    img = Image.new("RGB", (720, 900), (14, 16, 22))
    draw = ImageDraw.Draw(img)
    draw.text((20, 14), "layerrig %s" % body["title"],
              fill=(255, 255, 255))
    st = body["stats"]
    palette = [(52, 110, 140), (90, 70, 130),
               (140, 90, 52), (60, 130, 90),
               (130, 60, 90), (80, 120, 60)]
    for i, row in enumerate(body["layers"][:12]):
        y = 48 + i * 54
        fill = palette[i % len(palette)]
        draw.rectangle([20, y, 700, y + 46], fill=fill,
                       outline=(240, 240, 240))
        mesh = row["mesh"]
        draw.text((28, y + 4),
                   "z%s %s (%s) v%s t%s"
                   % (row["z"], row["id"], row["kind"],
                      mesh.get("vertices"),
                      mesh.get("triangles")),
                   fill=(255, 255, 255))
        phys = row["physics"] or {}
        draw.text((28, y + 24),
                   "bbox %s physics %s"
                   % (row["bbox"],
                      phys if phys else "-"),
                   fill=(215, 235, 255))
    draw.text((20, 720),
              "layers %d vertices %d triangles %d"
              % (st["layers"], st["vertices"],
                 st["triangles"]),
              fill=(255, 220, 120))
    draw.text((20, 750),
              "expressions %d visemes %d"
              % (st["expressions"], st["visemes"]),
              fill=(160, 255, 200))
    draw.text((20, 780),
              "rig_ready %s" % st["rig_ready"],
              fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _layerrig_args(d):
    return (d.get("title"), d.get("layers"),
            d.get("session"),
            d.get("width", 540), d.get("height", 960))


def layerrig_svg_text(title, layers, session=None, **kw):
    proof = layerrig_compile(title, layers, session, **kw)
    bars = []
    for i, row in enumerate(proof["mesh_rows"]):
        bars.append(
            '<rect x="20" y="%d" width="%d" height="18" '
            'fill="#346e8c"/><text x="20" y="%d" '
            'font-size="13">%s %s v%s</text>'
            % (30 + i * 30,
               int((row["vertices"] or 0) * 2),
               44 + i * 30, row["layer"], row["kind"],
               row["vertices"]))
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="640" height="%d">%s<text x="20" y="%d" '
            'font-size="14">layers %d ready %s</text></svg>'
            % (70 + 30 * len(bars), "".join(bars),
               60 + 30 * len(bars), proof["stats"]["layers"],
               proof["stats"]["rig_ready"]))


def layerrig_manifest_text(title, layers, session=None,
                           **kw):
    proof = layerrig_compile(title, layers, session, **kw)
    st = proof["stats"]
    lines = ["layerrig %s" % title,
             "layers %d vertices %d triangles %d"
             % (st["layers"], st["vertices"],
                st["triangles"]),
             "expressions %d visemes %d"
             % (st["expressions"], st["visemes"]),
             "ready %s render %s sha256 %s"
             % (st["rig_ready"], proof["render_sha256"],
                proof["sha256"])]
    return "\n".join(lines) + "\n"


def layerrig_export_json_text(title, layers, session=None,
                              **kw):
    return json.dumps(layerrig_compile(
        title, layers, session, **kw),
        indent=2, sort_keys=True) + "\n"


def layerrig_export_csv_text(title, layers, session=None,
                             **kw):
    proof = layerrig_compile(title, layers, session, **kw)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["layer", "kind", "vertices",
                     "triangles", "weight_sum"])
    for row in proof["mesh_rows"]:
        writer.writerow([row["layer"], row["kind"],
                         row["vertices"], row["triangles"],
                         row["weight_sum"]])
    return buf.getvalue()


def _layerrig_raw_findings(d):
    findings = []

    def add(code, severity, message, hint,
            guarantee="declared"):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("layerrig-invalid-input", "error",
            "layerrig bundle must be a dict",
            "declare a layerrig bundle")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("layerrig-board-undeclared", "error",
            "layerrig name not declared",
            "declare board {name}")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("layerrig-licence", "error",
            "licence %r is not contract-only "
            "(hyperlogue/catchlight, MIT / Apache-2.0 per "
            "listing; one illustration to layered 2.5D "
            "rig, hair physics, expressions, 21-viseme "
            "lip sync, local camera/mic; house pattern "
            "contract-only, host generation outside, no "
            "code or text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        proof = layerrig_compile(*_layerrig_args(d))
    except (ValueError, TypeError) as exc:
        add("layerrig-invalid-input", "error", str(exc),
            "declare layers the compiler can hold")
        proof = None
    if proof is not None:
        st = proof["stats"]
        facts = {"layers": st["layers"],
                 "vertices": st["vertices"],
                 "triangles": st["triangles"],
                 "expressions": st["expressions"],
                 "visemes": st["visemes"],
                 "rig_ready": st["rig_ready"]}
        labels = {
            "layers": ("layerrig-layers",
                       "unique z-ordered layers, hashes "
                       "recomputed, required kinds present"),
            "mesh": ("layerrig-mesh",
                     "binding weights sum to one, mesh "
                     "totals recomputed"),
            "physics": ("layerrig-physics",
                        "hair physics in sane ranges"),
            "face": ("layerrig-face",
                     "expressions, blink states and "
                     "gaze range bounded"),
            "visemes": ("layerrig-visemes",
                        "exactly 21 visemes mapped to "
                        "distinct mouth shapes"),
            "comments": ("layerrig-comments",
                         "comments pinned to existing "
                         "layers inside the frame"),
            "local": ("layerrig-local",
                      "local unpaid rig, camera/mic "
                      "local, model hash recomputed")}
        for key, (code, fix) in labels.items():
            if st["problems"][key]:
                add(code, "error",
                    "%s problems %s"
                    % (key, st["problems"][key]),
                    fix, key)
        session = d.get("session") \
            if isinstance(d.get("session"), dict) else {}
        if not [c for c in session.get("comments") or []
                if isinstance(c, dict)]:
            add("layerrig-no-comments", "warning",
                "rig carries no pinned review comments; "
                "part-level review is untested",
                "pin a review comment or accept the "
                "unreviewed rig", "comments")
        if complete:
            if rendered != proof:
                add("layerrig-rendered-mismatch", "error",
                    "rendered layerrig compile differs "
                    "from layerrig_compile output",
                    "ship layerrig_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in LAYERRIG_STATUSES:
        add("layerrig-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed")
    elif status == "failed":
        add("layerrig-output-failed", "error",
            "layerrig marked failed",
            "recompile the rig; do not ship")
    return findings, complete, verified, facts


def _layerrig_evaluate(d):
    raw, complete, verified, facts = _layerrig_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "layerrig-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "layerrig-accept-unknown-code",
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



def _layerrig_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("layerrig bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "layers",
            "session")}
    out.update({"width": d.get("width", 540),
                "height": d.get("height", 960),
                "rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def layerrig_plan(d):
    """تخطّط بوابة layerrig: board/licence/title/layers/session +
    width/height/rendered/status/accepted. الجاهزية
    تحتاج صفر أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("layerrig", _layerrig_normalise,
                      _layerrig_evaluate, d)


layerrig_check = _gate_check_fn(
    "layerrig", "a", _layerrig_evaluate,
    "layerrig_coverage",
    doc="تتحقق من قاموس :func:`layerrig_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


layerrig_report = _gate_report_fn(
    "layerrig", layerrig_check,
    doc="نتيجة البوابة + عدّات لكل كود لتجهيز طبقات 2.5D.")


def layerrig_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة layerrig
    الخاصة (الكود ثم الشدة بين قوسين)."""
    result = layerrig_check(plan)
    lines = ["layerrig: %d error(s), %d warning(s), "
             "layerrig_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["layerrig_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def layerrig_coverage():
    """ضمانات layerrig العشر، كلها مفروضة، مع تغطية
    خط صادقة: الوردة البيضاء تعيد الحساب بنفسها
    (رسمة مقسّمة طبقات معرّفة فريدًا مرتّبة z
    بأنواع معروفة داخل الإطار لكل بصمة معادة
    وشعر/وجه/عين/فم/جسم كلها حاضرة، كل طبقة
    مجهّزة شبكة أوزان ربط عظامها تجمع واحدًا
    ومجاميع الرؤوس/المثلثات المعلنة تساوي
    المعادة، طبقات شعر بفيزياء داخل مديات سليمة،
    ثلاث تعبيرات على الأقل بمعاملات محدودة وطبقات
    رمش مفتوح/نصف/مغلق متميزة ومدى نظر محدود،
    الفيزيمات الـ21 بالضبط مرسومة أشكال فم
    متميزة، تعليقات مراجعة مثبّتة على طبقات
    موجودة داخل الإطار بملحوظة)؛ تقسيم/توليد
    صور المضيف وتتبّع وجهه وأوقات تشغيله
    واعتماداته (MIT / Apache-2.0 كما دوّنها
    القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(LAYERRIG_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in LAYERRIG_GUARANTEES])


def _handler(payload):
    """حكم film.layerrig على حزمة معلنة.

    بحمولة فيها title وlayers بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")."""
    if not isinstance(payload, dict):
        raise ValueError("layerrig needs a dict payload")
    bundle = dict(payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("layers") is None:
            raise ValueError(
                "layerrig needs rendered, or "
                "title+layers")
        bundle["rendered"] = layerrig_compile(
            bundle["title"], bundle["layers"],
            bundle.get("session"),
            bundle.get("width", 540),
            bundle.get("height", 960))
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = layerrig_report(layerrig_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة عقد تجهيز رسمة واحدة طبقات شخصية 2.5D محليًا: الرسمة مقسّمة طبقات معرّفة فريدًا مرتّبة بترتيب z بأنواع معروفة داخل الإطار لكل بصمة هوية معاد حسابها وشعر ووجه وعين وفم وجسم كلها حاضرة، وكل طبقة مجهّزة في شبكة أوزان ربط عظامها تجمع إلى واحد ومجاميع الرؤوس والمثلثات المعلنة تساوي المجاميع المعاد حسابها، وطبقات الشعر تحمل فيزياء صلابة وتخميد وجاذبية داخل مديات سليمة، وثلاث تعبيرات على الأقل بمعاملات محدودة وطبقات رمش مفتوح ونصف ومغلق متميزة ومدى نظر محدود، والفيزيمات الـ21 لمزامنة الشفاه بالضبط مرسومة إلى أشكال فم متميزة تُقاد بميكروفون أو صوت أو مكالمة بلا نص مطلوب، وتعليقات مراجعة مثبّتة على طبقات موجودة داخل الإطار بملحوظة، والتجهيز يعمل محليًا غير مدفوع برخصة متساهلة وكاميرا وميكروفون لا يغادران الجهاز وبصمة النموذج معاد حسابها، ولوحة الطبقات مصيّرة محليًا فعلًا مبصومة، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (layerrig one illustration layers 2.5D rig mesh bindings hair physics expressions blink gaze 21 visemes comments ship auditable)',
        'board{name}, licence, title, layers, session?, width?, height?, rendered? | title+layers, accepted?'),
}
