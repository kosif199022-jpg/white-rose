"""
بوابة مشهد مُنمّط واحد وبكسلات واحدة على كل محرك
(film.scenetype).

إعادة تنفيذ مستقلة بأسلوب الوردة البيضاء من دراسة
بوابة ``scenetype`` في القلم الحي (blob 67579a96
مطابق لريموته عند c15314a): أفكار سير عمل مدروسة
2026-12-12 من brainfish-ai/motion (Apache-2.0 كما
دوّنها القلم، 25 نجمة، عقد فقط؛ محرك ثلاثي
الأبعاد Rust/wgpu للوكلاء يكون فيه المشهد مستندًا
واحدًا مُنمّطًا — عقد وخامات وأضواء ولقطات كاميرا
وإطارات مفتاحية ونوابض وجسيمات ونصوص وآلات حالة
— تتحقق منه الأنواع المولّدة قبل أي تصيير،
ومدقّق يعيد الأخطاء بإصلاحات جاهزة، ورقع متدفقة
تحرّر المستند، ومصيّر واحد يرسم البكسلات نفسها
حيًا أو أصليًا أو بلا واجهة إلى MP4/GIF/PNG،
وحلقة الوكيل تحقّق ثم تأكيد ثم تصيير ثم فحص).
لا كود ولا نص ولا بيانات منسوخة. التصيير المستضاف
المدفوع والحسابات والقياس عن بُعد تبقى خارجًا:
المشهد هنا محلي فقط. البوابة تعيد حساب كل ادعاء
من الحزمة المعلنة محليًا وتصيّر لوحة العقد محليًا:
المستند المُنمّط بلا أخطاء مدقّق (مفاتيح وأنواع
وخامات وتخفيفات ومراجع مجهولة لكل منها إصلاح
أقرب مطابق)، وكل خطأ مسودة يحمل إصلاحه الجاهز
وصفر غير محلول، والرقع المتدفقة تُطبَّق بالتسلسل
على المشهد الأساس وتهبط على بصمة المشهد المشحون
بالضبط، وكل محرك محلي صيّر بصمات الإطارات نفسها،
وحلقة تحقّق/تأكيد/تصيير/فحص بالترتيب والفحص غطّى
كل إطار مصيَّر، والخطوط والأصول ملفات محلية،
ومصيّر محلي بلا حساب وبلا قياس. المضيف وخدماته
تبقى خارجًا، ولا يُدّعى أن المضيف شُغّل.

الفرق عن القدرات القريبة: ``film.springseq``
تحكم حركة النوابض في تسلسل، و``film.particles``
الجسيمات؛ scenetype تحكم عقد مستند المشهد
المُنمّط كله وإصلاحات مدقّقه ورقعه المتدفقة
وتطابق بكسلاته عبر المحركات المحلية.

- :func:`scenetype_validate` تدقيق المستند بإصلاحات.
- :func:`scenetype_scene_hash` بصمة المشهد المشحون.
- :func:`scenetype_apply_patches` تطبيق الرقع بالتسلسل.
- :func:`scenetype_sample` موضع عقدة بين إطارين مفتاحيين.
- :func:`scenetype_compile` تجميع العقد وحكمه.
- :func:`scenetype_png_bytes` لوحة العقد.
- :func:`scenetype_svg_text` ملخص SVG.
- :func:`scenetype_manifest_text` بيان العقد.
- :func:`scenetype_export_json_text` تصدير JSON.
- :func:`scenetype_export_csv_text` تصدير CSV.
- :func:`scenetype_demo_bundle` حزمة العرض الواقعية.
البوابة ``scenetype_plan/check/report/text/coverage``
تحكم على الحزمة {board, licence, title, scene,
base_scene, patches, draft_errors, unresolved,
renders, loop, assets, renderer, account, telemetry,
compile_hash, rendered, status, accepted} بثماني
ضمانات. الإعفاءات بكود دقيق + سبب. الفحص مربوط
بمصنع ``gate_check_fn`` المشترك، ومساعدا العدد
والبصمة مربوطان بالمشترك. تحذير واحد خاص
بالوردة: غياب رقع معلنة يجعل مسار الرقع المتدفقة
غير مُختبَر فتحذّر (القلم لا تحذير عنده؛ موثّق،
ولا يغيّر حقائق الإثبات الجيدة/السيئة).

حد صريح: مضيف brainfish-ai/motion (Apache-2.0
كما دوّنها القلم، عقد فقط) وتصييره المستضاف
المدفوع وحساباته وقياسه عن بُعد تبقى خارجًا؛
البوابة تحسب وتصيّر وتحكم هنا محليًا.
"""
import copy
import csv
import difflib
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

