"""مولّد سكربت مشهد Blender من مواصفة معلنة (blender.bpyscene).

مصدر الدراسة: توثيق Blender الرسمي — Python API Quickstart
(docs.blender.org/api/current/info_quickstart.html) ودليل الإضافات
في الدليل (Add-on Tutorial, Manual 4.4)، قُرئا كاملين 2026-12-12.
الدليل CC BY-SA 4.0 مع استثناء السكربتات من الترخيص؛ لذلك لم
يُنسخ أي نص أو كود: القواعد بصياغتنا والكود أصلي بالكامل.
Blender نفسه GPL وغير مثبّت هنا، فلا يُدّعى أن مشهدًا بُني أو
رُندر؛ الإثبات المحلي: تحليل AST + تشغيل جاف على bpy وهمي يسجّل
الاستدعاءات. التشغيل الحقيقي لاحقًا عبر film.blender_connect
(خطوة صفر) أو film.blendermcp (عقد MCP) — هذه الوحدة تولّد
السكربت فقط ولا تتصل بشيء.

أسلوب التوليد (من قواعد الدراسة):
- بيانات أولًا: bpy.data.*.new + collection.objects.link بدل
  bpy.ops حيثما أمكن، لأن المشغّلات تعتمد على السياق وpoll()
  وقد تفشل في الخلفية؛ ops تُحجز للحفظ والرندر فقط.
- أسماء لا فهارس: الوصول بالاسم لأن فهرس العضو قد يتغيّر.
- كل قيمة من المواصفة تدخل السكربت عبر repr() فقط، فلا حقن كود.
"""

import ast
import hashlib
import math
import sys
import types

CAPABILITY = "blender.bpyscene"

SOURCE_NOTE = {
    "studied": [
        "https://docs.blender.org/api/current/info_quickstart.html",
        "https://docs.blender.org/manual/nb/4.4/advanced/scripting/addon_tutorial.html",
    ],
    "licence": "Blender Manual CC BY-SA 4.0 (scripts excluded); "
               "Blender itself GPL; nothing copied, rules own-words, code original",
    "read_status": "both chapters read in full 2026-12-12; no Blender book "
                   "read in full (PARTIAL for the book track, not counted)",
}

_OBJECT_TYPES = ("cube", "sphere", "cylinder", "plane", "camera", "light")
_LIGHT_TYPES = ("POINT", "SUN", "SPOT", "AREA")
_ENGINES = {"CYCLES": "CYCLES", "EEVEE": "BLENDER_EEVEE_NEXT",
            "BLENDER_EEVEE_NEXT": "BLENDER_EEVEE_NEXT",
            "BLENDER_EEVEE": "BLENDER_EEVEE_NEXT",
            "WORKBENCH": "BLENDER_WORKBENCH"}
_SPEC_KEYS = {"name", "clear_scene", "collections", "materials", "objects",
              "render", "world", "save_as", "render_still",
              "render_animation", "active_camera"}
_OBJECT_KEYS = {"name", "type", "location", "rotation_deg", "scale", "size",
                "radius", "depth", "segments", "material", "collection",
                "lens", "light_type", "energy", "color", "keyframes",
                "parent"}
_MATERIAL_KEYS = {"base_color", "metallic", "roughness", "alpha",
                  "emission", "emission_strength", "ior"}
_RENDER_KEYS = {"engine", "resolution", "percentage", "samples", "filepath",
                "film_transparent", "frame_start", "frame_end", "fps",
                "file_format"}
_KEYFRAME_KEYS = {"frame", "location", "rotation_deg", "scale"}
_FORBIDDEN_CALLS = {"eval", "exec", "compile", "__import__", "open",
                    "os.system", "os.popen", "subprocess.run",
                    "subprocess.Popen", "shutil.rmtree"}


