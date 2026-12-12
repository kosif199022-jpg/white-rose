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
NADESIKO_ENV="WHITE_ROSE_NADESIKO_ROOT"
NADESIKO_VERSION="3.8.12"
FENNEL_ENV="WHITE_ROSE_FENNEL_COMPILER"
FENNEL_SHA256="7edd9c6b0bb055e29434e655766100609c255be021336f5bb2b572672c55cc10"
FENNEL_VERSION="Fennel 1.5.3 on PUC Lua 5.4"
_FINISH_KEYS=("camera_2d", "camera_roll", "focus_rack", "focus_light",
              "highlight_glow", "edge_vignette", "iris_aperture")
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
    "nadesiko":("node","rosette.nako3",None),
    "metafont":("mf","ribbed_vault.mf",None),
    "metapost":("mpost","tidal_fern.mp",None),
    "fortran":("gfortran","wavefront.f90","f2008"),
    "php":("php","forked_sky.php",None),
    "sql":("sqlite3","rain_seeds.sql",None),
    "postscript":("gs","guilloche.ps",None),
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


def _nadesiko_entry():
    configured=os.environ.get(NADESIKO_ENV)
    if not configured or not Path(configured).is_absolute():
        raise ValueError(f"set {NADESIKO_ENV} to a trusted absolute npm profile directory")
    root=Path(configured).resolve()
    package=(root/"node_modules"/"nadesiko3").resolve()
    metadata=(package/"package.json").resolve()
    entry=(package/"src"/"cnako3.mjs").resolve()
    if (not package.is_relative_to(root) or not metadata.is_relative_to(package)
            or not entry.is_relative_to(package) or not entry.is_file()):
        raise ValueError(f"expected the Nadesiko {NADESIKO_VERSION} CLI in {NADESIKO_ENV}")
    try:
        with metadata.open("rb") as f:
            data=json.loads(f.read(32769))
        if (not isinstance(data,dict) or data.get("name")!="nadesiko3"
                or data.get("version")!=NADESIKO_VERSION):
            raise ValueError
    except (OSError,ValueError) as error:
        raise ValueError(f"expected nadesiko3 package version {NADESIKO_VERSION}") from error
    return entry


def _nadesiko_geometry(exe, path, seed, work):
    entry=_nadesiko_entry()
    version=_run([exe,str(entry),"--version"],work).decode("ascii").strip()
    if version!="v"+NADESIKO_VERSION:
        raise ValueError("unexpected Nadesiko CLI version")
    template=path.read_text(encoding="utf-8")
    token="__WHITE_ROSE_SEED__"
    if template.count(token)!=1:
        raise ValueError("invalid bundled Nadesiko worker")
    script=Path(work)/"rosette.nako3"
    script.write_text(template.replace(token,str(seed)),encoding="utf-8")
    petals=json.loads(_run([exe,str(entry),str(script)],work))
    if not isinstance(petals,list) or len(petals)!=10:
        raise ValueError("expected ten Nadesiko petal paths")
    colors=("#ffbf68","#f08b88","#facc98","#db9dca","#ffd27f")
    lines=[]
    for i,points in enumerate(petals):
        if not isinstance(points,list) or len(points)!=33:
            raise ValueError("expected 33 points per Nadesiko petal")
        geometry=[]
        for point in points:
            if not isinstance(point,list) or len(point)!=2:
                raise ValueError("invalid Nadesiko point")
            geometry.extend((_number(point[0],0,180),_number(point[1],0,320)))
        lines.append(f"{colors[i%len(colors)]} 1.5 {i*.047:.3f} {.31+i*.047:.3f} "+
                     " ".join(f"{x:.9f}" for x in geometry))
    return "\n".join(lines).encode("ascii"), version


