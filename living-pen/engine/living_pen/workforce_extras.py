"""Additional fixed worker probes: their results, not their names, qualify them."""


import hashlib
from io import BytesIO
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess

from .language_workers import _environment
from . import workforce_batch3 as more

CURVE = ((10,12),(25,70),(75,70),(90,12))
PNG_PROBES = ("TypeScript","METAFONT","MetaPost","Rough.js","Perfect Freehand","Rust")+more.GEOMETRY
RENDER_TOOLS = ("resvg","Skia")
NPM = {
    "TypeScript": ("typescript","5.9.3"),
    "Rough.js": ("roughjs","4.6.6"),
    "Perfect Freehand": ("perfect-freehand","1.2.3"),
    "resvg": ("@resvg/resvg-js","2.6.2"),
}


def invoke(args, root, *, data=None, seconds=30):
    return subprocess.run(args,cwd=root,env=_environment(),input=data,
                          capture_output=True,check=True,timeout=seconds).stdout


def executable(name):
    found=shutil.which(name)
    if not found:
        raise FileNotFoundError(name+" not found")
    return str(Path(found).resolve())


def bezier(points,t):
    u=1-t
    return [u**3*a+3*u*u*t*b+3*u*t*t*c+t**3*d for a,b,c,d in zip(*points)]


def verify_curve(points, targets=None):
    if targets is None:
        targets=[bezier(CURVE,i/16) for i in range(17)]
    if not isinstance(points,list) or len(points)!=len(targets) or any(
        not isinstance(p,list) or len(p)!=2 or any(
            type(x) not in (float,int) or not math.isfinite(x) or abs(x-y)>.005
            for x,y in zip(p,q)) for p,q in zip(points,targets)):
        raise ValueError("worker curve differs from the independent Bezier oracle")
    return [[x/100,y/100] for x,y in points]


def pkg(name, root):
    if not root:
        raise FileNotFoundError("trusted profile required with --extension-profiles")
    package,version=NPM[name]
    folder=Path(root).resolve()/"node_modules"/package
    meta=json.loads((folder/"package.json").read_text(encoding="utf8"))
    if (meta.get("name"),meta.get("version"))!=(package,version):
        raise ValueError("mismatched profile package or version: "+package)
    return folder,version


def tex(name, root):
    is_meta=name=="METAFONT"
    exe=executable("mf" if is_meta else "mpost")
    src=root/("curve.mf" if is_meta else "curve.mp")
    source="delimiters ();\npath curve; curve := (10,12)..controls (25,70) and (75,70)..(90,12);\n"
    source+="\n".join(f"show point ({j}/16) of curve;" for j in range(17))+"\nend\n"
    src.write_text(source,encoding="ascii")
    args=[exe,"-ini","-interaction=nonstopmode","-halt-on-error"]
    if not is_meta:
        args+=["-restricted"]
    raw=invoke([*args,src.name],root).decode("utf8",errors="replace")
    if len(raw)>16384:
        raise ValueError("oversized typesetting output")
    matches=re.findall(r"^>> +\((-?[\d.]+),(-?[\d.]+)\)",raw,re.M)
    version=invoke([exe,"--version"],root).decode("utf8",errors="replace").splitlines()[0][:120]
    return verify_curve([[float(x),float(y)] for x,y in matches]),version


def typescript(root, profiles):
    module,version=pkg("TypeScript",profiles)
    node=executable("node")
    tsc=module/"bin"/"tsc"
    if not tsc.is_file():
        raise FileNotFoundError("TypeScript compiler entrypoint is absent")
    s=root/"geometry.ts"
    s.write_text(r'''
type Point = readonly [number, number];
const knots: Point[]=[[10,12],[25,70],[75,70],[90,12]];
function curve(t:number): Point {
  const q=1-t, w=[q*q*q,3*q*q*t,3*q*t*t,t*t*t];
  return [0,1].map(k=>knots.reduce((a,p,i)=>a+w[i]*p[k],0)) as unknown as Point;
}
console.log(JSON.stringify(Array.from({length:17},(_,i)=>curve(i/16))));
''',encoding="utf8")
    invoke([node,str(tsc),str(s),"--strict","--target","ES2022","--module","CommonJS",
            "--outDir",str(root)],root,seconds=50)
    raw=invoke([node,str(root/"geometry.js")],root)
    return verify_curve(json.loads(raw)),version


def rust(root):
    exe=executable("rustc")
    src=root/"curve.rs"; out=root/("curve.exe" if os.name=="nt" else "curve")
    src.write_text(r'''
fn coord(a:f64,b:f64,c:f64,d:f64,t:f64)->f64 {
 let u=1.0-t; a*u*u*u+3.0*b*u*u*t+3.0*c*u*t*t+d*t*t*t
}
fn main() {
 print!("[");
 for i in 0..17 {
   let t=i as f64 /16.0;
   if i>0 {print!(",");}
   print!("[{:.8},{:.8}]",coord(10.0,25.0,75.0,90.0,t),coord(12.0,70.0,70.0,12.0,t));
 }
 println!("]");
}
''',encoding="ascii")
    invoke([exe,str(src),"-o",str(out)],root,seconds=80)
    return verify_curve(json.loads(invoke([str(out)],root))),invoke([exe,"--version"],root).decode().strip()[:120]