def _num(value, label, lo=None, hi=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or not math.isfinite(value):
        raise ValueError("%s must be a finite number" % label)
    if lo is not None and value < lo:
        raise ValueError("%s must be >= %s" % (label, lo))
    if hi is not None and value > hi:
        raise ValueError("%s must be <= %s" % (label, hi))
    return float(value)


def _vec(value, label, length=3, lo=None, hi=None):
    if not isinstance(value, (list, tuple)) or len(value) != length:
        raise ValueError("%s must be %d numbers" % (label, length))
    return tuple(_num(v, label, lo, hi) for v in value)


def _name(value, label):
    if not isinstance(value, str) or not value.strip() or len(value) > 63:
        raise ValueError("%s must be a non-empty name (<=63 chars)" % label)
    return value


def _check_keys(obj, allowed, label):
    if not isinstance(obj, dict):
        raise ValueError("%s must be a dict" % label)
    extra = set(obj) - allowed
    if extra:
        raise ValueError("%s has unknown keys: %s"
                         % (label, ", ".join(sorted(extra))))


def _validate_spec(spec):
    _check_keys(spec, _SPEC_KEYS, "spec")
    out = {"name": _name(spec.get("name", "WhiteRoseScene"), "spec.name"),
           "clear_scene": bool(spec.get("clear_scene", True))}
    collections = spec.get("collections") or []
    if not isinstance(collections, list) or len(collections) > 64:
        raise ValueError("collections must be a list (<=64)")
    out["collections"] = []
    seen = set()
    for c in collections:
        entry = {"name": _name(c, "collection")} if isinstance(c, str) else c
        _check_keys(entry, {"name", "parent"}, "collection")
        entry = {"name": _name(entry.get("name"), "collection.name"),
                 "parent": entry.get("parent")}
        if entry["name"] in seen:
            raise ValueError("duplicate collection %r" % entry["name"])
        if entry["parent"] is not None and entry["parent"] not in seen:
            raise ValueError("collection parent %r must be declared first"
                             % entry["parent"])
        seen.add(entry["name"])
        out["collections"].append(entry)

    materials = spec.get("materials") or {}
    if isinstance(materials, list):
        materials = {m.get("name"): {k: v for k, v in m.items()
                                     if k != "name"}
                     for m in materials if isinstance(m, dict)}
    if not isinstance(materials, dict) or len(materials) > 128:
        raise ValueError("materials must be a dict or list (<=128)")
    out["materials"] = {}
    for mname, mat in materials.items():
        _name(mname, "material name")
        _check_keys(mat, _MATERIAL_KEYS, "material %s" % mname)
        clean = {}
        if "base_color" in mat:
            clean["base_color"] = _vec(mat["base_color"], "base_color",
                                       4, 0.0, 1.0)
        if "emission" in mat:
            clean["emission"] = _vec(mat["emission"], "emission", 4, 0.0, 1.0)
        for key, lo, hi in (("metallic", 0, 1), ("roughness", 0, 1),
                            ("alpha", 0, 1), ("emission_strength", 0, None),
                            ("ior", 1.0, 3.0)):
            if key in mat:
                clean[key] = _num(mat[key], key, lo, hi)
        out["materials"][mname] = clean

    objects = spec.get("objects")
    if not isinstance(objects, list) or not 1 <= len(objects) <= 512:
        raise ValueError("objects must be a list of 1..512")
    out["objects"] = []
    names = set()
    for obj in objects:
        _check_keys(obj, _OBJECT_KEYS, "object")
        otype = obj.get("type")
        if otype not in _OBJECT_TYPES:
            raise ValueError("object type must be one of %s"
                             % (", ".join(_OBJECT_TYPES)))
        entry = {"name": _name(obj.get("name"), "object.name"),
                 "type": otype,
                 "location": _vec(obj.get("location", (0, 0, 0)), "location"),
                 "rotation_deg": _vec(obj.get("rotation_deg", (0, 0, 0)),
                                      "rotation_deg")}
        if entry["name"] in names:
            raise ValueError("duplicate object %r" % entry["name"])
        scale = obj.get("scale", (1, 1, 1))
        entry["scale"] = (_vec((scale, scale, scale), "scale")
                          if isinstance(scale, (int, float))
                          and not isinstance(scale, bool)
                          else _vec(scale, "scale"))
        if any(s == 0 for s in entry["scale"]):
            raise ValueError("scale must be non-zero")
        if otype in ("cube", "plane"):
            entry["size"] = _num(obj.get("size", 2.0), "size", 1e-6)
        if otype in ("sphere", "cylinder"):
            entry["radius"] = _num(obj.get("radius", 1.0), "radius", 1e-6)
            entry["segments"] = int(_num(obj.get("segments", 32),
                                         "segments", 3, 256))
        if otype == "cylinder":
            entry["depth"] = _num(obj.get("depth", 2.0), "depth", 1e-6)
        if otype == "camera":
            entry["lens"] = _num(obj.get("lens", 50.0), "lens", 1.0, 1000.0)
        if otype == "light":
            ltype = obj.get("light_type", "POINT")
            if ltype not in _LIGHT_TYPES:
                raise ValueError("light_type must be one of %s"
                                 % (", ".join(_LIGHT_TYPES)))
            entry["light_type"] = ltype
            entry["energy"] = _num(obj.get("energy", 1000.0), "energy", 0.0)
            entry["color"] = _vec(obj.get("color", (1, 1, 1)), "color",
                                  3, 0.0, 1.0)
        if obj.get("material") is not None:
            if obj["material"] not in out["materials"]:
                raise ValueError("object %r uses undeclared material %r"
                                 % (entry["name"], obj["material"]))
            entry["material"] = obj["material"]
        if obj.get("collection") is not None:
            if obj["collection"] not in seen:
                raise ValueError("object %r uses undeclared collection %r"
                                 % (entry["name"], obj["collection"]))
            entry["collection"] = obj["collection"]
        if obj.get("parent") is not None:
            if obj["parent"] not in names:
                raise ValueError("parent %r must be declared before %r"
                                 % (obj["parent"], entry["name"]))
            entry["parent"] = obj["parent"]
        keyframes = obj.get("keyframes") or []
        if not isinstance(keyframes, list) or len(keyframes) > 256:
            raise ValueError("keyframes must be a list (<=256)")
        entry["keyframes"] = []
        for kf in keyframes:
            _check_keys(kf, _KEYFRAME_KEYS, "keyframe")
            frame = kf.get("frame")
            if isinstance(frame, bool) or not isinstance(frame, int) \
                    or not 0 <= frame <= 100000:
                raise ValueError("keyframe frame must be int 0..100000")
            clean = {"frame": frame}
            for key in ("location", "rotation_deg", "scale"):
                if key in kf:
                    clean[key] = _vec(kf[key], "keyframe." + key)
            if len(clean) == 1:
                raise ValueError("keyframe needs location/rotation_deg/scale")
            entry["keyframes"].append(clean)
        names.add(entry["name"])
        out["objects"].append(entry)

    render = spec.get("render") or {}
    _check_keys(render, _RENDER_KEYS, "render")
    engine = str(render.get("engine", "EEVEE")).upper()
    if engine not in _ENGINES:
        raise ValueError("render.engine must be CYCLES, EEVEE or WORKBENCH")
    res = render.get("resolution", (1920, 1080))
    if not isinstance(res, (list, tuple)) or len(res) != 2:
        raise ValueError("render.resolution must be [x, y]")
    out["render"] = {
        "engine": _ENGINES[engine],
        "resolution": tuple(int(_num(v, "resolution", 16, 16384))
                            for v in res),
        "percentage": int(_num(render.get("percentage", 100),
                               "percentage", 1, 100)),
        "samples": int(_num(render.get("samples", 64), "samples", 1, 65536)),
        "filepath": render.get("filepath"),
        "film_transparent": bool(render.get("film_transparent", False)),
        "frame_start": int(_num(render.get("frame_start", 1),
                                "frame_start", 0, 100000)),
        "frame_end": int(_num(render.get("frame_end", 250),
                              "frame_end", 0, 100000)),
        "fps": int(_num(render.get("fps", 24), "fps", 1, 240)),
        "file_format": render.get("file_format", "PNG"),
    }
    if out["render"]["frame_end"] < out["render"]["frame_start"]:
        raise ValueError("frame_end must be >= frame_start")
    if out["render"]["file_format"] not in ("PNG", "JPEG", "OPEN_EXR",
                                           "FFMPEG"):
        raise ValueError("file_format must be PNG/JPEG/OPEN_EXR/FFMPEG")
    for key in ("filepath",):
        if out["render"][key] is not None and \
                not isinstance(out["render"][key], str):
            raise ValueError("render.filepath must be a string")
    world = spec.get("world")
    if world is not None:
        _check_keys(world, {"color", "strength"}, "world")
        out["world"] = {
            "color": _vec(world.get("color", (0.05, 0.05, 0.05)),
                          "world.color", 4, 0.0, 1.0),
            "strength": _num(world.get("strength", 1.0),
                             "world.strength", 0.0)}
    out["save_as"] = spec.get("save_as")
    if out["save_as"] is not None and not isinstance(out["save_as"], str):
        raise ValueError("save_as must be a string path")
    out["render_still"] = bool(spec.get("render_still", False))
    out["render_animation"] = bool(spec.get("render_animation", False))
    if out["render_still"] and out["render_animation"]:
        raise ValueError("render_still and render_animation are exclusive")
    active = spec.get("active_camera")
    cameras = [o["name"] for o in out["objects"] if o["type"] == "camera"]
    if active is not None and active not in cameras:
        raise ValueError("active_camera %r is not a declared camera" % active)
    out["active_camera"] = active or (cameras[0] if cameras else None)
    return out


_HELPERS = '''
import math

import bpy


def _mesh(name, verts, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    return mesh


def _cube_mesh(name, size):
    h = size / 2.0
    verts = [(x, y, z) for z in (-h, h) for y in (-h, h) for x in (-h, h)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
             (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return _mesh(name, verts, faces)


def _plane_mesh(name, size):
    h = size / 2.0
    verts = [(-h, -h, 0.0), (h, -h, 0.0), (h, h, 0.0), (-h, h, 0.0)]
    return _mesh(name, verts, [(0, 1, 2, 3)])


def _sphere_mesh(name, radius, segments):
    rings = max(3, segments // 2)
    verts = [(0.0, 0.0, radius)]
    for r in range(1, rings):
        phi = math.pi * r / rings
        for s in range(segments):
            theta = 2.0 * math.pi * s / segments
            verts.append((radius * math.sin(phi) * math.cos(theta),
                          radius * math.sin(phi) * math.sin(theta),
                          radius * math.cos(phi)))
    verts.append((0.0, 0.0, -radius))
    faces = []
    for s in range(segments):
        faces.append((0, 1 + (s + 1) % segments, 1 + s))
    for r in range(rings - 2):
        a = 1 + r * segments
        b = a + segments
        for s in range(segments):
            n = (s + 1) % segments
            faces.append((a + s, a + n, b + n, b + s))
    last = len(verts) - 1
    base = 1 + (rings - 2) * segments
    for s in range(segments):
        faces.append((base + s, base + (s + 1) % segments, last))
    return _mesh(name, verts, faces)


def _cylinder_mesh(name, radius, depth, segments):
    h = depth / 2.0
    verts = []
    for z in (-h, h):
        for s in range(segments):
            theta = 2.0 * math.pi * s / segments
            verts.append((radius * math.cos(theta),
                          radius * math.sin(theta), z))
    faces = []
    for s in range(segments):
        n = (s + 1) % segments
        faces.append((s, n, segments + n, segments + s))
    faces.append(tuple(reversed(range(segments))))
    faces.append(tuple(range(segments, 2 * segments)))
    return _mesh(name, verts, faces)


def _material(name, params):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = tree.nodes.new("ShaderNodeBsdfPrincipled")
        out = tree.nodes.get("Material Output")
        if out is None:
            out = tree.nodes.new("ShaderNodeOutputMaterial")
        tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    inputs = bsdf.inputs
    # Input names differ across Blender versions; set what exists.
    for key, value in params.items():
        names = {"base_color": ("Base Color",),
                 "metallic": ("Metallic",),
                 "roughness": ("Roughness",),
                 "alpha": ("Alpha",),
                 "ior": ("IOR",),
                 "emission": ("Emission Color", "Emission"),
                 "emission_strength": ("Emission Strength",)}[key]
        for socket in names:
            if socket in inputs:
                inputs[socket].default_value = value
                break
    return mat

'''


def build_bpy_script(spec):
    """Scene-spec dict -> deterministic bpy Python script (str).

    Raises ValueError on any invalid spec; nothing is executed here.
    Run the result inside Blender, e.g.
    ``blender -b --factory-startup --python scene.py``.
    """
    s = _validate_spec(spec)
    lines = ['"""Generated by White Rose blender.bpyscene from a declared '
             'spec.',
             'Scene: %s. Data-API first; ops only for save/render."""'
             % s["name"].replace('"', "'"),
             _HELPERS,
             "scene = bpy.context.scene",
             "scene.name = %r" % s["name"]]
    if s["clear_scene"]:
        lines += ["for _obj in list(bpy.data.objects):",
                  "    bpy.data.objects.remove(_obj, do_unlink=True)"]
    lines.append("collections = {}")
    for c in s["collections"]:
        lines.append("collections[%r] = bpy.data.collections.new(%r)"
                     % (c["name"], c["name"]))
        parent = ("collections[%r]" % c["parent"]) if c["parent"] \
            else "scene.collection"
        lines.append("%s.children.link(collections[%r])"
                     % (parent, c["name"]))
    lines.append("materials = {}")
    for mname, mat in s["materials"].items():
        params = {k: (tuple(v) if isinstance(v, tuple) else v)
                  for k, v in mat.items()}
        lines.append("materials[%r] = _material(%r, %r)"
                     % (mname, mname, params))
    lines.append("objects = {}")
    for o in s["objects"]:
        n = o["name"]
        if o["type"] == "cube":
            data = "_cube_mesh(%r, %r)" % (n + "Mesh", o["size"])
        elif o["type"] == "plane":
            data = "_plane_mesh(%r, %r)" % (n + "Mesh", o["size"])
        elif o["type"] == "sphere":
            data = "_sphere_mesh(%r, %r, %r)" % (n + "Mesh", o["radius"],
                                                 o["segments"])
        elif o["type"] == "cylinder":
            data = "_cylinder_mesh(%r, %r, %r, %r)" % (
                n + "Mesh", o["radius"], o["depth"], o["segments"])
        elif o["type"] == "camera":
            lines.append("_data = bpy.data.cameras.new(%r)" % n)
            lines.append("_data.lens = %r" % o["lens"])
            data = "_data"
        else:  # light
            lines.append("_data = bpy.data.lights.new(%r, type=%r)"
                         % (n, o["light_type"]))
            lines.append("_data.energy = %r" % o["energy"])
            lines.append("_data.color = %r" % (o["color"],))
            data = "_data"
        lines.append("objects[%r] = bpy.data.objects.new(%r, %s)"
                     % (n, n, data))
        target = ("collections[%r]" % o["collection"]) if o.get("collection") \
            else "scene.collection"
        lines.append("%s.objects.link(objects[%r])" % (target, n))
        if o.get("parent"):
            lines.append("objects[%r].parent = objects[%r]"
                         % (n, o["parent"]))
        lines.append("objects[%r].location = %r" % (n, o["location"]))
        rot = tuple(math.radians(d) for d in o["rotation_deg"])
        lines.append("objects[%r].rotation_euler = %r" % (n, rot))
        lines.append("objects[%r].scale = %r" % (n, o["scale"]))
        if o.get("material"):
            lines.append("objects[%r].data.materials.append(materials[%r])"
                         % (n, o["material"]))
        for kf in o["keyframes"]:
            if "location" in kf:
                lines.append("objects[%r].location = %r"
                             % (n, kf["location"]))
                lines.append("objects[%r].keyframe_insert("
                             "data_path='location', frame=%r)"
                             % (n, kf["frame"]))
            if "rotation_deg" in kf:
                krot = tuple(math.radians(d) for d in kf["rotation_deg"])
                lines.append("objects[%r].rotation_euler = %r" % (n, krot))
                lines.append("objects[%r].keyframe_insert("
                             "data_path='rotation_euler', frame=%r)"
                             % (n, kf["frame"]))
            if "scale" in kf:
                lines.append("objects[%r].scale = %r" % (n, kf["scale"]))
                lines.append("objects[%r].keyframe_insert("
                             "data_path='scale', frame=%r)"
                             % (n, kf["frame"]))
    if s["active_camera"]:
        lines.append("scene.camera = objects[%r]" % s["active_camera"])
    if s.get("world"):
        lines += ["_world = bpy.data.worlds.new(%r)" % (s["name"] + "World"),
                  "_world.use_nodes = True",
                  "_bg = _world.node_tree.nodes.get('Background')",
                  "if _bg is not None:",
                  "    _bg.inputs['Color'].default_value = %r"
                  % (s["world"]["color"],),
                  "    _bg.inputs['Strength'].default_value = %r"
                  % s["world"]["strength"],
                  "scene.world = _world"]
    r = s["render"]
    if r["engine"] == "BLENDER_EEVEE_NEXT":
        lines += ["try:",
                  "    scene.render.engine = 'BLENDER_EEVEE_NEXT'",
                  "except (TypeError, ValueError):",
                  "    scene.render.engine = 'BLENDER_EEVEE'"]
    else:
        lines.append("scene.render.engine = %r" % r["engine"])
    lines += ["scene.render.resolution_x = %r" % r["resolution"][0],
              "scene.render.resolution_y = %r" % r["resolution"][1],
              "scene.render.resolution_percentage = %r" % r["percentage"],
              "scene.render.film_transparent = %r" % r["film_transparent"],
              "scene.render.image_settings.file_format = %r"
              % r["file_format"],
              "scene.frame_start = %r" % r["frame_start"],
              "scene.frame_end = %r" % r["frame_end"],
              "scene.render.fps = %r" % r["fps"]]
    if r["filepath"]:
        lines.append("scene.render.filepath = %r" % r["filepath"])
    if r["engine"] == "CYCLES":
        lines.append("scene.cycles.samples = %r" % r["samples"])
    elif r["engine"] == "BLENDER_EEVEE_NEXT":
        lines.append("scene.eevee.taa_render_samples = %r" % r["samples"])
    if s["save_as"]:
        lines.append("bpy.ops.wm.save_as_mainfile(filepath=%r)"
                     % s["save_as"])
    if s["render_still"]:
        lines.append("bpy.ops.render.render(write_still=True)")
    if s["render_animation"]:
        lines.append("bpy.ops.render.render(animation=True)")
    lines.append("print('WR_BPYSCENE_OK', %r, len(objects))" % s["name"])
    return "\n".join(lines) + "\n"


def validate_bpy_script(src):
    """Static check: parses, imports bpy, no forbidden calls.

    Returns dict {ok, errors[], bpy_calls, ops_calls[], sha256, lines}.
    """
    result = {"ok": False, "errors": [], "bpy_calls": 0, "ops_calls": [],
              "sha256": hashlib.sha256(src.encode("utf-8")).hexdigest()
              if isinstance(src, str) else None,
              "lines": src.count("\n") + 1 if isinstance(src, str) else 0}
    if not isinstance(src, str) or not src.strip():
        result["errors"].append("script must be non-empty text")
        return result
    try:
        tree = ast.parse(src)
    except SyntaxError as exc:
        result["errors"].append("syntax error line %s: %s"
                                % (exc.lineno, exc.msg))
        return result
    imports_bpy = False
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports_bpy |= any(a.name == "bpy" for a in node.names)
        elif isinstance(node, ast.Call):
            parts = []
            func = node.func
            while isinstance(func, ast.Attribute):
                parts.append(func.attr)
                func = func.value
            if isinstance(func, ast.Name):
                parts.append(func.id)
                dotted = ".".join(reversed(parts))
                if dotted.startswith("bpy."):
                    result["bpy_calls"] += 1
                    if dotted.startswith("bpy.ops."):
                        result["ops_calls"].append(dotted)
                if dotted in _FORBIDDEN_CALLS or \
                        dotted.split(".")[0] in ("subprocess",):
                    result["errors"].append("forbidden call: %s" % dotted)
    if not imports_bpy:
        result["errors"].append("script does not import bpy")
    result["ops_calls"] = sorted(set(result["ops_calls"]))
    result["ok"] = not result["errors"]
    return result


class _Stub:
    """Recording stand-in for any bpy data-block / attribute chain."""

    def __init__(self, log, path):
        object.__setattr__(self, "_log", log)
        object.__setattr__(self, "_path", path)
        object.__setattr__(self, "_children", {})

    def __getattr__(self, item):
        if item.startswith("_"):
            raise AttributeError(item)
        children = object.__getattribute__(self, "_children")
        if item not in children:
            children[item] = _Stub(object.__getattribute__(self, "_log"),
                                   object.__getattribute__(self, "_path")
                                   + "." + item)
        return children[item]

    def __setattr__(self, item, value):
        if item.startswith("_"):
            object.__setattr__(self, item, value)
            return
        object.__getattribute__(self, "_log").append(
            {"call": object.__getattribute__(self, "_path") + "." + item,
             "set": _plain(value)})

    def __call__(self, *args, **kwargs):
        path = object.__getattribute__(self, "_path")
        object.__getattribute__(self, "_log").append(
            {"call": path, "args": _plain(args), "kwargs": _plain(kwargs)})
        return _Stub(object.__getattribute__(self, "_log"), path + "()")

    def __contains__(self, _item):
        return False  # node/socket lookups miss -> fallback path is taken

    def __getitem__(self, key):
        return _Stub(object.__getattribute__(self, "_log"),
                     object.__getattribute__(self, "_path")
                     + "[%r]" % (key,))

    def __iter__(self):
        return iter(())

    def __len__(self):
        return 0


def _plain(value):
    if isinstance(value, _Stub):
        return "<%s>" % object.__getattribute__(value, "_path")
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _plain(v) for k, v in value.items()}
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return repr(value)[:120]


