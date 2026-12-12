"""Draw a fixed NodeBox graphics-library curve in editable SVG (not the editor)."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess

import tempfile

from .physx_art import render_svg

NAMES = ("NodeBox",)
SOURCE = "https://github.com/nodebox/nodebox/tree/v3.2.0"
CLASS_SHA256 = "092ba90ab126c9fb268cdcb27e028ad8007be90065ea274c268b77d83c4672b0"
CONTROL = ((.08,.74),(.24,.05),(.71,.91),(.93,.32))


def _classes(root):
    if root.is_symlink() or not root.is_dir():
        raise FileNotFoundError("NodeBox needs dec09-nodebox/classes")
    binaries = []
    total = 0
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError("NodeBox class profile contains a symlink")
        if path.is_dir():
            continue
        if not path.is_file() or path.suffix != ".class" or len(binaries) >= 128:
            raise ValueError("unexpected NodeBox class profile entry")
        with path.open("rb") as f:
            data = f.read(1_048_577)
        total += len(data)
        if not 0 < len(data) <= 1_048_576 or total > 4_194_304:
            raise ValueError("NodeBox class profile exceeds limit")
        binaries.append((path.relative_to(root),data))
    if not binaries:
        raise ValueError("empty NodeBox class profile")
    return binaries


def _digest(entries):
    h = hashlib.sha256()
    for path,data in entries:
        h.update(path.as_posix().encode("utf-8") + b"\0" + hashlib.sha256(data).digest())
    return h.hexdigest()


def class_digest(root):
    return _digest(_classes(root))


def validate(raw):
    if not 0 < len(raw) <= 8192:
        raise ValueError("invalid NodeBox output size")
    rows = raw.decode("ascii").splitlines()
    if len(rows) != 33:
        raise ValueError("expected 33 NodeBox points")
    points = []
    for i,row in enumerate(rows):
        v = tuple(float(s) for s in row.split())
        if len(v) != 2 or any(not math.isfinite(x) or not 0 <= x <= 1 for x in v):
            raise ValueError("invalid NodeBox coordinate")
        t = i/32
        q = CONTROL
        while len(q)>1:
            q = [tuple(x+(y-x)*t for x,y in zip(a,b)) for a,b in zip(q,q[1:])]
        if math.dist(v,q[0]) > 1e-12:
            raise ValueError(f"NodeBox mismatch on point {i}")
        points.append([round(x,12) for x in v])
    return points


def geometry(name, root, extension_profiles):
    if name not in NAMES:
        raise ValueError("unknown NodeBox probe")
    if extension_profiles is None:
        raise FileNotFoundError("NodeBox needs a pinned dec09-nodebox profile")
    java = shutil.which("java")
    if java is None:
        raise FileNotFoundError("Java 17+ host required by compiled NodeBox classes")
    entries = _classes(Path(extension_profiles).resolve()/"dec09-nodebox"/"classes")
    if _digest(entries) != CLASS_SHA256:
        raise ValueError("NodeBox class-set SHA-256 mismatch")
    checked = Path(root)/"nodebox-verified-classes"
    checked.mkdir()
    for relative,data in entries:
        output = checked/relative
        output.parent.mkdir(exist_ok=True,parents=True)
        output.write_bytes(data)
    result = subprocess.run([java,"-Djava.awt.headless=true","-Xmx96m","-cp",str(checked),"Probe"],
                            cwd=root,env=dict(PATH=os.defpath, LANG='C', LC_ALL='C'),check=True,capture_output=True,timeout=10)
    if result.stderr:
        raise ValueError("NodeBox emitted diagnostics")
    points = validate(result.stdout)
    return [points],dict(executed=name,version="NodeBox 3.2.0",
                         backend="original NodeBox graphics java Path.curvePoint, no editor",
                         native=True,fallback=False,points=len(points),source_url=SOURCE,
                         classes_sha256=CLASS_SHA256,
                         stdout_sha256=hashlib.sha256(result.stdout).hexdigest())


def artwork(profiles, output):
    if output.suffix.lower() != ".svg":
        raise ValueError("choose a new .svg output")
    if output.exists():
        raise FileExistsError("refusing to overwrite an output file")
    with tempfile.TemporaryDirectory(prefix="white-rose-nodebox-") as root:
        paths, report = geometry("NodeBox", root, profiles)
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(render_svg(paths))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profiles", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        report = artwork(args.profiles, args.output)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
