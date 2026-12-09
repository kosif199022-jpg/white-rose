"""Run only shipped native drawing workers; no project code or runtime downloads."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from .drawing import ink_schema
from .production import integer
from .visual import _color, _number

ROOT=Path(__file__).resolve().parent/"workers"
FENNEL_ENV="WHITE_ROSE_FENNEL_COMPILER"
FENNEL_SHA256="7edd9c6b0bb055e29434e655766100609c255be021336f5bb2b572672c55cc10"
FENNEL_VERSION="Fennel 1.5.3 on PUC Lua 5.4"
WORKERS={
    "javascript":("node","orbits.cjs",None),
    "c":("gcc","moon.c","c99"),
    "cpp":("g++","terrain.cpp","c++17"),
    "perl":("perl","stars.pl",None),
    "tcl":("tclsh","wisps.tcl",None),
    "ruby":("ruby","lotus.rb",None),
    "go":("go","bamboo.go","go"),
    "rust":("rustc","cloud_arch.rs","rust"),
    "bash":("bash","boardwalk.sh",None),
    "awk":("awk","neon_arc.awk",None),
    "java":("java","LanternBridge.java",None),
    "python":("python","lantern_ripples.py",None),
    "jq":("jq","lantern_fireflies.jq",None),
    "typescript":("node","aurora_ribbons.ts",None),
    "lua":("lua","river_lanterns.lua",None),
    "fennel":("lua5.4","copper_fern.fnl",None),
}

def _fennel_profile():
    configured=os.environ.get(FENNEL_ENV)
    if not configured:
        raise ValueError("set WHITE_ROSE_FENNEL_COMPILER to the pinned Fennel 1.5.3 compiler")
    source=Path(configured)
    if not source.is_absolute() or not source.is_file():
        raise ValueError("WHITE_ROSE_FENNEL_COMPILER needs an absolute local file path")
    with source.open("rb") as f:
        data=f.read(1_048_577)
    if not 0 < len(data) <= 1_048_576 or hashlib.sha256(data).hexdigest()!=FENNEL_SHA256:
        raise ValueError("Fennel compiler SHA-256 mismatch")
    return data


def _runtime(language, command):
    if language == "python":
        return sys.executable
    if language == "lua":
        return next((exe for name in ("lua", "lua5.4", "lua5.3", "texlua")
                     if (exe := shutil.which(name))), None)
    return shutil.which(command)

def _run(args, work, *, timeout=20):
    allow={"PATH","HOME","SYSTEMROOT","WINDIR","PATHEXT","TMP","TEMP","TMPDIR","USERPROFILE","LOCALAPPDATA","APPDATA"}
    env={k:v for k,v in os.environ.items() if k.upper() in allow}
    env.update(LC_ALL="C", GOPROXY="off", GOSUMDB="off", GOTOOLCHAIN="local",
               GOWORK="off", GOENV="off", GOFLAGS="", CGO_ENABLED="0")
    with tempfile.TemporaryFile() as err:
        run=subprocess.run(args,cwd=work,env=env,check=False,timeout=timeout,stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE,stderr=err)
        if run.returncode or len(run.stdout)>40000:
            err.seek(max(0,err.tell()-450))
            raise ValueError(f"bundled language worker failed: {err.read(450).decode(errors='replace').strip()}")
    return run.stdout

def _strokes(raw,width,height):
    lines=raw.decode("ascii").splitlines()
    if not 1<=len(lines)<=28: raise ValueError("unexpected language stroke count")
    out=[]
    for row in lines:
        c,*numbers=row.split()
        if not re.fullmatch(r"#[0-9a-f]{6}",c) or not 5<=len(numbers)<=125 or len(numbers)%2!=1:
            raise ValueError("malformed language stroke")
        rad,start,end,*p=map(float,numbers)
        rad=_number(rad,.5,32)*width/180
        t0=_number(start,0,1); t1=_number(end,t0,1)
        pts=[[_number(x,0,180)*width/180,_number(y,0,320)*height/320]
             for x,y in zip(p[::2],p[1::2])]
        out.append({"color":c,"radius":max(.5,rad),"start":t0,"end":t1,"points":pts})
    return out

def make_scene(spec, folder):
    if not isinstance(spec,dict) or set(spec)-{"width","height","background","layers","camera_2d"}:
        raise ValueError("invalid language scene keys")
    width=integer(spec.get("width"),64,480)
    height=integer(spec.get("height"),64,640)
    if width%2 or height%2: raise ValueError("language scene needs even dimensions")
    layers=spec.get("layers")
    if not isinstance(layers,list) or not 1<=len(layers)<=8:
        raise ValueError("expected 1–8 bundled language layers")
    requests=[]
    for layer in layers:
        if not isinstance(layer,dict) or set(layer)!={"language","seed"}:
            raise ValueError("language layers need language and seed only")
        lang=layer["language"]
        if not isinstance(lang,str) or lang not in WORKERS:
            raise ValueError("unknown bundled language")
        seed=integer(layer["seed"],0,2**31-1)
        command,name,dialect=WORKERS[lang]
        exe=_runtime(lang,command)
        if not exe: raise ValueError(f"missing runtime for {lang}: {command}")
        if any(x[0]==lang for x in requests): raise ValueError("duplicate language layer")
        requests.append((lang,seed,command,exe,ROOT/name,dialect))
    background=_color(spec.get("background","#151a31"))
    if background=="none": raise ValueError("language scene needs a solid background")
    all_strokes=[]; reports=[]
    with tempfile.TemporaryDirectory(prefix="native-layers-",dir=folder) as work:
        for lang,seed,command,exe,path,dialect in requests:
            profile_proof={}
            if lang=="fennel":
                checked=Path(work)/"fennel-1.5.3.lua"
                checked.write_bytes(_fennel_profile())
                version=_run([exe,str(checked),"--version"],work).decode("ascii").strip()
                if version!=FENNEL_VERSION:
                    raise ValueError("unexpected Fennel or Lua version")
                raw=_run([exe,str(checked),str(path),str(seed)],work)
                profile_proof={"runtime":version,"compiler_sha256":FENNEL_SHA256}
            elif dialect:
                target=Path(work)/(lang+(".exe" if os.name=="nt" else ".bin"))
                if dialect=="go":
                    command_line=[exe,"build","-trimpath","-o",str(target),str(path)]
                elif dialect=="rust":
                    command_line=[exe,"--edition=2021","-O",str(path),"-o",str(target)]
                else:
                    command_line=[exe,f"-std={dialect}","-O2",str(path),"-o",str(target)]
                _run(command_line,work,timeout=65)
                raw=_run([str(target),str(seed)],work)
            elif lang=="bash":
                raw=_run([exe,"--noprofile","--norc",path.as_posix(),str(seed)],work)
            elif lang=="awk":
                raw=_run([exe,"-v",f"seed={seed}","-f",path.as_posix()],work)
            elif lang=="jq":
                raw=_run([exe,"-n","-r","--argjson","seed",str(seed),"-f",str(path)],work)
            elif lang=="python":
                raw=_run([exe,"-I",str(path),str(seed)],work)
            elif lang=="typescript":
                raw=_run([exe,"--experimental-strip-types",str(path),str(seed)],work)
            else:
                raw=_run([exe,str(path),str(seed)],work)
            strokes=_strokes(raw,width,height)
            all_strokes.extend(strokes)
            canonical=json.dumps(strokes,sort_keys=True,separators=(",",":")).encode()
            reports.append({"language":lang,"runtime":Path(exe).name if lang=="lua" else command,"seed":seed,"strokes":len(strokes),
                            "stroke_sha256":hashlib.sha256(canonical).hexdigest(), **profile_proof})
    scene={"width":width,"height":height,"background":background,"paper_grain":.018,"strokes":all_strokes}
    if "camera_2d" in spec: scene["camera_2d"]=spec["camera_2d"]
    ink_schema(scene)
    return scene,reports

def main():
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check",action="store_true",required=True)
    cli.parse_args()
    rows=[{"language":name,"command":worker[0],"state":
           "detected_not_tested" if _runtime(name, worker[0]) else "missing_or_not_on_path"}
          for name,worker in WORKERS.items() if name!="fennel"]
    if os.environ.get(FENNEL_ENV):
        try:
            _fennel_profile()
            fennel_state="detected_not_tested" if _runtime("fennel","lua5.4") else "missing_or_not_on_path"
        except (ValueError,OSError):
            fennel_state="invalid_profile"
    else:
        fennel_state="optional_profile_not_configured"
    rows.append({"language":"fennel","command":"lua5.4","state":fennel_state})
    print(json.dumps(rows,ensure_ascii=False,indent=2))
    if any(x["state"] in ("missing_or_not_on_path","invalid_profile") for x in rows):
        return 2
    return 0

if __name__=="__main__":
    raise SystemExit(main())