def _stub_bpy(log):
    bpy = types.ModuleType("bpy")
    root = _Stub(log, "bpy")
    bpy.data = root.data
    bpy.context = root.context
    bpy.ops = root.ops
    bpy.types = root.types
    bpy.utils = root.utils
    # nodes.get(...) must return None so the create-and-link path runs.
    def _get_none(*_a, **_k):
        return None
    scene = bpy.context.scene
    return bpy, scene, _get_none


def dry_run(spec):
    """Build the script and exec it against a recording fake bpy.

    Proves the generated code runs end-to-end (every bpy touch is
    recorded) without Blender installed. Returns a JSON-able summary;
    raises ValueError for an invalid spec, RuntimeError if the
    generated script itself fails under the stub.
    """
    src = build_bpy_script(spec)
    check = validate_bpy_script(src)
    if not check["ok"]:
        raise RuntimeError("generated script failed validation: %s"
                           % check["errors"])
    log = []
    bpy, _scene, _get_none = _stub_bpy(log)
    # Patch every .nodes.get reachable through the stub tree lazily:
    # _Stub.__call__ returns a stub, and `is None` checks in the script
    # would be False. Instead pre-seed nothing; the script's fallback
    # is exercised by making .get return None via a wrapper class.
    original_getattr = _Stub.__getattr__

    def patched(self, item):
        child = original_getattr(self, item)
        if item == "get" and object.__getattribute__(
                self, "_path").endswith(".nodes"):
            return lambda *a, **k: None
        return child

    namespace = {"__name__": "__wr_dry_run__"}
    saved = sys.modules.get("bpy")
    sys.modules["bpy"] = bpy
    _Stub.__getattr__ = patched
    try:
        exec(compile(src, "<wr-bpyscene>", "exec"), namespace)
    except Exception as exc:
        raise RuntimeError("dry-run failed: %s: %s"
                           % (type(exc).__name__, exc)) from exc
    finally:
        _Stub.__getattr__ = original_getattr
        if saved is None:
            sys.modules.pop("bpy", None)
        else:
            sys.modules["bpy"] = saved
    calls = [entry["call"] for entry in log]
    summary = {
        "ok": True,
        "blender_present": False,
        "note": "stub dry-run only; no scene built or rendered",
        "script_sha256": check["sha256"],
        "script_lines": check["lines"],
        "recorded": len(log),
        "objects_created": sum(1 for c in calls
                               if c == "bpy.data.objects.new"),
        "collections_created": sum(1 for c in calls
                                   if c == "bpy.data.collections.new"),
        "materials_created": sum(1 for c in calls
                                 if c == "bpy.data.materials.new"),
        "meshes_created": sum(1 for c in calls
                              if c == "bpy.data.meshes.new"),
        "keyframes": sum(1 for c in calls if c.endswith(".keyframe_insert")),
        "ops_calls": sorted({c for c in calls if c.startswith("bpy.ops.")}),
        "calls": log,
    }
    return summary


