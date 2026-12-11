"""Fixed, native GNU APL vector-geometry probe for the workforce report."""

import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from . import language_workers

NAMES = ("APL",)
PIN = {
    "apl": "628fcda961e7cc56a8507235bae475ac2d098b383d197861389a0efa8ee1297f",
    "libgsl.so.27": "5d02bd0b38d6e269ae673dcf70e7956ba09dd339ab0da5410e36b61deb010cbc",
    "libgslcblas.so.0": "76b62b786b68d4ac2db2d3e1d0e56e1c26a5a55f769ca8cffe0dcec8d1564c69",
}
SOURCE = """⎕IO←0
T←⍳33
X←1024+(160×T)+(2×T*2)
Y←(6500-(220×T))+(7×T*2)
⎕←X
⎕←Y
)OFF
"""


def verify(raw):
    if len(raw) > 4096 or not re.fullmatch(rb"[0-9\s]+", raw):
        raise ValueError("invalid GNU APL numeric output")
    values = [int(x) for x in raw.split()]
    if len(values) != 66:
        raise ValueError("expected two 33-point GNU APL vectors")
    x, y = values[:33], values[33:]
    # Independent Bézier Bernstein polynomial, with rational control points.
    for i, (a, b) in enumerate(zip(x, y)):
        j = 32 - i
        expected = ((1024*j*j + 2*3584*j*i + 8192*i*i)//1024,
                    (6500*j*j + 2*2980*j*i + 6628*i*i)//1024)
        if (a, b) != expected:
            raise ValueError(f"GNU APL curve disagreement at sample {i}")
    return [[a / 10240, b / 10240] for a, b in zip(x,y)]


def geometry(name, root, extension_profiles):
    if name not in NAMES:
        raise ValueError("unknown GNU APL probe")
    if sys.platform != "linux" or extension_profiles is None:
        raise FileNotFoundError("GNU APL needs the pinned Linux dec6-apl profile")
    profile = Path(extension_profiles).resolve() / "dec6-apl"
    for file, expected in PIN.items():
        path = profile/file
        if not path.is_file():
            raise FileNotFoundError(f"GNU APL profile missing {file}")
        if path.stat().st_size > 20*1024*1024 or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"GNU APL profile hash mismatch: {file}")
    exe = str(profile/"apl")
    env = language_workers._environment()
    env.update(LD_LIBRARY_PATH=str(profile), HOME=str(root.resolve()), LC_ALL="C.UTF-8")
    version = subprocess.run([exe, "--version"], cwd=root, env=env,
                             check=True, capture_output=True, timeout=10)
    if not re.search(rb"Version / SVN:\s+2\.0\s", version.stdout):
        raise ValueError("GNU APL 2.0 required")
    source = root/"curve.apl"
    with source.open("x", encoding="utf-8") as file:
        file.write(SOURCE)
    result = subprocess.run([exe, "--silent", "--script", "--safe", "--noSV", "-f", source.name], cwd=root,
                            env=env, check=True, capture_output=True, timeout=10)
    if result.stderr.strip():
        raise ValueError("GNU APL emitted diagnostics")
    points = verify(result.stdout)
    return points, dict(executed=name, version="GNU APL 2.0", backend="GNU APL native interpreter",
                        native=True, fallback=False, points=len(points),
                        geometry_sha256=hashlib.sha256(json.dumps(points, separators=(",", ":")).encode()).hexdigest(),
                        stdout_sha256=hashlib.sha256(result.stdout).hexdigest())
