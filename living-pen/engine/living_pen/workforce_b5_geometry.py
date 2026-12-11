"""OpenCASCADE and Spiro native geometry probes."""
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

from .language_workers import _environment

NAMES = ("OpenCascade", "Spiro")
SOURCE = r'''
import json, sys
from pathlib import Path
profile = Path(sys.argv[2])
sys.path.insert(0, str(profile))
if sys.argv[1] == "OpenCascade":
    import importlib.metadata
    from OCP.GC import GC_MakeArcOfCircle
    from OCP.gp import gp_Pnt
    version = importlib.metadata.version("cadquery-ocp")
    arc = GC_MakeArcOfCircle(gp_Pnt(.2,.5,0),gp_Pnt(.5,.2,0),gp_Pnt(.8,.5,0)).Value()
    lo,hi = arc.FirstParameter(),arc.LastParameter()
    points = []
    for i in range(33):
        p = arc.Value(lo+(hi-lo)*i/32)
        points.append([p.X(),p.Y()])
else:
    import ctypes as c
    lib = c.CDLL(str(profile/"spiro/usr/lib/x86_64-linux-gnu/libspiro.so.1.0.5"))
    lib.LibSpiroVersion.restype = c.c_char_p
    version = lib.LibSpiroVersion().decode()
    class Knot(c.Structure):
        _fields_=[("x",c.c_double),("y",c.c_double),("kind",c.c_char)]
    class Curve(c.Structure):
        _fields_=[("kind",c.c_char)]+[(n,c.c_double) for n in ("x0","y0","x1","y1","x2","y2","x3","y3")]
    class Context(c.Structure):
        _fields_=[("base",c.c_void_p*5),("curves",c.POINTER(Curve)),("length",c.c_int),
                  ("maximum",c.c_int),("opened",c.c_int)]
    lib.new_ls_bezctx.argtypes=[c.c_int,c.c_int]
    lib.new_ls_bezctx.restype=c.POINTER(Context)
    lib.free_ls_bezctx.argtypes=[c.POINTER(Context)]
    lib.SpiroCPsToBezier2.argtypes=[c.POINTER(Knot),c.c_int,c.c_int,c.c_int,c.c_void_p]
    knots=(Knot*3)(Knot(20,50,b'{'),Knot(50,20,b'o'),Knot(80,50,b'}'))
    ctx=lib.new_ls_bezctx(128,0x0200)
    if not ctx: raise RuntimeError("Spiro failed to allocate context")
    try:
        if lib.SpiroCPsToBezier2(knots,3,0x0200,0,ctx)!=1: raise ValueError("invalid Spiro result")
        points=[]
        for i in range(ctx.contents.length):
            row=ctx.contents.curves[i]
            if row.kind==b'm':
                points.append([row.x1/100,row.y1/100])
            elif row.kind==b'c':
                pairs=[(row.x0,row.y0),(row.x1,row.y1),(row.x2,row.y2),(row.x3,row.y3)]
                for j in range(1,9):
                    t=j/8; u=1-t
                    weights=(u**3,3*u*u*t,3*u*t*t,t**3)
                    points.append([sum(w*p[k] for w,p in zip(weights,pairs))/100 for k in (0,1)])
            elif row.kind==b'k': continue
            else: raise ValueError("unexpected Spiro command " + repr(row.kind))
    finally:
        lib.free_ls_bezctx(ctx)
print(json.dumps([version,points],allow_nan=False))
'''


def geometry(name, root, profiles):
    if name not in NAMES:
        raise ValueError("unknown fixed geometry runtime")
    if not profiles:
        raise FileNotFoundError("trusted b5-geometry profile is required")
    profile = Path(profiles).resolve() / "b5-geometry"
    if name == "Spiro":
        if not (profile/"spiro/usr/lib/x86_64-linux-gnu/libspiro.so.1.0.5").is_file():
            raise FileNotFoundError("isolated libspiro 20240903 package required")
    elif not (profile/"cadquery_ocp-7.8.1.1.dist-info").is_dir():
        raise FileNotFoundError("isolated cadquery-ocp 7.8.1.1 wheel required")
    check = subprocess.run([sys.executable,"-I","-c",SOURCE,name,str(profile)],
        cwd=root,env=_environment(),capture_output=True,stdin=subprocess.DEVNULL,timeout=35)
    if check.returncode:
        raise ValueError("native geometry worker failed: " + check.stderr.decode(errors="replace")[-250:])
    if len(check.stdout)>16384:
        raise ValueError("oversized geometry result")
    version, pts=json.loads(check.stdout)
    expected_version="1.5" if name=="Spiro" else "7.8.1.1"
    if version != expected_version:
        raise ValueError("unexpected native runtime version: " + version)
    if not 9<=len(pts)<=240 or any(len(p)!=2 or any(not math.isfinite(v) or not 0<=v<=1 for v in p) for p in pts):
        raise ValueError("invalid sampled geometry")
    if (math.dist(pts[0],[.2,.5])>1e-7 or math.dist(pts[-1],[.8,.5])>1e-7 or
        min(math.dist(p,[.5,.2]) for p in pts)>1e-7 or
        any(abs(math.dist(p,[.5,.5])-.3)>(.0005 if name=="Spiro" else 1e-8) for p in pts)):
        raise ValueError("native result deviates from geometric semicircle oracle")
    return pts,dict(executed=name,version=version,points=len(pts),fallback=False,
                    geometry_sha256=hashlib.sha256(check.stdout).hexdigest())