CAPABILITY = "film.scenetype"

SCENETYPE_GUARANTEES = (
    ("typed", "the scene is one typed document and the "
     "validator reports zero errors in it"),
    ("fixes", "each draft validation error ships with a "
     "ready-made fix and none stay unresolved"),
    ("patch", "streamed patches applied in order to the "
     "base scene land on the shipped scene hash"),
    ("deterministic", "all local backends rendered the "
     "same frame hashes, pixel for pixel"),
    ("loop", "validate, verify, render, inspect ran in "
     "order and inspect saw every rendered frame"),
    ("assets", "fonts and assets are local files only, "
     "never fetched from a remote origin"),
    ("local", "local renderer, no account, no telemetry; "
     "hosted/paid rendering blocks"),
    ("ship", "compile shipped verbatim and hashed"))
SCENETYPE_STATUSES = ("completed", "failed")
SCENETYPE_LOCAL = ("local", "mock", "living-pen",
                   "webgpu-local", "webgl2-local",
                   "native-local", "headless-local", "ffmpeg")
SCENETYPE_SCENE_KEYS = ("nodes", "lights", "camera",
                        "keyframes", "springs", "particles",
                        "texts", "states", "duration_s")
SCENETYPE_NODE_KEYS = ("id", "kind", "material", "position",
                       "scale")
SCENETYPE_NODE_KINDS = ("mesh", "plane", "sphere", "box",
                        "sprite", "text", "splat", "terrain",
                        "water")
SCENETYPE_MATERIALS = ("clay", "chrome", "glass", "matte",
                       "emissive", "water")
SCENETYPE_LIGHTS = ("point", "directional", "ambient",
                    "spot")
SCENETYPE_EASINGS = ("linear", "ease-in", "ease-out",
                     "ease-in-out", "spring")
SCENETYPE_FORMATS = ("mp4", "gif", "png", "webm")
SCENETYPE_LOOP = ("validate", "verify", "render", "inspect")

_scenetype_num = _gate_num_finite_named
_scenetype_hash = _gate_hash


def _f(value, default=0.0):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return default
    return number if math.isfinite(number) else default


def _fix(value, allowed):
    close = difflib.get_close_matches(str(value), allowed,
                                      n=1, cutoff=0.5)
    if close:
        return "use %r" % close[0]
    return "use one of %s" % (", ".join(allowed))


def _vec3(value):
    return isinstance(value, (list, tuple)) and len(value) == 3 \
        and all(isinstance(v, (int, float))
                and not isinstance(v, bool)
                and math.isfinite(v) for v in value)


def _dicts(value):
    return [item for item in value or []
            if isinstance(item, dict)]


