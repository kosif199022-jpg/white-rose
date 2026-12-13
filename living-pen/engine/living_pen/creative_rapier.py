"""Replay a trusted fixed React Three Rapier physics rig on Pen stroke geometry."""
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
from xml.etree import ElementTree as ET

from .frame_exchange import json_bytes, make_packet, svg_bytes
from .language_workers import _environment
from .unified_scene import load

WORKER = Path(__file__).resolve().parent / "workers" / "creative-rapier.cjs"
NS = "http://www.w3.org/2000/svg"
NATIVE = "living-pen.rapier-native.v1"
SCHEMA = "living-pen.rapier-motion.v1"


def verify_native(result):
    """Use analytic free fall and bounded floor collision / rebound checks."""
    if (not isinstance(result, dict) or
            tuple(result.get(k) for k in ("schema", "backend", "version", "rapier", "fps")) !=
            (NATIVE, "react-three-rapier", "2.2.0", "0.19.2", 60)):
        raise ValueError("unexpected React Three Rapier receipt")
    poses = result.get("poses")
    if (not isinstance(poses, list) or len(poses) != 121 or
            any(not isinstance(p, list) or len(p) != 3 or
                any(type(x) not in (float, int) or not -4 <= x <= 4 for x in p) for p in poses)):
        raise ValueError("invalid Rapier pose budget")
    y = [p[1] for p in poses]
    if (any(abs(p[0]) > 1e-4 or abs(p[2]) > 1e-4 for p in poses) or
            any(abs(y[i] - (3 - 0.5 * 9.81 * (i / 60) ** 2)) > 0.025 for i in range(42)) or
            any(v < 0.19 or v > 3.00001 for v in y) or
            not 44 <= min(range(70), key=y.__getitem__) <= 46 or
            not 0.36 < max(y[48:67]) < 0.65 or
            not all(0.23 < v < 0.27 for v in y[-15:])):
        raise ValueError("native motion failed free-fall, rebound or resting-contact oracle")
    return poses


def native(runtime_profile):
    if not runtime_profile:
        raise FileNotFoundError("pass the trusted React Three Rapier profile with --profile")
    profile = Path(runtime_profile).resolve()
    if not (profile / "node_modules" / "@react-three" / "rapier" / "package.json").is_file():
        raise FileNotFoundError("React Three Rapier profile is not installed")
    exe = shutil.which("node")
    if exe is None:
        raise FileNotFoundError("Node.js is required")
    with tempfile.TemporaryDirectory(prefix="pen-rapier-") as cwd:
        process = subprocess.run([str(Path(exe).resolve()), str(WORKER), str(profile)],
                                 cwd=cwd, env=_environment(), stdin=subprocess.DEVNULL,
                                 capture_output=True, timeout=25)
    if process.returncode:
        raise RuntimeError("trusted React Three Rapier worker failed: " +
                           process.stderr[-600:].decode("utf-8", "replace").strip())
    if len(process.stdout) > 32000:
        raise ValueError("oversized Rapier receipt")
    result = json.loads(process.stdout)
    verify_native(result)
    return result


def motion(packet, stroke, result):
    poses = verify_native(result)
    matching = [p for p in packet["paths"] if p["id"] == stroke]
    if len(matching) != 1:
        raise ValueError("choose one visible stroke ID for the physics motion")
    points = matching[0]["points"]
    half = math.ceil(matching[0]["width_mpx"] / 2)
    y0 = min(y for _, y in points) - half
    y1 = max(y for _, y in points) + half
    space = packet["height"] * 1000 - y1 - 2000
    if (y0 < 0 or space < 4000 or min(x for x, _ in points) < half or
            max(x for x, _ in points) + half > packet["width"] * 1000):
        raise ValueError("stroke needs enough room inside the canvas to fall")
    scale = min(packet["height"] * 245, space / (3 - min(p[1] for p in poses)))
    return dict(schema=SCHEMA, backend=result["backend"], react_three_rapier=result["version"],
                rapier=result["rapier"], fallback=False, fps=60, duration_seconds=2,
                source_sha256=hashlib.sha256(json_bytes(packet)).hexdigest(), stroke=stroke,
                y_down_offsets_mpx=[round((3 - p[1]) * scale) for p in poses], world_xyz=poses,
                geometry=packet)


def animated_svg(plan):
    root = ET.fromstring(svg_bytes(plan["geometry"]))
    line = next(node for node in root.iter(f"{{{NS}}}polyline") if node.get("data-stroke") == plan["stroke"])
    ET.SubElement(line, f"{{{NS}}}animateTransform", {
        "attributeName": "transform", "type": "translate", "dur": "2s",
        "values": ";".join(f"0 {y / 1000:.3f}" for y in plan["y_down_offsets_mpx"]),
        "fill": "freeze", "calcMode": "linear",
    })
    # Use XML rather than embedding executable JavaScript or user markup.
    return ET.tostring(root, encoding="utf-8", xml_declaration=True, default_namespace=None)


def export(scene, stroke, frame, profile, destination, *, approved=False):
    if approved is not True:
        raise PermissionError("--approve-write required")
    destination = Path(destination)
    suffix = destination.suffix.lower()
    if suffix not in (".json", ".svg"):
        raise ValueError("output must be .json or animated .svg")
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(str(destination))
    packet = make_packet(scene, frame)
    plan = motion(packet, stroke, native(profile))
    data = json_bytes(plan) if suffix == ".json" else animated_svg(plan)
    started = False
    try:
        with destination.open("xb") as out:
            started = True
            out.write(data)
    except OSError:
        if started:
            destination.unlink(missing_ok=True)
        raise
    return dict(ok=True, backend=plan["backend"], version=plan["react_three_rapier"],
                rapier=plan["rapier"], fallback=False, poses=len(plan["world_xyz"]), sha256=hashlib.sha256(data).hexdigest())


def handle(args):
    try:
        if not args.approve_write:
            raise PermissionError("--approve-write required")
        print(json.dumps(export(load(args.spec), args.stroke, args.frame, args.profile,
                                args.out, approved=True), ensure_ascii=False))
        return 0
    except PermissionError as exc:
        print(json.dumps(dict(ok=False, error=str(exc))))
        return 3
    except (ValueError, TypeError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(json.dumps(dict(ok=False, error=str(exc))))
        return 1


def register(actions):
    parser = actions.add_parser("creative-rapier", help="apply verified Rapier 3D drop/contact motion to a visible stroke")
    parser.add_argument("spec")
    parser.add_argument("--stroke", required=True)
    parser.add_argument("--frame", type=int, default=0)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--approve-write", action="store_true")
    parser.set_defaults(ext_func=handle)
