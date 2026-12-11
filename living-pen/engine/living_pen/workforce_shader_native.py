"""Fixed shader probes with real native WebGPU dispatch and checked readback."""

import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from .language_workers import _environment

GEOMETRY = ("WGSL","HLSL")
GLSLANG_VERSION = "15.2.0"
WGPU_VERSION = "0.28.1"
KNOTS = ((10., 12.), (30., 78.), (73., 68.), (90., 12.))

WGSL = """
@group(0) @binding(0) var<storage,read> knots: array<vec2<f32>>;
@group(0) @binding(1) var<storage,read_write> result: array<vec2<f32>>;
fn lerp2(a: vec2<f32>, b: vec2<f32>, t: f32) -> vec2<f32> {
    return a + t * (b - a);
}
@compute @workgroup_size(8)
fn main(@builtin(global_invocation_id) id: vec3<u32>) {
    if (id.x >= 17u) { return; }
    let t = f32(id.x) / 16.0;
    let a = lerp2(knots[0], knots[1], t);
    let b = lerp2(knots[1], knots[2], t);
    let c = lerp2(knots[2], knots[3], t);
    result[id.x] = lerp2(lerp2(a,b,t), lerp2(b,c,t), t);
}
"""

HLSL = """
[[vk::binding(0, 0)]] StructuredBuffer<float2> knots;
[[vk::binding(1, 0)]] RWStructuredBuffer<float2> result;
[numthreads(8,1,1)]
void main(uint3 id: SV_DispatchThreadID)
{
    if (id.x >= 17u) return;
    float t = (float) id.x / 16.0;
    float2 a = lerp(knots[0], knots[1], t);
    float2 b = lerp(knots[1], knots[2], t);
    float2 c = lerp(knots[2], knots[3], t);
    result[id.x] = lerp(lerp(a,b,t), lerp(b,c,t), t);
}
"""

RUN = """
import json
import struct
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import wgpu

shader_file = Path(sys.argv[2])
steps = 17
size = steps * 8
source = shader_file.read_text(encoding="ascii") if shader_file.suffix == ".wgsl" else shader_file.read_bytes()
adapter = wgpu.gpu.request_adapter_sync(power_preference="low-power")
if adapter is None:
    raise RuntimeError("no functioning WebGPU backend")
metadata = dict(adapter.info)
device = adapter.request_device_sync()
shader = device.create_shader_module(code=source)
pipeline = device.create_compute_pipeline(layout="auto", compute={"module": shader,"entry_point":"main"})
input_data = struct.pack("<8f",*json.loads(sys.argv[3]))
knots = device.create_buffer_with_data(data=input_data, usage=wgpu.BufferUsage.STORAGE)
result = device.create_buffer(size=size, usage=wgpu.BufferUsage.STORAGE|wgpu.BufferUsage.COPY_SRC)
bindings = device.create_bind_group(layout=pipeline.get_bind_group_layout(0), entries=[
    {"binding":0,"resource":{"buffer":knots,"offset":0,"size":len(input_data)}},
    {"binding":1,"resource":{"buffer":result,"offset":0,"size":size}},
])
encoder = device.create_command_encoder()
commands = encoder.begin_compute_pass()
commands.set_pipeline(pipeline)
commands.set_bind_group(0, bindings)
commands.dispatch_workgroups(3)
commands.end()
device.queue.submit([encoder.finish()])
reply = bytes(device.queue.read_buffer(result))
print(json.dumps({"points":list(struct.iter_unpack("<ff", reply)),
                  "backend":str(metadata["backend_type"]),
                  "adapter_type":str(metadata["adapter_type"]),
                  "device":str(metadata["device"])}, allow_nan=False))
"""


