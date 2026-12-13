"""Build and verify an editable Living Pen handoff for Blender / MCP for Blender.

This adapter does not start or configure an MCP server. The resulting native
project may be opened manually in a separately authorised Blender session.
"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from . import frame_exchange, unified_scene
from .language_workers import _environment

UPSTREAM = "https://github.com/ahujasid/mcp-for-blender"
SCHEMA = "living-pen.blender-handoff.v1"
# Constant trusted inspector, no source fields or filenames interpolated into code.
_INSPECT = """
import bpy, json
scene = bpy.context.scene
res = {
    'blender_version': bpy.app.version_string,
    'width': scene.get('living_pen_width'),
    'height': scene.get('living_pen_height'),
    'background': list(scene.get('living_pen_background_rgb', [])),
    'paths': []
}
for obj in scene.objects:
    if obj.type != 'CURVE' or len(obj.data.splines) != 1:
        raise ValueError('an imported path must be an editable curve')
    curve = obj.data
    spline = curve.splines[0]
    if spline.type != 'POLY' or len(curve.materials) != 1:
        raise ValueError('unexpected native geometry/material')
    res['paths'].append({
        'id': obj.get('living_pen_stroke_id'),
        'name': obj.name,
        'layer': obj.get('living_pen_layer'),
        'points': [[*(obj.matrix_world @ point.co.to_3d()), point.co.w] for point in spline.points],
        'rgba': list(curve.materials[0].diffuse_color),
        'bevel': curve.bevel_depth,
    })
print('LIVING_PEN_BLENDER_INSPECT:' + json.dumps(res, allow_nan=False, separators=(',', ':')))
"""


def _matches(a, b, tolerance=0.0002):
    return (len(a) == len(b) and all(abs(x-y) <= tolerance for x, y in zip(a, b)))


def _validate_geometry(packet, native):
    if ((native["width"], native["height"], native["background"])
            != (packet["width"], packet["height"], packet["background"])):
        raise ValueError("Blender canvas metadata did not survive reopening")
    paths = native["paths"]
    by_id = {p["id"]: p for p in paths}
    if len(paths) != len(by_id) or set(by_id) != {p["id"] for p in packet["paths"]}:
        raise ValueError("Blender stroke IDs did not survive reopening")
    objects = []
    for idx, s in enumerate(packet["paths"]):
        obj = by_id[s["id"]]
        rgba = [*(x / 255 for x in s["color"]), s["opacity_permille"]/1000]
        if ((obj["layer"] != s["layer"][:64])
                or not _matches(obj["rgba"], rgba, 1e-5)
                or abs(obj["bevel"] - s["width_mpx"]/200_000) > 1e-5
                or len(obj["points"]) != len(s["points"])):
            raise ValueError("Blender stroke metadata did not survive reopening")
        for actual, (x, y) in zip(obj["points"], s["points"]):
            expected = (x/100_000-packet["width"]/200, packet["height"]/200-y/100_000, idx*0.00001, 1)
            if not _matches(actual, expected):
                raise ValueError("Blender editable point differs from Living Pen geometry")
        objects.append(dict(stroke_id=s["id"], object_name=obj["name"], type="CURVE", points=len(s["points"])))
    return objects


def handoff(scene, frame, output, *, approved=False):
    """Write an unused .blend only after Blender reopens and verifies it."""
    if approved is not True:
        raise PermissionError("--approve-write required")
    output = Path(output).absolute()
    if output.suffix.lower() != ".blend" or not output.parent.is_dir():
        raise ValueError("use an unused .blend destination in an existing directory")
    if output.exists() or output.is_symlink():
        raise FileExistsError("output already exists")
    packet = frame_exchange.make_packet(scene, frame)
    raw = frame_exchange.json_bytes(packet)
    if not packet["paths"] or len(raw) > 2_000_000:
        raise ValueError("provide a frame with visible paths and at most 2 MB of geometry")
    blender = shutil.which("blender")
    if not blender:
        raise FileNotFoundError("Blender executable is not on PATH")
    blender = str(Path(blender).resolve())
    common = [blender, "-b", "--factory-startup", "--disable-autoexec"]
    importer = frame_exchange.WORKERS / "stroke-frame-blender.py"
    with tempfile.TemporaryDirectory(prefix=".living-pen-blender-", dir=output.parent) as work:
        base = Path(work)
        packet_file, staged = base/"frame.json", base/"handoff.blend"
        packet_file.write_bytes(raw)
        env = _environment()
        env.update(BLENDER_USER_CONFIG=str(base/"config"), BLENDER_USER_SCRIPTS=str(base/"scripts"))
        options = dict(cwd=work, env=env, capture_output=True, check=True, timeout=90)
        subprocess.run(common + ["--python-exit-code", "8", "--python", str(importer), "--",
                                 str(packet_file), str(staged), "--approve-write"], **options)
        checked = subprocess.run(common + [str(staged), "--python-exit-code", "8", "--python-expr", _INSPECT],
                                 **options).stdout
        marker = b"LIVING_PEN_BLENDER_INSPECT:"
        claims = [line[len(marker):] for line in checked.splitlines() if line.startswith(marker)]
        if len(claims) != 1 or len(claims[0]) > 8_000_000:
            raise ValueError("Blender did not produce a bounded inspection receipt")
        native = json.loads(claims[0])
        objects = _validate_geometry(packet, native)
        with staged.open("rb") as src:
            if src.read(7) != b"BLENDER":
                raise ValueError("Blender did not produce a native project file")
            src.seek(0)
            digest = hashlib.file_digest(src, "sha256").hexdigest()
            src.seek(0)
            started = False
            try:
                with output.open("xb") as dst:
                    started = True
                    shutil.copyfileobj(src, dst)
            except OSError:
                if started:
                    output.unlink(missing_ok=True)
                raise
    return dict(ok=True, schema=SCHEMA, output=str(output), frame=frame,
                sha256=digest, input_sha256=hashlib.sha256(raw).hexdigest(),
                blender_version=native["blender_version"], native_reopened=True,
                editable_objects=objects, approximations=packet["approximations"],
                mcp=dict(upstream=UPSTREAM, status="manual_handoff_only",
                         steps=["Open the verified .blend in your trusted Blender session.",
                                "If separately authorised and already configured, use your MCP for Blender client to inspect the scene."],
                         live_server_tested=False, executed_arbitrary_code_from_client=False))


def handle(args):
    try:
        if not args.approve_write:
            raise PermissionError("--approve-write required")
        print(json.dumps(handoff(unified_scene.load(args.scene), args.frame, args.out, approved=True), ensure_ascii=False))
        return 0
    except PermissionError as exc:
        print(json.dumps(dict(ok=False, error=str(exc))))
        return 3
    except subprocess.SubprocessError:
        print(json.dumps(dict(ok=False, error="Blender did not build or reopen the verified project")))
        return 1
    except (OSError, ValueError, TypeError) as exc:
        print(json.dumps(dict(ok=False, error=str(exc))))
        return 1


def register(actions):
    p = actions.add_parser("creative-blender", help="create and verify an editable native Blender/MCP handoff")
    p.add_argument("scene", help="Living Pen unified scene JSON")
    p.add_argument("--frame", type=int, default=0)
    p.add_argument("--out", required=True)
    p.add_argument("--approve-write", action="store_true")
    p.set_defaults(ext_func=handle)
