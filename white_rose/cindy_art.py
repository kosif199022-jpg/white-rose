"""Render verified CindyScript curve samples to an editable SVG."""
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

NAMES = ("CindyScript",)
PIN = "7f022f77a3fb702c2f00ec96339e8bd6c609d583d717be455a7795c3493f2fc4"
CONTROL = [(6,31), (37,59), (69,2), (91,77)]
HARNESS = r"""const fs=require('node:fs'),vm=require('node:vm');
const ctx=vm.createContext({console,setTimeout,clearTimeout,process:{nextTick:process.nextTick},module:{exports:{}}});
vm.runInContext('self=globalThis;global=globalThis;',ctx);
vm.runInContext(fs.readFileSync(process.argv[1],'utf8'),ctx,{timeout:3000});
const c=ctx.CindyJS.newInstance({isNode:true,ports:[],use:[],geometry:[]});
c.startup();
const result=c.evalcs('a=[6,31];b=[37,59];c=[69,2];d=[91,77];apply(0..48,k,(t=k/48;u=1-t;u^3*a+3*u^2*t*b+3*u*t^2*c+t^3*d))');
process.stdout.write(JSON.stringify(result));"""

def _typed(node, ctype):
    if not isinstance(node,dict) or node.get("ctype")!=ctype or "value" not in node:
        raise ValueError("CindyScript result has unexpected type")
    return node["value"]

def verify(raw):
    if not 0<len(raw)<=16000:raise ValueError("CindyScript output outside limit")
    rows=_typed(json.loads(raw),"list")
    if not isinstance(rows,list) or len(rows)!=49:raise ValueError("expected 49 CindyScript samples")
    points=[]
    for i,row in enumerate(rows):
        pair=_typed(row,"list")
        if not isinstance(pair,list) or len(pair)!=2:raise ValueError("expected 2D CindyScript samples")
        xy=[]
        for el in pair:
            v=_typed(el,"number")
            if (not isinstance(v,dict) or type(v.get("real")) not in (int,float)
                    or not math.isfinite(v["real"]) or type(v.get("imag")) not in (int,float) or v["imag"]!=0):
                raise ValueError("non-real or nonfinite CindyScript coordinate")
            xy.append(v["real"])
        # De Casteljau interpolation independently checks the Bernstein fixture.
        t=i/48
        q=CONTROL
        while len(q)>1:
            q=[tuple(a+(b-a)*t for a,b in zip(aa,bb)) for aa,bb in zip(q,q[1:])]
        if math.dist(xy,q[0])>1e-10:raise ValueError(f"CindyScript curve disagreement at sample {i}")
        points.append([round(v/100,12) for v in xy])
    return points

def geometry(name, root, extension_profiles):
    if name not in NAMES:raise ValueError("unknown CindyScript probe")
    if extension_profiles is None:raise FileNotFoundError("CindyScript needs the pinned dec8-cindy profile")
    engine=Path(extension_profiles).resolve()/"dec8-cindy"/"Cindy.js"
    if engine.is_symlink() or not engine.is_file():
        raise FileNotFoundError("CindyJS bundle missing or not a regular file")
    with engine.open("rb") as stream:
        data = stream.read(4*1024*1024+1)
    if not 0 < len(data) <= 4*1024*1024 or hashlib.sha256(data).hexdigest() != PIN:
        raise ValueError("CindyJS bundle hash mismatch")
    staged = Path(root) / "reviewed-Cindy.js"
    staged.write_bytes(data)
    node=shutil.which("node")
    if node is None:raise FileNotFoundError("Node.js required for official CindyJS")
    result=subprocess.run([node,"-e",HARNESS,str(staged)],cwd=root,env=dict(PATH=os.defpath, LANG="C", LC_ALL="C"),check=True,capture_output=True,timeout=10)
    if result.stderr.strip():raise ValueError("CindyJS emitted diagnostics")
    points=verify(result.stdout)
    return [points],dict(executed=name,version="CindyJS 0.0.5",backend="Official CindyJS interpreter on Node.js",engine_executed=True,
      fallback=False,points=len(points),engine_sha256=PIN,geometry_sha256=hashlib.sha256(json.dumps(points,separators=(",",":")).encode()).hexdigest(),
      stdout_sha256=hashlib.sha256(result.stdout).hexdigest())


def artwork(profiles, output):
    if output.suffix.lower() != ".svg":
        raise ValueError("choose a new .svg output")
    if output.exists():
        raise FileExistsError("refusing to overwrite an output file")
    with tempfile.TemporaryDirectory(prefix="white-rose-cindy-") as root:
        paths, report = geometry("CindyScript", root, profiles)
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
