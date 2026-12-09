"""Lay out authored process diagrams in Graphviz and animate exact stage highlights."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unicodedata

from PIL import Image
from .local_edit import run_tool


def _reject(reason):
    raise ValueError("diagram "+reason)


def _plan(spec, frames):
    if not isinstance(spec,dict) or set(spec)!={"nodes","edges","stages"}:
        _reject("needs nodes, edges and stages")
    nodes,edges,stages=(spec[k] for k in ("nodes","edges","stages"))
    if not isinstance(nodes,list) or not 2<=len(nodes)<=12:
        _reject("needs 2–12 node labels")
    for label in nodes:
        if (not isinstance(label,str) or not 1<=len(label)<=34
                or not any(c.isalnum() for c in label)
                or not all(c in " -،؛·/()؟" or unicodedata.category(c)[0] in "LMN" for c in label)):
            _reject("node labels must be short plain text")
    def idx(x):
        return type(x) is int and 0<=x<len(nodes)
    if not isinstance(edges,list) or not 1<=len(edges)<=24:
        _reject("needs 1–24 edges")
    arcs=set()
    nexts={i:[] for i in range(len(nodes))}
    degree=[0]*len(nodes)
    for edge in edges:
        if (not isinstance(edge,list) or len(edge)!=2 or not all(idx(x) for x in edge)
                or edge[0]==edge[1] or tuple(edge) in arcs):
            _reject("edge is invalid or duplicated")
        a,b=edge
        arcs.add((a,b))
        nexts[a].append(b)
        degree[b]+=1
    ready=[i for i,n in enumerate(degree) if n==0]
    seen=0
    while ready:
        n=ready.pop()
        seen+=1
        for m in nexts[n]:
            degree[m]-=1
            if degree[m]==0:
                ready.append(m)
    if seen!=len(nodes):
        _reject("must be acyclic")
    if not isinstance(stages,list) or not 1<=len(stages)<=min(8,frames):
        _reject("needs 1–8 authored stages")
    plan=[]
    for s in stages:
        if not isinstance(s,dict) or set(s)!={"frame","active"}:
            _reject("stages need frame and active node indexes")
        f,active=s["frame"],s["active"]
        if (type(f) is not int or not 0<=f<frames or (not plan and f!=0)
                or (plan and f<=plan[-1][0]) or not isinstance(active,list)
                or not 1<=len(active)<=len(nodes) or not all(idx(n) for n in active)
                or len(set(active))!=len(active)):
            _reject("stages must begin at zero and increase inside the shot")
        plan.append((f,tuple(sorted(active))))
    return nodes, sorted(arcs), plan


def _source(labels,arcs,active):
    rows=['digraph authored {',
          'graph [bgcolor="#101b32", rankdir=TB, splines=spline, dpi=144, size="5,8", pad=.25, ranksep=.42, nodesep=.28];',
          'node [shape=box, style="rounded,filled", fontname="DejaVu Sans", fontsize=17, width=2.0, height=.54, margin=".16,.10", penwidth=1.4];']
    # Keep style syntax entirely generated. The only literals with user text are whitelisted labels.
    rows.append('edge [color="#77a8ce", penwidth=2, arrowsize=.7];')
    for i,name in enumerate(labels):
        fill,ink,outline=("#f2c989","#14203a","#ffe0a3") if i in active else ("#1d3451","#e3edf8","#537ba0")
        rows.append(f'n{i} [label="{name}", fillcolor="{fill}", fontcolor="{ink}", color="{outline}"];')
    rows.extend(f"n{start} -> n{end};" for start,end in arcs)
    return "\n".join(rows+["}",""])


def render(spec,dest,*,width,height,frames,fps,ff):
    labels,arcs,plan=_plan(spec,frames)
    if width*height*len(plan)>13_000_000:
        _reject("exceeds stage raster budget")
    dot=shutil.which("dot")
    if not dot:
        _reject("needs the local Graphviz dot renderer")
    version=subprocess.run([dot,"-V"],capture_output=True,encoding="utf-8",
                           errors="replace",timeout=8,check=True).stderr.strip()
    if not version.startswith("dot - graphviz version "):
        _reject("could not identify Graphviz version")
    result=[]
    dims=None
    with tempfile.TemporaryDirectory(prefix="graph-",dir=Path(dest).parent) as folder:
        work=Path(folder)
        for i,(start,active) in enumerate(plan):
            end=plan[i+1][0] if i+1<len(plan) else frames
            source=work/f"stage{i}.dot"
            raster=work/f"stage{i}.png"
            source.write_text(_source(labels,arcs,active),encoding="utf-8")
            run_tool(dot,["-Tpng:cairo","-o",str(raster),str(source)],timeout=15)
            with Image.open(raster) as im:
                if im.format!="PNG" or max(im.size)>1600:
                    _reject("native raster dimensions are invalid")
                if dims is not None and im.size!=dims:
                    _reject("native layout shifted across stages")
                dims=im.size
                im.verify()
            png_hash=hashlib.sha256(raster.read_bytes()).hexdigest()
            result.append({"start_frame":start,"end_frame_exclusive":end,
                           "active":list(active),"png_sha256":png_hash})
            for f in range(start,end):
                os.link(raster,work/f"frame{f:03d}.png")
        fit=f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=0x101b32,setsar=1"
        run_tool(ff,["-v","error","-nostdin","-framerate",str(fps),"-f","image2","-start_number","0",
                  "-i",str(work/"frame%03d.png"),"-frames:v",str(frames),"-vf",fit,"-an",
                  "-c:v","libx264","-threads","2","-pix_fmt","yuv420p","-crf","17",str(dest)],timeout=55)
    return {"renderer":version,"nodes":len(labels),"edges":len(arcs),
            "frames":frames,"native_raster_size":list(dims),"stages":result}
