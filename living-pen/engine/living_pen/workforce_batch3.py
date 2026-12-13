"""Fixed native graphics/compiler probes for optional, explicitly trusted profiles."""
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from .language_workers import _environment

NODE = {
    "CoffeeScript": ("coffeescript", "2.7.0"),
    "LiveScript": ("livescript", "1.6.0"),
    "Bullet": ("ammo.js", "0.0.10"),
}
PYTHON = {
    "Zig": ("ziglang", "0.15.2"),
    "Taichi": ("taichi", "1.7.4"),
    "GLSL": ("moderngl", "5.12.0"),
    "Skia": ("skia-python", "138.0"),
}
GEOMETRY = ("CoffeeScript", "LiveScript", "Zig", "Taichi", "GLSL", "Bullet")

COFFEE = """
coord = (a,b,c,d,t) ->
  u = 1-t
  a*u*u*u + 3*b*u*u*t + 3*c*u*t*t + d*t*t*t
pts = ([coord(10,25,75,90,i/16), coord(12,70,70,12,i/16)] for i in [0..16])
console.log JSON.stringify pts
"""
LIVE = """
coord = (a,b,c,d,t) ->
  u = 1-t
  a*u*u*u + 3*b*u*u*t + 3*c*u*t*t + d*t*t*t
pts = [[coord(10,25,75,90,i/16), coord(12,70,70,12,i/16)] for i in [0 to 16]]
console.log JSON.stringify pts
"""
AMMO = """
const B=require(process.argv[1]);
const conf=new B.btDefaultCollisionConfiguration();
const sim=new B.btDiscreteDynamicsWorld(new B.btCollisionDispatcher(conf),
  new B.btDbvtBroadphase(),new B.btSequentialImpulseConstraintSolver(),conf);
sim.setGravity(new B.btVector3(0,0,-9.8));
const pose=new B.btTransform(); pose.setIdentity(); pose.setOrigin(new B.btVector3(0,0,10));
const body=new B.btRigidBody(new B.btRigidBodyConstructionInfo(1,
  new B.btDefaultMotionState(pose),new B.btSphereShape(.2),new B.btVector3(0,0,0)));
body.setLinearVelocity(new B.btVector3(2,0,3)); sim.addRigidBody(body);
const pts=[];
for(let i=0;i<17;i++) {
  const p=body.getWorldTransform().getOrigin();
  pts.push([10+p.x()*70,12+(p.z()-10)*40]);
  sim.stepSimulation(1/32,0);
}
console.log(JSON.stringify(pts));
"""
ZIG = """
const std = @import("std");
fn calc(a:f64,b:f64,c:f64,d:f64,t:f64) f64 {
    const u=1-t;
    return a*u*u*u+3*b*u*u*t+3*c*u*t*t+d*t*t*t;
}
pub fn main() void {
    std.debug.print("[", .{});
    for (0..17) |i| {
        const t=@as(f64,@floatFromInt(i))/16.0;
        if (i>0) std.debug.print(",", .{});
        std.debug.print("[{d:.8},{d:.8}]", .{calc(10,25,75,90,t),calc(12,70,70,12,t)});
    }
    std.debug.print("]\\n", .{});
}
"""
TAICHI = """
import taichi as ti
import json
ti.init(arch=ti.cpu, offline_cache=False, cpu_max_num_threads=1)
samples=ti.Vector.field(2,ti.f64,shape=17)
@ti.kernel
def draw():
    for i in samples:
        t=ti.cast(i,ti.f64)/16.0
        u=1.0-t
        samples[i]=ti.Vector([10.,12.])*u*u*u+ti.Vector([25.,70.])*3*u*u*t+ti.Vector([75.,70.])*3*u*t*t+ti.Vector([90.,12.])*t*t*t
draw()
print(json.dumps(samples.to_numpy().tolist()))
"""
GLSL = """
import moderngl, struct, json
ctx=moderngl.create_standalone_context(require=330,backend="egl")
program=ctx.program(vertex_shader='''#version 330
void main() {
  vec2 p[3]=vec2[](vec2(-1,-1),vec2(3,-1),vec2(-1,3));
  gl_Position=vec4(p[gl_VertexID],0,1);
}''', fragment_shader='''#version 330
out vec2 coords;
void main() {
  float t=floor(gl_FragCoord.x)/16.0, u=1.0-t;
  coords=vec2(10,12)*u*u*u+vec2(25,70)*3*u*u*t+vec2(75,70)*3*u*t*t+vec2(90,12)*t*t*t;
}''')
target=ctx.texture((17,1),2,dtype="f4")
fbo=ctx.framebuffer([target]); fbo.use()
ctx.vertex_array(program,[]).render(mode=moderngl.TRIANGLES,vertices=3)
print(json.dumps(list(struct.iter_unpack("=ff",target.read()))))
"""
SKIA = """
import skia,sys
raw=sys.stdin.buffer.read(250001)
if len(raw)>250000: raise ValueError("oversized SVG")
dom=skia.SVGDOM.MakeFromStream(skia.MemoryStream(raw))
if dom is None: raise ValueError("invalid SVG")
surface=skia.Surface(96,96)
dom.render(surface.getCanvas())
png=surface.makeImageSnapshot().encodeToData()
if png is None: raise ValueError("not encoded")
sys.stdout.buffer.write(bytes(png))
"""