def scenetype_validate(scene):
    """تدقيق مستند المشهد المُنمّط؛ كل خطأ بإصلاحه."""
    errors = []

    def err(path, message, fix):
        errors.append({"path": path, "message": message,
                       "fix": fix})

    if not isinstance(scene, dict):
        return [{"path": "scene",
                 "message": "scene is not a document dict",
                 "fix": "declare one scene document dict"}]
    for key in scene:
        if key not in SCENETYPE_SCENE_KEYS:
            err(key, "scene key %r is not in the schema" % key,
                _fix(key, SCENETYPE_SCENE_KEYS))
    duration = _f(scene.get("duration_s"))
    if duration <= 0:
        err("duration_s",
            "duration %s is not positive" % duration,
            "declare a positive duration_s")
    node_ids = set()
    for node in _dicts(scene.get("nodes")):
        nid = node.get("id")
        if not nid or nid in node_ids:
            err("nodes.%s" % nid, "node id missing or repeated",
                "give every node a unique id")
        node_ids.add(nid)
        for key in node:
            if key not in SCENETYPE_NODE_KEYS:
                err("nodes.%s.%s" % (nid, key),
                    "node key %r is not in the schema" % key,
                    _fix(key, SCENETYPE_NODE_KEYS))
        if node.get("kind") not in SCENETYPE_NODE_KINDS:
            err("nodes.%s.kind" % nid,
                "node kind %r is unknown" % node.get("kind"),
                _fix(node.get("kind"), SCENETYPE_NODE_KINDS))
        if node.get("material") not in SCENETYPE_MATERIALS:
            err("nodes.%s.material" % nid,
                "material %r is unknown" % node.get("material"),
                _fix(node.get("material"), SCENETYPE_MATERIALS))
        if not _vec3(node.get("position")):
            err("nodes.%s.position" % nid,
                "position %r is not three numbers"
                % (node.get("position"),),
                "use [x, y, z] numbers")
    if not node_ids:
        err("nodes", "the scene declares no nodes",
            "declare at least one typed node")
    for light in _dicts(scene.get("lights")):
        if light.get("kind") not in SCENETYPE_LIGHTS:
            err("lights.%s.kind" % light.get("id"),
                "light kind %r is unknown" % light.get("kind"),
                _fix(light.get("kind"), SCENETYPE_LIGHTS))
        if _f(light.get("intensity")) < 0:
            err("lights.%s.intensity" % light.get("id"),
                "light intensity is negative",
                "use intensity >= 0")
    camera = scene.get("camera") \
        if isinstance(scene.get("camera"), dict) else {}
    shots = sorted(_dicts(camera.get("shots")),
                   key=lambda s: _f(s.get("start_s")))
    cursor = 0.0
    for shot in shots:
        start, end = _f(shot.get("start_s")), _f(shot.get("end_s"))
        if end <= start or end > duration + 1e-9:
            err("camera.%s" % shot.get("id"),
                "camera shot %.2f-%.2fs leaves the %.2fs scene"
                % (start, end, duration),
                "keep shots inside the scene duration")
        if start < cursor - 1e-9:
            err("camera.%s" % shot.get("id"),
                "camera shot overlaps the one before it",
                "tile camera shots without overlap")
        cursor = max(cursor, end)
    for frame in _dicts(scene.get("keyframes")):
        if frame.get("node") not in node_ids:
            err("keyframes.%s" % frame.get("node"),
                "keyframe points at an undeclared node",
                "reference a declared node id")
        if not 0 <= _f(frame.get("t"), -1.0) <= duration:
            err("keyframes.%s.t" % frame.get("node"),
                "keyframe t %s leaves the duration"
                % frame.get("t"), "keep t inside duration_s")
        if frame.get("easing", "linear") not in SCENETYPE_EASINGS:
            err("keyframes.%s.easing" % frame.get("node"),
                "easing %r is unknown" % frame.get("easing"),
                _fix(frame.get("easing"), SCENETYPE_EASINGS))
        if not _vec3(frame.get("value")):
            err("keyframes.%s.value" % frame.get("node"),
                "keyframe value is not three numbers",
                "use [x, y, z] numbers")
    for spring in _dicts(scene.get("springs")):
        if spring.get("node") not in node_ids:
            err("springs.%s" % spring.get("node"),
                "spring points at an undeclared node",
                "reference a declared node id")
        if _f(spring.get("stiffness")) <= 0 \
                or _f(spring.get("damping")) < 0:
            err("springs.%s" % spring.get("node"),
                "spring stiffness/damping are not physical",
                "stiffness > 0 and damping >= 0")
    states = scene.get("states") \
        if isinstance(scene.get("states"), dict) else {}
    names = set(states.get("names") or [])
    if names and states.get("initial") not in names:
        err("states.initial", "initial state is not declared",
            "set initial to one of the declared states")
    for move in _dicts(states.get("transitions")):
        if move.get("from") not in names \
                or move.get("to") not in names:
            err("states.transitions",
                "transition %s->%s names an undeclared state"
                % (move.get("from"), move.get("to")),
                "reference declared state names")
    return errors


def scenetype_scene_hash(scene):
    """بصمة تجميد هوية مستند المشهد المشحون."""
    return _scenetype_hash(scene)


def scenetype_apply_patches(base_scene, patches):
    """تطبيق رقع set المتدفقة بالتسلسل على الأساس."""
    scene = copy.deepcopy(base_scene)
    for patch in sorted(patches, key=lambda p: p["seq"]):
        for op in patch.get("ops") or []:
            if op.get("op") != "set":
                raise ValueError("unknown patch op %r"
                                 % op.get("op"))
            path = list(op.get("path") or [])
            if not path:
                raise ValueError("patch op without path")
            target = scene
            for step in path[:-1]:
                target = target[step]
            target[path[-1]] = copy.deepcopy(op.get("value"))
    return scene


