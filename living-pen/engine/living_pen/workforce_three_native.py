"""Native editable scene receipts and GDScript geometry for fixed workforce probes."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

from . import frame_exchange
from .language_workers import _environment

RENDER = {"Grease Pencil":"verified_blend","Godot":"verified_scene"}
GEOMETRY = ("GDScript",)
WORKERS = Path(__file__).parent / "workers"


def binary(*names):
    for name in names:
        path = shutil.which(name)
        if path:
            return str(Path(path).resolve())
    raise FileNotFoundError("not found: " + ", ".join(names))


def call(args, root, seconds=45):
    env = dict(_environment(), HOME=str(root), XDG_DATA_HOME=str(root/"data"),
               XDG_CONFIG_HOME=str(root/"config"), XDG_CACHE_HOME=str(root/"cache"))
    data = subprocess.run(args,cwd=root,env=env,check=True,capture_output=True,timeout=seconds)
    if len(data.stdout) > 524288:
        raise ValueError("native receipt exceeded limit")
    return data.stdout.decode("utf-8",errors="strict")


def receipt(data):
    rows = [line[12:] for line in data.splitlines() if line.startswith("PEN_RECEIPT ")]
    if len(rows) != 1:
        raise ValueError("missing or ambiguous native receipt")
    return json.loads(rows[0])


def godot(root):
    exe = binary("godot4","godot")
    version = call([exe,"--version"],root).strip()
    if not version.startswith("4."):
        raise FileNotFoundError("Godot 4 required")
    (root/"project.godot").write_text("config_version=5\n",encoding="ascii")
    script = root/"worker.gd"
    shutil.copyfile(WORKERS/"stroke-frame-godot.gd",script)
    return [exe,"--headless","--path",str(root),"--script",str(script),"--"],version


def tool(name, root, packet):
    """Pass a fixed Living Pen packet made by frame_exchange.make_packet."""
    raw = frame_exchange.json_bytes(packet)
    p = root/"packet.json"
    with p.open("xb") as f:
        f.write(raw)
    if name == "Grease Pencil":
        exe = binary("blender")
        version = call([exe,"--version"],root).splitlines()[0]
        version_parts = version.split()[1].split(".")
        major,minor = int(version_parts[0]),int(version_parts[1])
        if major < 3 or (major == 4 and minor < 3):
            raise FileNotFoundError("Blender 3.x or 4.3+ required for Grease Pencil")
        worker = str(WORKERS/"stroke-frame-grease-pencil.py")
        out = root/"living-pen-grease-pencil.blend"
        call([exe,"-b","-t","1","--factory-startup","--disable-autoexec","--python-exit-code","1",
              "--python",worker,"--",str(p),"build",str(out),"--approve-write"],root,60)
        proof = receipt(call([exe,"-b","-t","1","--disable-autoexec",str(out),"--python-exit-code","1",
                              "--python",worker,"--",str(p),"verify"],root,55))
        expected_types = ("GREASEPENCIL","GPENCIL")
    elif name == "Godot":
        cmd,version = godot(root)
        out = root/"living-pen.tscn"
        call(cmd+["build"],root)
        proof = receipt(call(cmd+["verify"],root))
        expected_types = ("Line2D",)
    else:
        raise ValueError("unknown native editable scene tool")
    if (not isinstance(proof,dict) or proof.get("native_type") not in expected_types
            or proof.get("strokes") != len(packet["paths"])
            or proof.get("points") != sum(len(row["points"]) for row in packet["paths"])):
        raise ValueError("native scene evidence does not match input")
    return RENDER[name], dict(proof, executed=name, version=version, fallback=False,
        artifact=out.name, artifact_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
        input_sha256=hashlib.sha256(raw).hexdigest())


def geometry(name, root, _profiles=None):
    if name != "GDScript":
        raise ValueError("unknown 3D geometry contributor")
    cmd,version = godot(root)
    return receipt(call(cmd+["geometry"],root)),version