def _metafont_geometry(exe,path,seed,work):
    version=_run([exe,"--version"],work).decode("ascii",errors="replace").splitlines()
    if not version or not re.fullmatch(r"Metafont [0-9.]+(?: \([^\r\n]{1,110}\))?",version[0]):
        raise ValueError("unexpected METAFONT compiler")
    source=path.read_text(encoding="ascii")
    if source.count("__LIFT__")!=1 or source.count("__SKEW__")!=1:
        raise ValueError("invalid bundled METAFONT template")
    source=source.replace("__LIFT__",str(seed%19)).replace("__SKEW__",str(seed%13))
    worker=Path(work)/"vault.mf"
    worker.write_text(source,encoding="ascii")
    output=_run([exe,"-ini","-interaction=nonstopmode","-halt-on-error","-no-mktex=mf",
                 "-no-parse-first-line",worker.name],work).decode("ascii",errors="strict")
    points=re.findall(r"^>> +\((\d+(?:\.\d+)?),(\d+(?:\.\d+)?)\)(?: +\))?[ \t]*$",output,re.M)
    if len(points)!=9*41 or sum(row.startswith(">>") for row in output.splitlines())!=len(points):
        raise ValueError("expected 369 METAFONT sample pairs")
    colors=("#e8c59a","#ecbd95","#edab85","#d18f87","#c47f8d","#b777a6","#9c73ad","#89649f","#795b95")
    strokes=[]
    for i,color in enumerate(colors):
        start=.045*i
        geom=" ".join(x+" "+y for x,y in points[41*i:41*(i+1)])
        strokes.append(f"{color} {2.15-.12*i:.2f} {start:.3f} {start+.40:.3f} "+geom)
    return "\n".join(strokes).encode("ascii"),{
        "runtime":version[0],"geometry_points":len(points),
        "worker_sha256":hashlib.sha256(worker.read_bytes()).hexdigest()}