def scenetype_sample(scene, node_id, t):
    """موضع عقدة عند زمن t باستيفاء إطاراتها المفتاحية."""
    moment = _scenetype_num(t, "t")
    frames = sorted(
        (f for f in _dicts(scene.get("keyframes"))
         if f.get("node") == node_id),
        key=lambda f: _f(f.get("t")))
    if not frames:
        for node in _dicts(scene.get("nodes")):
            if node.get("id") == node_id:
                return list(node["position"])
        raise ValueError("unknown node %r" % node_id)
    if moment <= _f(frames[0].get("t")):
        return list(frames[0]["value"])
    if moment >= _f(frames[-1].get("t")):
        return list(frames[-1]["value"])
    for a, b in zip(frames, frames[1:]):
        t0, t1 = _f(a.get("t")), _f(b.get("t"))
        if t0 <= moment <= t1:
            u = (moment - t0) / (t1 - t0) if t1 > t0 else 0.0
            easing = b.get("easing", "linear")
            if easing == "ease-in":
                u = u * u
            elif easing == "ease-out":
                u = 1 - (1 - u) ** 2
            elif easing in ("ease-in-out", "spring"):
                u = u * u * (3 - 2 * u)
            return [_f(a["value"][i])
                    + (_f(b["value"][i]) - _f(a["value"][i])) * u
                    for i in range(3)]
    return list(frames[-1]["value"])


def scenetype_compile(title, bundle):
    if not str(title or "").strip():
        raise ValueError("title must be declared")
    scene = bundle.get("scene") or {}
    body = {"title": title,
            "scene": scenetype_scene_hash(scene),
            "nodes": len(scene.get("nodes") or []),
            "duration_s": scene.get("duration_s"),
            "backends": [r.get("backend")
                         for r in _dicts(bundle.get("renders"))],
            "patches": len(bundle.get("patches") or [])}
    body["compile_hash"] = _scenetype_hash(body)
    return body


def _scenetype_compile_bundle(b):
    return scenetype_compile(b.get("title"), b)


def scenetype_svg_text(bundle):
    nodes = (bundle.get("scene") or {}).get("nodes") or []
    rows = []
    for i, node in enumerate(nodes):
        y = 60 + i * 52
        rows.append(
            '<rect x="20" y="%d" width="680" height="38" '
            'fill="#1e5a6e"/><text x="32" y="%d" fill="#fff" '
            'font-size="14">%s — %s / %s</text>'
            % (y, y + 24, node["id"], node["kind"],
               node["material"]))
    height = 90 + max(1, len(nodes)) * 52
    return ('<svg xmlns="http://www.w3.org/2000/svg" '
            'width="720" height="%d"><rect width="720" '
            'height="%d" fill="#101418"/><text x="20" y="34" '
            'fill="#fff" font-size="19">scenetype %s</text>%s'
            '</svg>\n' % (height, height, bundle.get("title"),
                          "".join(rows)))


def scenetype_png_bytes(bundle):
    from PIL import Image, ImageDraw
    nodes = (bundle.get("scene") or {}).get("nodes") or []
    height = 120 + max(1, len(nodes)) * 54
    img = Image.new("RGB", (720, height), (16, 20, 24))
    draw = ImageDraw.Draw(img)
    draw.text((20, 16), "scenetype %s" % bundle.get("title"),
              fill=(255, 255, 255))
    draw.text((20, 38),
              "typed scene, same pixels on every backend",
              fill=(255, 220, 120))
    for i, node in enumerate(nodes):
        y = 70 + i * 54
        draw.rectangle([20, y, 700, y + 40], fill=(30, 90, 110),
                       outline=(240, 240, 240))
        draw.text((32, y + 13),
                  "%s — %s / %s" % (node["id"], node["kind"],
                                     node["material"]),
                  fill=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def scenetype_manifest_text(bundle):
    compiled = _scenetype_compile_bundle(bundle)
    lines = ["scenetype %s" % compiled["title"],
             "nodes %d duration %ss backends %s"
             % (compiled["nodes"], compiled["duration_s"],
                ",".join(compiled["backends"])),
             "scene %s" % compiled["scene"],
             "compile %s" % compiled["compile_hash"]]
    for patch in bundle.get("patches") or []:
        lines.append("patch %d ops %d"
                     % (patch["seq"], len(patch["ops"])))
    return "\n".join(lines) + "\n"


def scenetype_export_json_text(bundle):
    return json.dumps(bundle, ensure_ascii=False, indent=2,
                      sort_keys=True) + "\n"


def scenetype_export_csv_text(bundle):
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["node", "kind", "material", "x", "y", "z"])
    for node in (bundle.get("scene") or {}).get("nodes") or []:
        pos = node.get("position") or [0, 0, 0]
        writer.writerow([node.get("id"), node.get("kind"),
                         node.get("material"),
                         pos[0], pos[1], pos[2]])
    return buf.getvalue()


