"""Slang's fixed compute program compiled to SPIR-V and dispatched via native wgpu."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from .language_workers import _environment
from .workforce_shader_native import KNOTS, RUN, WGPU_VERSION, _profile, verify_curve

GEOMETRY = ("Slang",)
SLANG_VERSION = "2026.17.1"

SLANG = """
[[vk::binding(0, 0)]] StructuredBuffer<float2> knots;
[[vk::binding(1, 0)]] RWStructuredBuffer<float2> result;

struct StrokeSample
{
    float2 left;
    float2 right;
    float2 resolve(float t) { return lerp(left, right, t); }
};

[shader("compute")]
[numthreads(8,1,1)]
void main(uint3 id : SV_DispatchThreadID)
{
    if (id.x >= 17u) return;
    float t = float(id.x) / 16.0;
    float2 a = lerp(knots[0], knots[1], t);
    float2 b = lerp(knots[1], knots[2], t);
    float2 c = lerp(knots[2], knots[3], t);
    StrokeSample sample = { lerp(a,b,t), lerp(b,c,t) };
    result[id.x] = sample.resolve(t);
}
"""


def geometry(name, root, profiles):
    """Return the oracle-checked geometry and attest the compiled/runtime path."""
    if name not in GEOMETRY:
        raise ValueError("unknown fixed Slang shader")
    directory = _profile(profiles)
    compiler = Path(profiles).resolve()/"shader-bin"/"slang"/"bin"/(
        "slangc.exe" if sys.platform == "win32" else "slangc"
    )
    if not compiler.is_file():
        raise FileNotFoundError("slangc is not installed in the isolated shader profile")
    root = Path(root).resolve()
    source = root/"curve.slang"
    source.write_text(SLANG, encoding="ascii")
    program = root/"curve.spv"
    executor = dict(cwd=root, env=_environment(), check=True, capture_output=True, timeout=30)
    version_run = subprocess.run([str(compiler),"-version"], **executor)
    version = (version_run.stdout + version_run.stderr).decode("ascii").strip()
    if version != SLANG_VERSION:
        raise ValueError(f"expected Slang {SLANG_VERSION}")
    subprocess.run([str(compiler),str(source),"-target","spirv","-profile","spirv_1_3",
                    "-entry","main","-stage","compute","-o",str(program)], **executor)
    binary = program.read_bytes()
    if len(binary)>65536 or binary[:4]!=b"\x03\x02\x23\x07":
        raise ValueError("invalid or oversized Slang SPIR-V")
    worker = root/"slang_dispatch.py"
    worker.write_text(RUN, encoding="utf8")
    runtime = root/"xdg-runtime"
    runtime.mkdir(mode=0o700)
    env = dict(_environment(), HOME=str(root), XDG_RUNTIME_DIR=str(runtime),
               XDG_CACHE_HOME=str(root/"cache"))
    if sys.platform.startswith("linux"):
        env["WGPU_BACKEND_TYPE"] = "OpenGL"
    cmd = [sys.executable,"-I",str(worker),str(directory),str(program),
           json.dumps([x for p in KNOTS for x in p])]
    result = subprocess.run(cmd,cwd=root,env=env,capture_output=True,check=True,timeout=45)
    if len(result.stdout)>8192:
        raise ValueError("oversized Slang readback")
    info = json.loads(result.stdout)
    points = verify_curve(info["points"])
    return points, dict(executed=name,version=f"wgpu {WGPU_VERSION}",
                        backend=info["backend"],adapter_type=info["adapter_type"],
                        device=info["device"][:160],points=len(points),fallback=False,
                        compiler=f"slangc {version}",
                        shader_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                        program_sha256=hashlib.sha256(binary).hexdigest(),
                        geometry_sha256=hashlib.sha256(json.dumps(points,separators=(",",":")).encode()).hexdigest())