def node_profile(name, profiles):
    if profiles is None:
        raise FileNotFoundError("trusted Node profile required")
    package, wanted = NODE[name]
    folder = Path(profiles).resolve() / "node_modules" / package
    installed = json.loads((folder / "package.json").read_text(encoding="utf8"))
    if (installed.get("name"), installed.get("version")) != (package, wanted):
        raise ValueError("incorrect profile version: " + package)
    return folder, wanted


def python_profile(name, profiles):
    if profiles is None:
        raise FileNotFoundError("trusted Python profile required")
    directory = Path(profiles).resolve() / "python"
    package, wanted = PYTHON[name]
    normalized = package.lower().replace("-", "_")
    version = next((p.version for p in importlib.metadata.distributions(path=[str(directory)])
                    if p.metadata["Name"].lower().replace("-", "_") == normalized), None)
    if version is None:
        raise FileNotFoundError("missing isolated package: " + package)
    if version != wanted:
        raise ValueError("incorrect profile version: " + package)
    return directory, version


def python_script(name, script, root, profiles, *, data=None):
    directory, version = python_profile(name, profiles)
    # Use the selected trusted directory explicitly; do not read user Python
    # startup files, cwd modules, or ambient PYTHONPATH.
    bootstrap = "import sys; sys.path.insert(0,sys.argv[1]);" + "\n" + script
    file = root / "probe.py"
    file.write_text(bootstrap, encoding="utf8")
    env = dict(_environment(), HOME=str(root), XDG_CACHE_HOME=str(root/"cache"))
    raw = subprocess.run([sys.executable,"-I",str(file),str(directory)],cwd=root,env=env,
                         input=data,capture_output=True,check=True,timeout=65).stdout
    return raw, version


def zig(root, profiles):
    exe = shutil.which("zig")
    if exe:
        exe = str(Path(exe).resolve())
    else:
        directory, _ = python_profile("Zig", profiles)
        exe = str(directory/"ziglang"/("zig.exe" if os.name=="nt" else "zig"))
    kw = dict(cwd=root,env=dict(_environment(),ZIG_GLOBAL_CACHE_DIR=str(root/"global"),
                               ZIG_LOCAL_CACHE_DIR=str(root/"local")),
              capture_output=True,check=True)
    v = subprocess.run([exe,"version"],timeout=15,**kw).stdout.decode().strip()
    source = root/"probe.zig"
    source.write_text(ZIG,encoding="ascii")
    raw = subprocess.run([exe,"run",str(source),"-O","ReleaseFast"],timeout=120,**kw).stderr
    return json.loads(raw),v


def geometry(name, root, profiles):
    if name in NODE:
        folder, version = node_profile(name, profiles)
        node = shutil.which("node")
        if node is None:
            raise FileNotFoundError("Node.js not found")
        if name == "Bullet":
            script = AMMO
            args = [str(folder)]
        else:
            script = "const c=require(process.argv[1]).compile(process.argv[2],{bare:true});require('node:vm').runInNewContext(c,{console},{timeout:2000});"
            args = [str(folder), COFFEE if name=="CoffeeScript" else LIVE]
        raw = subprocess.run([str(Path(node).resolve()),"-e",script,*args],cwd=root,env=_environment(),
                             capture_output=True,check=True,timeout=30).stdout
        return json.loads(raw), version
    if name == "Zig":
        return zig(root, profiles)
    if name not in ("Taichi","GLSL"):
        raise ValueError("unknown geometry worker")
    raw, version = python_script(name,TAICHI if name=="Taichi" else GLSL,root,profiles)
    return json.loads(raw.splitlines()[-1]), version
