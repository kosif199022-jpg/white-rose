"""Fixed Futhark CPU compiler and Julia local numerical probes."""
import json
import os
from pathlib import Path
import re
import subprocess

from .language_workers import _environment

PINS = {
    "Futhark": ("futhark/futhark", "0.26.4"),
    "Julia": ("julia-1.11.7/bin/julia", "1.11.7"),
}
NUMERIC_CLI_PROBES = tuple(PINS)

FUTHARK = r"""
def coord (a:f64) (b:f64) (c:f64) (d:f64) (t:f64) : f64 =
  let u = 1.0 - t
  in a*u*u*u + 3.0*b*u*u*t + 3.0*c*u*t*t + d*t*t*t

entry main : [17][2]f64 =
  map (\i -> let t = f64.i64 i / 16.0
            in [coord 10.0 25.0 75.0 90.0 t, coord 12.0 70.0 70.0 12.0 t]) (iota 17)
"""

JULIA = """
function coord(a,b,c,d,t)
    u = 1-t
    return a*u*u*u + 3*b*u*u*t + 3*c*u*t*t + d*t*t*t
end
samples = ["[$(coord(10,25,75,90,t)),$(coord(12,70,70,12,t))]" for t in (0:16)./16]
println("[", join(samples,","), "]")
"""


def geometry(name, root, profiles):
    """Return 17 native samples in 0..100 plus the pinned binary version."""
    if name not in PINS:
        raise ValueError("unknown fixed numeric worker")
    if profiles is None:
        raise FileNotFoundError("trusted numeric profile required with --extension-profiles")
    relative, version = PINS[name]
    exe = Path(profiles).resolve() / "numeric-native" / relative
    if os.name=="nt":
        exe = exe.with_suffix(".exe")
    if not exe.is_file():
        raise FileNotFoundError(f"{name} executable is missing in the isolated numeric profile")
    root = Path(root).resolve()
    env = dict(_environment(),HOME=str(root),XDG_CACHE_HOME=str(root/"cache"),
               JULIA_DEPOT_PATH=str(root/"julia-depot"),JULIA_LOAD_PATH="@stdlib")

    def invoke(args, seconds):
        result = subprocess.run(args,cwd=root,env=env,stdin=subprocess.DEVNULL,
                                capture_output=True,timeout=seconds)
        if result.returncode:
            errs = result.stderr.decode("utf8",errors="replace").strip().splitlines()
            raise ValueError(f"{name} native execution failed: " +
                             (errs[-1][:150] if errs else "no diagnostic"))
        if len(result.stdout)>16_384:
            raise ValueError("numeric worker output exceeds limit")
        return result.stdout.decode("ascii").strip()

    found = invoke([str(exe),"--version"],20).splitlines()
    expected = f"Futhark {version}." if name=="Futhark" else f"julia version {version}"
    if not found or found[0] != expected:
        raise ValueError(f"{name} binary version mismatch")
    src = root / ("curve.fut" if name=="Futhark" else "curve.jl")
    with src.open("x",encoding="ascii") as f:
        f.write(FUTHARK if name=="Futhark" else JULIA)
    if name=="Futhark":
        out = root / ("curve.exe" if os.name=="nt" else "curve")
        invoke([str(exe),"c",str(src),"-o",str(out)],45)
        raw = invoke([str(out)],15)
        raw = re.sub(r"(?<=\d)f64(?=[,\]])","",raw)
    else:
        raw = invoke([str(exe),"--startup-file=no","--history-file=no","--threads=1",str(src)],45)
    return json.loads(raw),version
