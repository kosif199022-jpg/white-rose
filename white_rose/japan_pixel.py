"""Render a bounded, declarative pixel animation with native Pyxel."""
import argparse
from importlib.metadata import version
import json
import os
from pathlib import Path
import shutil
import tempfile

from . import local_edit
from .production import integer
from .rig_motion import sample_track

PALETTE = ("0b1022","202945","45416c","14575b","604d59","6d7890","a4b5c8","f3e4ce",
           "ca5269","e68360","f7bb72","497f78","57a7a1","777193","e891a6","ebbbac")

def compile_scene(d):
    if not isinstance(d,dict) or d.keys()-{"width","height","frames","fps","background","layers"}:
        raise ValueError("unexpected pixel scene fields")
    w,h=integer(d["width"],24,128),integer(d["height"],24,160)
    if w%2 or h%2:raise ValueError("use even pixel dimensions")
    n,fps=integer(d["frames"],2,96),integer(d["fps"],12,30)
    background=integer(d.get("background",0),0,15)
    raw=d["layers"]
    if not isinstance(raw,list) or not 1<=len(raw)<=16:
        raise ValueError("expected 1–16 pixel layers")
    layers=[]; count=0
    for layer in raw:
        if not isinstance(layer,dict) or layer.keys()-{"keys","shapes"}:
            raise ValueError("invalid pixel layer")
        shapes=layer["shapes"]
        if not isinstance(shapes,list) or not shapes or (count:=count+len(shapes))>1200:
            raise ValueError("expected 1–1200 total pixel shapes")
        operations=[]
        for s in shapes:
            if not isinstance(s,list) or not s or type(s[0]) is not str:
                raise ValueError("invalid pixel shape")
            name=s[0]
            sizes={"rect":6,"line":6,"tri":8,"circ":5}
            if name not in sizes or len(s)!=sizes[name]:raise ValueError("unsupported pixel shape")
            vals=[integer(v,-384,384) for v in s[1:-1]]
            if name=="rect" and min(vals[2:])<=0:raise ValueError("invalid rect size")
            if name=="circ" and vals[-1]<=0:raise ValueError("invalid circle radius")
            operations.append((name,vals,integer(s[-1],0,15)))
        keys=layer.get("keys",[{"frame":0,"xy":[0,0]}])
        if not isinstance(keys,list) or any(not isinstance(k,dict) or k.keys()-{"frame","xy","ease"} for k in keys):
            raise ValueError("invalid layer motion keys")
        motion=sample_track(keys,n)
        if any(abs(x)>384 or abs(y)>384 for x,y in motion):raise ValueError("layer motion out of bounds")
        layers.append((operations,motion))
    return w,h,n,fps,background,layers

def render(d, output):
    w,h,n,fps,background,layers=compile_scene(d)
    output=Path(output).absolute()
    if output.suffix.lower()!=".mp4" or output.exists() or output.is_symlink():
        raise ValueError("choose a new MP4 output")
    ff,fp=shutil.which("ffmpeg"),shutil.which("ffprobe")
    if not ff or not fp:raise ValueError("FFmpeg and ffprobe required")
    try:
        import pyxel
    except ImportError as exc:
        raise ValueError("Pyxel is missing; use the existing approved installation profile") from exc
    pic=pyxel.Image(w,h)
    color=tuple(bytes.fromhex(x) for x in PALETTE)
    identical=0;previous=None
    with tempfile.TemporaryDirectory(dir=output.parent,prefix=".white-rose-pixel-") as temp:
        temp=Path(temp);src=temp/"rgb.dat";dst=temp/"proof.mp4"
        with src.open("wb") as f:
            for frame in range(n):
                pic.cls(background)
                for operations,motion in layers:
                    dx,dy=map(round,motion[frame])
                    for name,v,c in operations:
                        if name=="rect":pic.rect(v[0]+dx,v[1]+dy,v[2],v[3],c)
                        elif name=="circ":pic.circ(v[0]+dx,v[1]+dy,v[2],c)
                        elif name=="line":pic.line(v[0]+dx,v[1]+dy,v[2]+dx,v[3]+dy,c)
                        else:pic.tri(v[0]+dx,v[1]+dy,v[2]+dx,v[3]+dy,v[4]+dx,v[5]+dy,c)
                rgb=b"".join(color[pic.pget(x,y)] for y in range(h) for x in range(w))
                identical+=rgb==previous;previous=rgb
                f.write(rgb)
        local_edit.run_tool(ff,["-v","error","-nostdin","-f","rawvideo","-pixel_format","rgb24","-video_size",f"{w}x{h}",
            "-framerate",str(fps),"-i",str(src),"-vf","scale=iw*3:ih*3:flags=neighbor",
            "-c:v","libx264","-crf","16","-threads","2","-pix_fmt","yuv420p","-movflags","+faststart",str(dst)])
        video=local_edit.receipt(fp,dst)["streams"][0]
        if (int(video["nb_frames"]),video["width"],video["height"])!=(n,3*w,3*h):
            raise ValueError("pixel video verification failed")
        os.link(dst,output)
    return {"engine":"Pyxel","engine_version":version("pyxel"),"frames":n,"fps":fps,"native_size":[w,h],
            "export_size":[3*w,3*h],"unchanged_adjacent_raw_frames":identical}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args()
    try:
        from .produce import read_obj
        print(json.dumps(render(read_obj(a.scene,200000),a.output)))
    except (OSError,ValueError,KeyError,TypeError) as e:
        p.exit(2,f"White Rose Pyxel: {e}\n")

if __name__=="__main__":main()