def _handler(payload):
    if not isinstance(payload, dict):
        raise ValueError("bpyscene needs a dict payload")
    spec = payload.get("spec", payload)
    script = build_bpy_script(spec)
    result = {"capability": CAPABILITY, "script": script,
              "validation": validate_bpy_script(script),
              "source": SOURCE_NOTE}
    if payload.get("dry_run", True):
        run = dry_run(spec)
        run.pop("calls", None)
        result["dry_run"] = run
    return result


HANDLERS = {CAPABILITY: _handler}
INFO = {
    CAPABILITY: (
        "توليد سكربت bpy أصلي من مواصفة مشهد معلنة: مجسمات وكاميرا "
        "وإضاءة وخامات Principled ومفاتيح حركة ومجموعات وإعدادات رندر "
        "Cycles/EEVEE وحفظ ورندر، بأسلوب البيانات أولًا، مع تحقق "
        "AST وتشغيل جاف على bpy وهمي يسجّل الاستدعاءات؛ Blender "
        "غير مثبّت فلا يُدّعى مشهد أو رندر حقيقي",
        "spec{name?,clear_scene?,collections[],materials{},objects[]"
        "{name,type:cube|sphere|cylinder|plane|camera|light,location,"
        "rotation_deg,scale,material,collection,keyframes[]},render"
        "{engine,resolution,samples,filepath},world?,save_as?,"
        "render_still?,render_animation?}, dry_run?"),
}