def _scenetype_raw_findings(d):
    findings = []

    def add(code, severity, message, hint, guarantee):
        findings.append({"code": code, "severity": severity,
                         "message": message, "hint": hint,
                         "guarantee": guarantee})

    if not isinstance(d, dict):
        add("scenetype-invalid-input", "error",
            "scenetype bundle must be a dict",
            "declare a scenetype bundle", "local")
        return findings, False, False, {}
    board = d.get("board") or {}
    if not str(board.get("name") or "").strip():
        add("scenetype-board-undeclared", "error",
            "scenetype name not declared",
            "declare board {name}", "local")
    if str(d.get("licence") or "").strip().lower() \
            != "contract-only":
        add("scenetype-licence", "error",
            "licence %r is not contract-only "
            "(brainfish-ai/motion, Apache-2.0 as Pen "
            "documented 2026-12-12; one typed scene "
            "document, same pixels on every backend; "
            "house pattern contract-only, hosted "
            "paid render/accounts/telemetry outside, "
            "no code or text copied)" % (d.get("licence"),),
            "declare contract-only; no code copied", "local")
    scene = d.get("scene") or {}
    for problem in scenetype_validate(scene):
        add("scenetype-typed", "error",
            "%s: %s (fix: %s)" % (problem["path"],
                                  problem["message"],
                                  problem["fix"]),
            "fix the typed scene document", "typed")
    for draft in _dicts(d.get("draft_errors")):
        if not str(draft.get("fix") or "").strip():
            add("scenetype-fixes", "error",
                "draft error %r ships without a ready-made fix"
                % draft.get("code"),
                "attach a fix to every draft error", "fixes")
    if d.get("unresolved") not in (None, 0):
        add("scenetype-fixes", "error",
            "%s validation errors stay unresolved"
            % d.get("unresolved"),
            "resolve every validation error", "fixes")
    patches = _dicts(d.get("patches"))
    if not patches:
        add("scenetype-no-patches", "warning",
            "no patches declared; the streamed-patch "
            "path is untested",
            "declare patches or accept the "
            "whole-scene bundle", "patch")
    seqs = [p.get("seq") for p in patches]
    if seqs != list(range(1, len(patches) + 1)):
        add("scenetype-patch", "error",
            "patch sequence %s is not 1..%d in order"
            % (seqs, len(patches)),
            "number the streamed patches from 1", "patch")
    if patches or d.get("base_scene") is not None:
        try:
            landed = scenetype_apply_patches(
                d.get("base_scene") or {}, patches)
            if scenetype_scene_hash(landed) \
                    != scenetype_scene_hash(scene):
                add("scenetype-patch", "error",
                    "the streamed patches do not land on "
                    "the shipped scene hash",
                    "ship the scene the patches produce",
                    "patch")
        except (ValueError, KeyError, TypeError) as exc:
            add("scenetype-patch", "error",
                "patch stream does not apply: %s" % exc,
                "make every patch op apply in sequence",
                "patch")
    renders = _dicts(d.get("renders"))
    if len(renders) < 2:
        add("scenetype-deterministic", "error",
            "only %d backend render(s); determinism "
            "needs at least two" % len(renders),
            "render on at least two local backends",
            "deterministic")
    frame_sets = []
    for render in renders:
        if render.get("backend") not in SCENETYPE_LOCAL:
            add("scenetype-deterministic", "error",
                "backend %r is not local (hosted/paid "
                "render blocks)" % render.get("backend"),
                "render on a local backend", "deterministic")
        if render.get("format") not in SCENETYPE_FORMATS:
            add("scenetype-deterministic", "error",
                "format %r is not a local render format"
                % render.get("format"),
                "use a local render format", "deterministic")
        frame_sets.append(list(render.get("frames") or []))
    if frame_sets and any(frames != frame_sets[0]
                          for frames in frame_sets[1:]):
        add("scenetype-deterministic", "error",
            "backends rendered different frame hashes; "
            "the pixels drift between backends",
            "make every backend render the same pixels",
            "deterministic")
    total_frames = len(frame_sets[0]) if frame_sets else 0
    if not total_frames:
        add("scenetype-deterministic", "error",
            "no rendered frames declared",
            "declare the rendered frame hashes",
            "deterministic")
    loop = _dicts(d.get("loop"))
    if [step.get("step") for step in loop] != list(SCENETYPE_LOOP):
        add("scenetype-loop", "error",
            "agent loop %s is not validate, verify, "
            "render, inspect in order"
            % [step.get("step") for step in loop],
            "run validate, verify, render, inspect", "loop")
    for step in loop:
        if not step.get("ok"):
            add("scenetype-loop", "error",
                "loop step %s did not pass" % step.get("step"),
                "pass every loop step", "loop")
        if step.get("step") == "inspect" and \
                int(_f(step.get("frames_checked"), -1)) \
                != total_frames:
            add("scenetype-loop", "error",
                "inspect checked %s frames, rendered %d"
                % (step.get("frames_checked"), total_frames),
                "inspect every rendered frame", "loop")
    for asset in _dicts(d.get("assets")):
        name = str(asset.get("file") or "")
        if "://" in name or name.startswith("//"):
            add("scenetype-assets", "error",
                "asset %r is remote; fonts and assets "
                "must be local files" % name,
                "ship fonts and assets as local files",
                "assets")
        if asset.get("kind") == "font" and not name.lower(
                ).endswith((".ttf", ".otf", ".woff2")):
            add("scenetype-assets", "error",
                "font asset %r is not a local font file" % name,
                "use a local .ttf/.otf/.woff2 font", "assets")
    if d.get("renderer") not in SCENETYPE_LOCAL:
        add("scenetype-local", "error",
            "renderer %r is not local" % d.get("renderer"),
            "render locally", "local")
    for key in ("account", "telemetry"):
        if d.get(key):
            add("scenetype-local", "error",
                "%s %r declared; no account and no usage "
                "data in the local contract"
                % (key, d.get(key)),
                "drop account and telemetry", "local")
    rendered = d.get("rendered")
    complete = isinstance(rendered, dict)
    verified = False
    facts = {}
    try:
        compiled = _scenetype_compile_bundle(d)
    except (ValueError, TypeError) as exc:
        add("scenetype-invalid-input", "error", str(exc),
            "declare a bundle the compiler can hold", "ship")
        compiled = None
    if compiled is not None:
        facts = {"nodes": compiled["nodes"],
                 "backends": len(compiled["backends"]),
                 "patches": compiled["patches"],
                 "frames": total_frames,
                 "compile_hash": compiled["compile_hash"],
                 "scenetype_ready": not any(
                     f["severity"] == "error"
                     for f in findings)}
        if d.get("compile_hash") is not None \
                and compiled["compile_hash"] \
                != d["compile_hash"]:
            add("scenetype-ship", "error",
                "compile hash does not recompute",
                "ship the recomputed compile", "ship")
            facts["scenetype_ready"] = False
        if complete:
            if rendered != compiled:
                add("scenetype-rendered-mismatch", "error",
                    "rendered scenetype compile differs "
                    "from scenetype_compile output",
                    "ship scenetype_compile(...) verbatim",
                    "ship")
            else:
                verified = True
    status = d.get("status", "completed")
    if status not in SCENETYPE_STATUSES:
        add("scenetype-status-unknown", "error",
            "unknown status %r" % (status,),
            "use completed or failed", "ship")
    elif status == "failed":
        add("scenetype-output-failed", "error",
            "scenetype marked failed",
            "re-render the scene; do not ship", "ship")
    return findings, complete, verified, facts


