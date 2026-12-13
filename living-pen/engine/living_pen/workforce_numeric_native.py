"""Fixed CPU kernel probes for explicitly trusted Dr.Jit and NVIDIA Warp profiles."""
from importlib.metadata import distributions
import json
from pathlib import Path
import subprocess
import sys

from .language_workers import _environment

PINS = {
    "Dr.Jit": ("drjit", "1.2.0"),
    "NVIDIA Warp": ("warp-lang", "1.9.0"),
}
NUMERIC_PROBES = tuple(PINS)
MARKER = b"LIVING_PEN_NUMERIC="

_DRJIT = """
import drjit as dr
assert dr.has_backend(dr.JitBackend.LLVM), "Dr.Jit LLVM backend is unavailable"
from drjit.llvm import Float
t = dr.arange(Float, 17) / 16
u = 1 - t
x = 10*u*u*u + 3*25*u*u*t + 3*75*u*t*t + 90*t*t*t
y = 12*u*u*u + 3*70*u*u*t + 3*70*u*t*t + 12*t*t*t
dr.eval(x,y)
print("LIVING_PEN_NUMERIC=" + json.dumps(list(zip(list(x),list(y)))))
"""

_WARP = """
import warp as wp
wp.config.kernel_cache_dir = str(Path.cwd() / "warp-cache")
wp.config.quiet = True

@wp.kernel
def curve(samples: wp.array(dtype=wp.vec2)):
    i = wp.tid()
    t = float(i) / 16.0
    u = 1.0 - t
    samples[i] = wp.vec2(
        10.0*u*u*u + 75.0*u*u*t + 225.0*u*t*t + 90.0*t*t*t,
        12.0*u*u*u + 210.0*u*u*t + 210.0*u*t*t + 12.0*t*t*t,
    )

samples = wp.empty(17, dtype=wp.vec2, device="cpu")
wp.launch(curve, dim=17, inputs=[samples], device="cpu")
wp.synchronize_device("cpu")
print("LIVING_PEN_NUMERIC=" + json.dumps(samples.numpy().tolist()))
"""


def geometry(name, root, profiles):
    """Return native samples in 0..100 and exact distribution version.

    The caller must apply the shared Bezier oracle before rendering.
    """
    if name not in PINS:
        raise ValueError("unknown fixed numeric worker")
    if profiles is None:
        raise FileNotFoundError("trusted numeric profile required with --extension-profiles")
    directory = Path(profiles).resolve() / "numeric-python"
    package, version = PINS[name]
    installed = {str(p.metadata.get("Name", "")).lower().replace("_", "-"): p.version
                 for p in distributions(path=[str(directory)])}
    if package not in installed:
        raise FileNotFoundError("missing isolated numeric package: " + package)
    if installed[package] != version:
        raise ValueError("numeric profile version mismatch: " + package)
    root = Path(root).resolve()
    src = root / "native_numeric.py"
    prefix = "import sys,json\nfrom pathlib import Path\nsys.path.insert(0,sys.argv[1])\n"
    with src.open("x", encoding="utf8") as f:
        f.write(prefix + (_DRJIT if name=="Dr.Jit" else _WARP))
    env = dict(_environment(), HOME=str(root), XDG_CACHE_HOME=str(root/"cache"))
    command = [sys.executable, "-IS", str(src), str(directory)]
    result = subprocess.run(command,cwd=root,env=env,capture_output=True,timeout=120)
    if result.returncode:
        stderr = result.stderr.decode("utf8",errors="replace").strip().splitlines()
        diagnostic = stderr[-1][:160] if stderr else "no diagnostic"
        raise ValueError(f"{name} native execution failed: {diagnostic}")
    raw = result.stdout
    if len(raw)>16_384:
        raise ValueError("numeric worker output exceeds limit")
    payloads = [line[len(MARKER):] for line in raw.splitlines() if line.startswith(MARKER)]
    if len(payloads)!=1:
        raise ValueError("numeric geometry output missing or ambiguous")
    return json.loads(payloads[0]),version