def verify_curve(points):
    expected = []
    for step in range(17):
        t = step / 16.
        u = 1. - t
        weights = u**3, 3.*u*u*t, 3.*u*t*t, t**3
        expected.append([sum(w*p[axis] for w,p in zip(weights,KNOTS)) for axis in range(2)])
    if not isinstance(points,list) or len(points)!=17:
        raise ValueError("shader must return exactly 17 coordinate pairs")
    for point, target in zip(points, expected):
        if not isinstance(point,list) or len(point)!=2 or any(
            type(x) not in (float,int) or not math.isfinite(x) or abs(x-y) > .005
            for x,y in zip(point,target)
        ):
            raise ValueError("shader readback mismatches independent Bezier oracle")
    return [[x/100., y/100.] for x,y in points]


def _profile(profiles):
    if profiles is None:
        raise FileNotFoundError("trusted isolated wgpu profile required")
    directory = Path(profiles).resolve()/"shader-python"
    versions = [x.version for x in importlib.metadata.distributions(path=[str(directory)])
                if x.metadata["Name"].lower()=="wgpu"]
    if not versions:
        raise FileNotFoundError("wgpu is not installed in the selected profile")
    if versions != [WGPU_VERSION]:
        raise ValueError(f"expected precisely one wgpu {WGPU_VERSION} distribution")
    return directory


def geometry(name, root, profiles):
    """Execute a fixed native shader and return checked points and provenance."""
    if name not in GEOMETRY:
        raise ValueError("unknown fixed shader")
    directory = _profile(profiles)
    root = Path(root).resolve()
    is_hlsl = name == "HLSL"
    source = root/("curve.hlsl" if is_hlsl else "curve.wgsl")
    source.write_text(HLSL if is_hlsl else WGSL,encoding="ascii")
    program = source
    compiler_meta = {}
    if is_hlsl:
        compiler = Path(profiles).resolve()/"shader-bin"/("glslang.exe" if os.name=="nt" else "glslang")
        if not compiler.is_file():
            raise FileNotFoundError("glslang is not installed in the selected shader profile")
        common = dict(cwd=root,env=_environment(),capture_output=True,check=True,timeout=30)
        banner = subprocess.run([str(compiler),"--version"],**common).stdout.decode("ascii","replace").splitlines()
        if not banner or banner[0] != f"Glslang Version: 11:{GLSLANG_VERSION}":
            raise ValueError(f"expected glslang {GLSLANG_VERSION} for HLSL proof")
        program = root/"curve.spv"
        subprocess.run([str(compiler),"-D","-S","comp","-V","-e","main",
                        "-o",str(program),str(source)],**common)
        binary = program.read_bytes()
        if len(binary)>65536 or binary[:4] != b"\x03\x02\x23\x07":
            raise ValueError("invalid or oversized SPIR-V")
        compiler_meta = dict(compiler=f"glslang {GLSLANG_VERSION}",
                             program_sha256=hashlib.sha256(binary).hexdigest())
    worker = root/"wgpu_probe.py"
    worker.write_text(RUN,encoding="utf8")
    runtime = root/"xdg-runtime"
    runtime.mkdir(mode=0o700)
    env = dict(_environment(),HOME=str(root),XDG_RUNTIME_DIR=str(runtime),
               XDG_CACHE_HOME=str(root/"cache"))
    if sys.platform.startswith("linux"):
        # OpenGL works with headless Mesa even on hosts without a Vulkan ICD.
        env["WGPU_BACKEND_TYPE"] = "OpenGL"
    coords = json.dumps([x for p in KNOTS for x in p])
    cmd = [sys.executable,"-I",str(worker),str(directory),str(program),coords]
    raw = subprocess.run(cmd,cwd=root,env=env,capture_output=True,check=True,timeout=45).stdout
    if len(raw)>8192:
        raise ValueError("oversized shader readback")
    info = json.loads(raw)
    points = verify_curve(info["points"])
    return points, dict(executed=name,version=f"wgpu {WGPU_VERSION}",
                        backend=info["backend"],adapter_type=info["adapter_type"],
                        device=info["device"][:160],points=len(points),fallback=False,
                        shader_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),**compiler_meta,
                        geometry_sha256=hashlib.sha256(json.dumps(points,separators=(",",":")).encode()).hexdigest())