def _scenetype_evaluate(d):
    raw, complete, verified, facts = \
        _scenetype_raw_findings(d)
    accepted = d.get("accepted") if isinstance(d, dict) \
        else []
    accepted = accepted if isinstance(accepted, list) else []
    raw_codes = {f["code"] for f in raw}
    waived, extra = set(), []
    for entry in accepted:
        if not isinstance(entry, dict) \
                or not str(entry.get("reason") or "").strip():
            extra.append(
                {"code": "scenetype-accept-no-reason",
                 "severity": "error",
                 "message": "accepted finding without "
                            "a reason",
                 "hint": "give a reason for every waiver",
                 "guarantee": "accepted"})
            continue
        if entry.get("code") not in raw_codes:
            extra.append(
                {"code": "scenetype-accept-unknown-code",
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


def _scenetype_normalise(d):
    if not isinstance(d, dict):
        raise ValueError("scenetype bundle must be a dict")
    out = {k: d.get(k) for k in
           ("board", "licence", "title", "scene",
            "base_scene", "patches", "draft_errors",
            "unresolved", "renders", "loop", "assets",
            "renderer", "account", "telemetry",
            "compile_hash")}
    out.update({"rendered": d.get("rendered"),
                "status": d.get("status", "completed"),
                "accepted": d.get("accepted") or []})
    return out


def scenetype_plan(d):
    """تخطّط بوابة scenetype: board/licence/title/
    scene/base_scene/patches/renders/loop/assets +
    rendered/status/accepted. الجاهزية تحتاج صفر
    أخطاء واكتمالًا وتحققًا."""
    return _gate_plan("scenetype", _scenetype_normalise,
                      _scenetype_evaluate, d)


scenetype_check = _gate_check_fn(
    "scenetype", "a", _scenetype_evaluate,
    "scenetype_coverage",
    doc="تتحقق من قاموس :func:`scenetype_plan`؛ "
        "النتائج تُشتق من جديد ولا تُوثق.")


scenetype_report = _gate_report_fn(
    "scenetype", scenetype_check,
    doc="نتيجة البوابة + عدّات لكل كود.")


def scenetype_text(plan):
    """ملخص سطر واحد + سطر لكل نتيجة بصيغة
    scenetype الخاصة (الكود ثم الشدة بين قوسين)."""
    result = scenetype_check(plan)
    lines = ["scenetype: %d error(s), %d warning(s), "
             "scenetype_ready=%s — %s"
             % (result["errors"], result["warnings"],
                result["scenetype_ready"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("%s [%s] %s" % (f["code"], f["severity"],
                                      f["message"]))
    return "\n".join(lines)


def scenetype_coverage():
    """ضمانات scenetype الثماني، كلها مفروضة، مع
    تغطية خط صادقة: الوردة البيضاء تعيد الحساب
    بنفسها (المشهد مستند مُنمّط واحد والمدقّق صفر
    أخطاء فيه، وكل خطأ مسودة بإصلاح جاهز وصفر غير
    محلول، والرقع المتدفقة بالتسلسل على الأساس
    تهبط على بصمة المشهد المشحون، وكل المحركات
    المحلية صيّرت بصمات الإطارات نفسها بكسلًا
    ببكسل، وحلقة تحقّق/تأكيد/تصيير/فحص بالترتيب
    والفحص رأى كل إطار، والخطوط والأصول ملفات
    محلية لا تُجلب من بعيد، ومصيّر محلي بلا حساب
    وبلا قياس والتصيير المستضاف المدفوع يحظر)؛
    تصيير المضيف المستضاف المدفوع وحساباته وقياسه
    (brainfish-ai/motion، Apache-2.0 كما دوّنها
    القلم، عقد فقط) تبقى خارجًا."""
    return _gate_coverage(SCENETYPE_GUARANTEES, [
        (g[0], 'covered', g[1][:60])
        for g in SCENETYPE_GUARANTEES])


def _handler(payload):
    """حكم film.scenetype على حزمة معلنة.

    بحمولة فيها title وscene بلا rendered يُجمَّع
    العقد هنا أولًا (mode: "measure")؛ بلا مخرج
    تُحكم الحزمة كما هي (mode: "declared")؛ حزمة
    داخل مفتاح bundle تُفك أولًا."""
    if not isinstance(payload, dict):
        raise ValueError("scenetype needs a dict payload")
    bundle = dict(payload.get("bundle") or payload)
    mode = "declared"
    if not isinstance(bundle.get("rendered"), dict):
        if not bundle.get("title") \
                or bundle.get("scene") is None:
            raise ValueError(
                "scenetype needs rendered, or title+scene")
        bundle["rendered"] = _scenetype_compile_bundle(bundle)
        bundle.setdefault("status", "completed")
        mode = "measure"
    report = scenetype_report(scenetype_plan(bundle))
    report["capability"] = CAPABILITY
    report["mode"] = mode
    if mode == "measure":
        report["rendered"] = bundle["rendered"]
    return report


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        'بوابة مشهد مُنمّط واحد وبكسلات واحدة: المشهد مستند مُنمّط واحد والمدقّق صفر أخطاء فيه بمفاتيح وأنواع وخامات وتخفيفات ومراجع محققة، وكل خطأ مسودة بإصلاح جاهز وصفر غير محلول، والرقع المتدفقة بالتسلسل على المشهد الأساس تهبط على بصمة المشهد المشحون بالضبط، وكل المحركات المحلية صيّرت بصمات الإطارات نفسها بكسلًا ببكسل، وحلقة تحقّق وتأكيد وتصيير وفحص بالترتيب والفحص رأى كل إطار مصيَّر، والخطوط والأصول ملفات محلية لا تُجلب من أصل بعيد، ومصيّر محلي بلا حساب وبلا قياس عن بُعد والتصيير المستضاف المدفوع يحظر، والتجميع يُشحن حرفيًا مبصومًا ولوحة PNG وSVG وبيان وتصدير JSON وCSV قبل الشحن (scenetype typed fixes patch deterministic loop assets local ship scene document)',
        'board{name}, licence, title, scene, base_scene, patches, draft_errors, unresolved, renders, loop, assets, renderer, rendered? | title+scene, accepted?'),
}


def scenetype_demo_bundle():
    scene = {
        "duration_s": 8.0,
        "nodes": [
            {"id": "boat", "kind": "mesh", "material": "clay",
             "position": [0.0, 0.2, 0.0], "scale": 1.0},
            {"id": "lantern", "kind": "sphere",
             "material": "emissive",
             "position": [1.2, 1.4, 0.0], "scale": 0.3},
            {"id": "sea", "kind": "water", "material": "water",
             "position": [0.0, 0.0, 0.0], "scale": 10.0},
            {"id": "title", "kind": "text", "material": "matte",
             "position": [0.0, 2.6, 0.0], "scale": 1.0}],
        "lights": [
            {"id": "key", "kind": "point", "intensity": 2.0},
            {"id": "fill", "kind": "ambient",
             "intensity": 0.4}],
        "camera": {"shots": [
            {"id": "wide", "start_s": 0.0, "end_s": 4.0},
            {"id": "close", "start_s": 4.0, "end_s": 8.0}]},
        "keyframes": [
            {"node": "boat", "t": 0.0, "value": [0.0, 0.2, 0.0],
             "easing": "linear"},
            {"node": "boat", "t": 4.0, "value": [0.0, 0.5, 0.0],
             "easing": "ease-in-out"},
            {"node": "boat", "t": 8.0, "value": [0.0, 0.2, 0.0],
             "easing": "ease-in-out"}],
        "springs": [{"node": "lantern", "stiffness": 40.0,
                     "damping": 6.0}],
        "particles": [{"id": "sparks", "count": 120}],
        "texts": [{"id": "title", "text": "Harbour dawn"}],
        "states": {"names": ["idle", "lit"],
                   "initial": "idle",
                   "transitions": [{"from": "idle",
                                    "to": "lit",
                                    "on": "pointer"}]}}
    base = copy.deepcopy(scene)
    base["nodes"][1]["material"] = "clay"
    base["lights"][0]["intensity"] = 1.0
    patches = [
        {"seq": 1, "ops": [{"op": "set",
                            "path": ["nodes", 1, "material"],
                            "value": "emissive"}]},
        {"seq": 2, "ops": [{"op": "set",
                            "path": ["lights", 0, "intensity"],
                            "value": 2.0}]}]
    frames = [_scenetype_hash({"frame": i}) for i in range(240)]
    bundle = {"board": {"name": "scenetype-harbour-demo"},
              "licence": "contract-only",
              "title": "scenetype-harbour-demo",
              "scene": scene, "base_scene": base,
              "patches": patches,
              "draft_errors": [
                  {"code": "nodes.lantern.materail",
                   "fix": "use 'material'"},
                  {"code": "keyframes.boat.easing",
                   "fix": "use 'ease-in-out'"}],
              "unresolved": 0,
              "renders": [
                  {"backend": "webgpu-local", "format": "mp4",
                   "frames": list(frames)},
                  {"backend": "webgl2-local", "format": "mp4",
                   "frames": list(frames)},
                  {"backend": "native-local", "format": "png",
                   "frames": list(frames)}],
              "loop": [{"step": "validate", "ok": True},
                       {"step": "verify", "ok": True},
                       {"step": "render", "ok": True},
                       {"step": "inspect", "ok": True,
                        "frames_checked": 240}],
              "assets": [{"kind": "font",
                          "file": "fonts/Amiri-Bold.ttf"}],
              "renderer": "native-local",
              "account": None, "telemetry": None}
    compiled = _scenetype_compile_bundle(bundle)
    bundle["compile_hash"] = compiled["compile_hash"]
    bundle["rendered"] = compiled
    return bundle