def _metapost_geometry(exe,path,seed,work):
    version=_run([exe,"--version"],work).decode("ascii",errors="replace").splitlines()
    if not version or not re.fullmatch(r"MetaPost [0-9.]+(?: \([^\r\n]{1,110}\)){1,2}",version[0]):
        raise ValueError("unexpected MetaPost runtime")
    source=path.read_text(encoding="ascii")
    if source.count("__DRIFT__")!=1 or source.count("__REACH__")!=1:
        raise ValueError("invalid bundled MetaPost template")
    source=source.replace("__DRIFT__",str(seed%9)).replace("__REACH__",str(seed%11))
    worker=Path(work)/"fern.mp"
    worker.write_text(source,encoding="ascii")
    output=_run([exe,"-ini","-restricted","-interaction=nonstopmode","-halt-on-error",
                 worker.name],work).decode("ascii",errors="strict")
    points=re.findall(r"^>> +\((\d+(?:\.\d+)?),(\d+(?:\.\d+)?)\)(?: +\))?[ \t]*$",output,re.M)
    if len(points)!=13*41 or sum(row.startswith(">>") for row in output.splitlines())!=len(points):
        raise ValueError("expected 533 MetaPost sample pairs")
    colors=("#90e8cd","#4ac2ca","#5db9d7","#58d8bd","#8edcde","#78c8bb","#98dfb3")
    strokes=[]
    for i in range(13):
        start=0 if i==0 else .14+((i-1)//2)*.09
        color=colors[0 if i==0 else 1+((i-1)//2)]
        radius=1.75 if i==0 else 1.28-i*.046
        geom=" ".join(x+" "+y for x,y in points[41*i:41*(i+1)])
        strokes.append(f"{color} {radius:.3f} {start:.3f} {start+(0.73 if i==0 else 0.29):.3f} "+geom)
    return "\n".join(strokes).encode("ascii"),{
        "runtime":version[0],"geometry_points":len(points),"sampling":"arc_length",
        "worker_sha256":hashlib.sha256(worker.read_bytes()).hexdigest()}


def _postscript_geometry(exe,path,seed,work):
    version=_run([exe,"--version"],work).decode("ascii").strip()
    if not re.fullmatch(r"[0-9]+\.[0-9]+(?:\.[0-9]+)?", version) or int(version.split(".")[0])<10:
        raise ValueError("PostScript worker requires trusted Ghostscript 10 or newer")
    # No job-provided EPS files or options. Ghostscript sees only our installed
    # script and a validated integer.
    raw=_run([exe,"-q","-dSAFER","-dBATCH","-dNOPAUSE","-dNODISPLAY",
              f"-dRoseSeed={seed}","-f",str(path)],work)
    rows=[row.split() for row in raw.decode("ascii").splitlines()]
    if len(rows)!=14 or any(len(row)!=122 or row[:2]!=row[-2:] for row in rows):
        raise ValueError("PostScript worker did not return fourteen closed paths")
    palette=("#e3b46e","#e1bf7e","#d8c590","#bcc89d","#96c5ad","#73c0b7","#4daeb5")
    lines=[]
    for i,row in enumerate(rows):
        t=i*0.044
        lines.append(f"{palette[i//2]} {1.12-i*.021:.3f} {t:.3f} {t+.38:.3f} "+" ".join(row))
    return "\n".join(lines).encode("ascii"),{
        "runtime":f"Ghostscript {version}","geometry_points":14*61,"motif":"guilloche",
        "worker_sha256":hashlib.sha256(path.read_bytes()).hexdigest()}


# Only the host can choose a compiler. Never take paths from scene JSON.
HOST_BIN = {"php": "WHITE_ROSE_PHP", "fortran": "WHITE_ROSE_GFORTRAN",
            "sql": "WHITE_ROSE_SQLITE3", "go": "WHITE_ROSE_GO", "ruby": "WHITE_ROSE_RUBY",
            "rust": "WHITE_ROSE_RUSTC", "fennel": "WHITE_ROSE_LUA54",
            "nadesiko": "WHITE_ROSE_NODE"}


def _candidates(language, command):
    override = os.environ.get(HOST_BIN[language])
    if override:
        if Path(override).is_absolute() and Path(override).is_file() and os.access(override, os.X_OK):
            yield override
        return
    names = [command]
    if language == "ruby":
        names.extend(f"ruby3.{minor}" for minor in range(5, -1, -1))
    if language == "go":
        names.extend(["/usr/local/go/bin/go", "/usr/lib/go/bin/go",
                      "/opt/homebrew/bin/go", "/usr/local/bin/go"])
        if os.name == "nt":
            names.append("C:/Program Files/Go/bin/go.exe")
    if language == "rust":
        names.append(str(Path.home() / ".cargo" / "bin" / ("rustc.exe" if os.name == "nt" else "rustc")))
    seen = set()
    for name in names:
        exe = shutil.which(name)
        if exe and Path(exe).is_absolute() and exe not in seen:
            seen.add(exe)
            yield exe


def _go_compiler(first, work):
    # A different program named "go" is present on some hosts.
    for exe in dict.fromkeys([first, *_candidates("go", "go")]):
        try:
            version = _run([exe, "version"], work, timeout=5).decode("ascii").strip()
        except (OSError, ValueError, subprocess.TimeoutExpired):
            continue
        if re.fullmatch(r"go version go[0-9]+[.][0-9]+[^ ]* [a-z0-9]+/[a-z0-9_]+", version):
            return exe, version
    raise ValueError("No Go compiler passed 'go version'. Set WHITE_ROSE_GO to the absolute Go SDK executable.")


_EMBEDDED_SQL = "python:sqlite3"
_RAIN_TEMPLATE = "395ead183da45cb832786448c4ed78c79dc0cb252be43f1fc0a7b5ae31a9a7c9"


def _embedded_rain(sql, seed):
    """Only the shipped rain generator may run in the host process."""
    if hashlib.sha256(sql.strip().encode("ascii")).hexdigest() != _RAIN_TEMPLATE:
        raise ValueError("unexpected bundled rain query")
    import sqlite3
    from contextlib import closing
    try:
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("PRAGMA query_only=ON")
            rows = db.execute(sql.replace("__SEED__", "?"), (seed,)).fetchall()
    except sqlite3.Error as exc:
        raise ValueError("embedded SQLite rain failed") from exc
    if len(rows) != 24:
        raise ValueError("unexpected rain stroke count")
    return "\n".join(row[0] for row in rows).encode("ascii"), sqlite3.sqlite_version


def _runtime(language, command):
    if language == "sql":
        cli = next(_candidates(language, command), None)
        if cli or os.environ.get(HOST_BIN[language]):
            return cli
        try:
            import sqlite3
        except ImportError:
            return None
        return _EMBEDDED_SQL
    if language in HOST_BIN:
        return next(_candidates(language, command), None)
    if language == "postscript" and os.name=="nt":
        return shutil.which("gswin64c") or shutil.which("gswin32c")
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

def _layer_window(value):
    if not isinstance(value,list) or len(value)!=2:
        raise ValueError("language layer window expects [start, end]")
    try:
        start,end=(_number(v,0,1) for v in value)
    except ValueError as error:
        raise ValueError("language layer window must be finite and inside [0, 1]") from error
    if end<=start:
        raise ValueError("language layer window must have positive length")
    return start,end


def make_scene(spec, folder):
    if not isinstance(spec,dict) or set(spec)-{"width","height","background","layers",*_FINISH_KEYS}:
        raise ValueError("invalid language scene keys")
    width=integer(spec.get("width"),64,480)
    height=integer(spec.get("height"),64,640)
    if width%2 or height%2: raise ValueError("language scene needs even dimensions")
    layers=spec.get("layers")
    if not isinstance(layers,list) or not 1<=len(layers)<=8:
        raise ValueError("expected 1–8 bundled language layers")
    requests=[]
    for layer in layers:
        if not isinstance(layer,dict) or set(layer)-{"window"}!={"language","seed"}:
            raise ValueError("language layers need language, seed and an optional window")
        window=_layer_window(layer["window"]) if "window" in layer else None
        lang=layer["language"]
        if not isinstance(lang,str) or lang not in WORKERS:
            raise ValueError("unknown bundled language")
        seed=integer(layer["seed"],0,2**31-1)
        command,name,dialect=WORKERS[lang]
        exe=_runtime(lang,command)
        if not exe: raise ValueError(f"missing runtime for {lang}: {command}")
        if any(x[0]==lang for x in requests): raise ValueError("duplicate language layer")
        requests.append((lang,seed,command,exe,ROOT/name,dialect,window))
    background=_color(spec.get("background","#151a31"))
    if background=="none": raise ValueError("language scene needs a solid background")
    all_strokes=[]; reports=[]
    with tempfile.TemporaryDirectory(prefix="native-layers-",dir=folder) as work:
        for lang,seed,command,exe,path,dialect,window in requests:
            profile_proof={}
            if lang=="fennel":
                checked=Path(work)/"fennel-1.5.3.lua"
                checked.write_bytes(_fennel_profile())
                version=_run([exe,str(checked),"--version"],work).decode("ascii").strip()
                if version!=FENNEL_VERSION:
                    raise ValueError("unexpected Fennel or Lua version")
                raw=_run([exe,str(checked),str(path),str(seed)],work)
                profile_proof={"runtime":version,"compiler_sha256":FENNEL_SHA256}
            elif lang=="postscript":
                raw,profile_proof=_postscript_geometry(exe,path,seed,work)
            elif lang=="metapost":
                raw,profile_proof=_metapost_geometry(exe,path,seed,work)
            elif lang=="metafont":
                raw,profile_proof=_metafont_geometry(exe,path,seed,work)
            elif lang=="nadesiko":
                raw,version=_nadesiko_geometry(exe,path,seed,work)
                profile_proof={"runtime":f"Nadesiko {version} on Node.js"}
            elif dialect:
                target=Path(work)/(lang+(".exe" if os.name=="nt" else ".bin"))
                if dialect=="go":
                    exe, profile_proof["runtime"] = _go_compiler(exe, work)
                    command_line=[exe,"build","-trimpath","-o",str(target),str(path)]
                elif dialect=="rust":
                    command_line=[exe,"--edition=2021","-O",str(path),"-o",str(target)]
                else:
                    command_line=[exe,f"-std={dialect}","-O2",str(path),"-o",str(target)]
                _run(command_line,work,timeout=65)
                raw=_run([str(target),str(seed)],work)
            elif lang=="php":
                raw=_run([exe,"-n","-f",str(path),"--",str(seed)],work)
            elif lang=="sql":
                sql=path.read_text(encoding="ascii")
                if sql.count("__SEED__") != 1:
                    raise ValueError("invalid rain seed template")
                if exe == _EMBEDDED_SQL:
                    raw, version = _embedded_rain(sql, seed)
                    profile_proof = {"runtime": _EMBEDDED_SQL, "sqlite_version": version}
                else:
                    raw=_run([exe,"-batch","-safe","-init",os.devnull,":memory:",
                              sql.replace("__SEED__",str(seed))],work)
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
            if window is not None:
                start,end=window
                for stroke in strokes:
                    # Clamp roundoff at the endpoints without changing geometry.
                    for key in ("start","end"):
                        stroke[key]=min(end,max(start,start+(end-start)*stroke[key]))
                profile_proof["window"]=list(window)
            all_strokes.extend(strokes)
            canonical=json.dumps(strokes,sort_keys=True,separators=(",",":")).encode()
            reports.append({"language":lang,"runtime":Path(exe).name if lang=="lua" else command,"seed":seed,"strokes":len(strokes),
                            "stroke_sha256":hashlib.sha256(canonical).hexdigest(), **profile_proof})
    scene={"width":width,"height":height,"background":background,"paper_grain":.018,"strokes":all_strokes}
    # local_draw validates fixed effect schemas against the actual shot duration.
    scene.update({k:spec[k] for k in _FINISH_KEYS if k in spec})
    if len(all_strokes) > 100:
        raise ValueError("Scene exceeds 100 strokes. Split layers with python -m white_rose.language_pack")
    ink_schema(scene)
    return scene,reports

def runtime_states():
    """State of every bundled language worker; runs nothing."""
    rows = []
    for name, (command, _, _) in WORKERS.items():
        if name in ("fennel", "nadesiko"):
            continue
        runtime = _runtime(name, command)
        rows.append({"language": name,
                     "command": _EMBEDDED_SQL if runtime == _EMBEDDED_SQL else command,
                     "state": "detected_not_tested" if runtime else "missing_or_not_on_path"})
    if os.environ.get(FENNEL_ENV):
        try:
            _fennel_profile()
            fennel_state="detected_not_tested" if _runtime("fennel","lua5.4") else "missing_or_not_on_path"
        except (ValueError,OSError):
            fennel_state="invalid_profile"
    else:
        fennel_state="optional_profile_not_configured"
    rows.append({"language":"fennel","command":"lua5.4","state":fennel_state})
    nadesiko_state="optional_profile_not_configured"
    if os.environ.get(NADESIKO_ENV):
        try:
            _nadesiko_entry()
            nadesiko_state="detected_not_tested" if _runtime("nadesiko","node") else "missing_or_not_on_path"
        except (OSError,ValueError):
            nadesiko_state="invalid_profile"
    rows.append({"language":"nadesiko","command":"node","state":nadesiko_state})
    return rows

def main():
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check",action="store_true",required=True)
    cli.parse_args()
    rows=runtime_states()
    print(json.dumps(rows,ensure_ascii=False,indent=2))
    if any(x["state"] in ("missing_or_not_on_path","invalid_profile") for x in rows):
        return 2
    return 0

if __name__=="__main__":
    raise SystemExit(main())