def shaped_points(raw):
    if not isinstance(raw,list) or not 4<=len(raw)<=500 or not all(
        isinstance(p,list) and len(p)==2 and all(type(v) in (int,float)
        and math.isfinite(v) and 0<=v<=100 for v in p) for p in raw):
        raise ValueError("invalid vector library stroke")
    if max(x for x,_ in raw)-min(x for x,_ in raw)<35:
        raise ValueError("degenerate vector library stroke")
    out=[]
    for x,y in raw:
        p=[round(x/100,8),round(y/100,8)]
        if not out or p!=out[-1]:out.append(p)
    if len(out)>240:
        # Uniform index decimation preserves the final point and keeps the
        # native renderer within its normal stroke input limit.
        out=[out[round(i*(len(out)-1)/239)] for i in range(240)]
    return out


def sketch(name, root, profiles):
    folder,version=pkg(name,profiles)
    node=executable("node")
    if name=="Rough.js":
        script=r'''
const rough=require(process.argv[1]);
const d=rough.generator().line(14,72,87,20,{seed:391,roughness:1.6,bowing:1.8});
console.log(JSON.stringify(d.sets[0].ops));
'''
    else:
        script=r'''
const {getStroke}=require(process.argv[1]);
const p=getStroke([[18,75,.25],[30,45,.5],[46,28,.8],[60,28,.7],[77,49,.5],[86,66,.25]],
{size:11,thinning:.45,smoothing:.65,streamline:.15,simulatePressure:false,last:true});
console.log(JSON.stringify(p.concat([p[0]])));
'''
    raw=invoke([node,"-e",script,str(folder)],root)
    if raw!=invoke([node,"-e",script,str(folder)],root) or len(raw)>65536:
        raise ValueError("nonrepeatable or oversized profile output")
    rows=json.loads(raw)
    if name=="Rough.js":
        points=[]
        for op in rows:
            kind,p=op.get("op"),op.get("data")
            if kind=="move":
                if points:break  # only one continuous traversal; no false connecting marks
                if len(p)!=2:raise ValueError("bad rough move")
                points.append(p)
            elif kind=="bcurveTo" and points and len(p)==6:
                bez=(points[-1],p[:2],p[2:4],p[4:6])
                points.extend(bezier(bez,i/12) for i in range(1,13))
            else:
                raise ValueError("unhandled Rough.js operation")
        rows=points
    return shaped_points(rows),version


def render_resvg(svg, root, profiles, width, height):
    folder,version=pkg("resvg",profiles)
    script=r'''
const {readFileSync}=require("node:fs"),{Resvg}=require(process.argv[1]);
const input=readFileSync(0);
if(input.length>250000)throw Error("SVG input too large");
const image=new Resvg(input,{font:{loadSystemFonts:false}}).render();
process.stdout.write(Buffer.from(image.asPng()));
'''
    raw=invoke([executable("node"),"-e",script,str(folder)],root,data=svg)
    validate_raster(raw,width,height)
    return raw,version


def validate_raster(raw,width,height):
    if len(raw)>1_000_000:raise ValueError("oversized raster output")
    from PIL import Image
    with Image.open(BytesIO(raw)) as im:
        if im.format!="PNG" or im.size!=(width,height):raise ValueError("invalid resvg output")
        rgb=im.convert("RGB")
        if len(rgb.getcolors(maxcolors=10_000) or [0,1])<2:raise ValueError("blank raster output")


def native_geometry(name, root, profiles):
    if name in ("METAFONT","MetaPost"):
        points,version=tex(name,root)
    elif name=="TypeScript":
        points,version=typescript(root,profiles)
    elif name=="Rust":
        points,version=rust(root)
    elif name in ("Rough.js","Perfect Freehand"):
        points,version=sketch(name,root,profiles)
    elif name in more.GEOMETRY:
        raw,version=more.geometry(name,root,profiles)
        # Bullet uses fixed-step semi-implicit Euler, with an independent discrete oracle.
        targets=([[10+140*i/32,12+40*(3*i/32-9.8*i*(i+1)/(2*32**2))] for i in range(17)]
                 if name=="Bullet" else None)
        points=verify_curve(raw,targets)
    else:
        raise ValueError("unknown fixed worker")
    return points,dict(executed=name,version=version,points=len(points),fallback=False,
                       geometry_sha256=hashlib.sha256(json.dumps(points,separators=(",",":")).encode()).hexdigest())
