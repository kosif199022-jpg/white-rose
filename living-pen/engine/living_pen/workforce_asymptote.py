"""Asymptote 2.85 frame export, then bounded verification of its EPS raster."""
import os
from pathlib import Path
import re
import shutil
import subprocess

from .language_workers import _environment
from .workforce_typeset import validate_image


def source_for(packet):
    w,h=packet["width"],packet["height"]
    if any(type(v) is not int or not 16 <= v <= 1024 for v in (w,h)):
        raise ValueError("invalid Asymptote frame dimensions")
    bg=packet["background"]
    def integer(v,lo,hi):
        if type(v) is not int or not lo<=v<=hi:
            raise ValueError("invalid numeric Asymptote input")
        return v
    def rgb(values):
        if len(values)!=3:
            raise ValueError("bad color")
        return "rgb("+",".join(f"{integer(c,0,255)}/255" for c in values)+")"
    # The native vector file explicitly bounds the fixed-size canvas.
    lines=["unitsize(1pt);",f"fill(box((0,0),({w},{h})),{rgb(bg)});"]
    paths=packet["paths"]
    if not 1<=len(paths)<=16:
        raise ValueError("invalid path count")
    for row in paths:
        opacity=integer(row["opacity_permille"],1,1000)
        width=integer(row["width_mpx"],1,64000)
        if len(row["color"])!=3:
            raise ValueError("bad stroke color")
        # EPS has no translucency; preblend against the fixed verification
        # canvas. This records geometric execution, not native alpha export.
        c=[round((integer(a,0,255)*opacity+b*(1000-opacity))/1000)
           for a,b in zip(row["color"],bg)]
        points=row["points"]
        if not 2<=len(points)<=2048:
            raise ValueError("invalid path size")
        path="--".join(f"({integer(x,0,w*1000)/1000:.3f},{h-integer(y,0,h*1000)/1000:.3f})" for x,y in points)
        lines.append(f"draw({path},{rgb(c)}+{width/1000:.3f}pt);")
    return "\n".join(lines)+"\n"


def render(packet, root, profiles):
    env=dict(_environment(),HOME=str(root),ASYMPTOTE_HOME=str(root),XDG_CACHE_HOME=str(root/"cache"))
    asy=shutil.which("asy")
    if not asy and profiles is not None:
        prefix=Path(profiles).resolve()/"asy"/"usr"
        candidate=prefix/"bin"/"asy"
        sources=prefix/"share"/"asymptote"
        if candidate.is_file() and sources.is_dir() and os.name=="posix":
            asy=str(candidate)
            env.update(ASYMPTOTE_DIR=str(sources),LD_LIBRARY_PATH=str(prefix/"lib"/"x86_64-linux-gnu"))
    gs=shutil.which("gs")
    if not asy or not gs:
        raise FileNotFoundError("native Asymptote and Ghostscript required")
    def run(args):
        return subprocess.run(args,cwd=root,env=env,check=True,timeout=35,capture_output=True)
    info=run([asy,"--version"])
    text=(info.stdout+info.stderr).decode("utf8",errors="replace")
    m=re.search(r"Asymptote version ([\d.]+)",text)
    if m is None:
        raise ValueError("the executable did not report a valid Asymptote version")
    (root/"fixture.asy").write_text(source_for(packet),encoding="ascii")
    run([asy,"-safe","-noglobalread","-tex","none","-f","eps","-o","frame","fixture.asy"])
    with (root/"frame.eps").open("rb") as file:
        eps=file.read(250001)
    if len(eps)>250000 or not eps.startswith(b"%!PS-Adobe-3.0 EPSF-"):
        raise ValueError("invalid native EPS")
    run([gs,"-q","-dSAFER","-dBATCH","-dNOPAUSE","-dEPSCrop","-sDEVICE=png16m",
         "-r72","-sOutputFile=frame.png","frame.eps"])
    raw=(root/"frame.png").read_bytes()
    validate_image(raw,packet)
    return raw,m.group(1)
