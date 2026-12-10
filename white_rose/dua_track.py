"""Measure bounded XY translation of an already approved RGBA layer in a local reel."""
from __future__ import annotations

import argparse
from fractions import Fraction
import json
import os
from pathlib import Path
import shutil
import subprocess

import numpy as np
from PIL import Image

from .dua_background import _video
from .dua_delivery import GateError, _input, _probe, _tool
from .dua_layers import _png


def _sample(plate):
    with Image.open(plate) as im:
        a=np.asarray(im)
    ys,xs=np.nonzero(a[:,:,3]>=250)
    if len(xs)<64:
        raise GateError("approved layer needs at least 64 nearly opaque pixels")
    pick=np.linspace(0,len(xs)-1,min(len(xs),192)).astype(np.intp)
    ys,xs=ys[pick],xs[pick]
    colors=a[ys,xs,:3].astype(np.int16)
    if np.max(np.ptp(colors,axis=0))<28:
        raise GateError("layer has no distinctive opaque color detail for matching")
    return ys,xs,colors


def _frames(source,start,end,crop):
    x,y,w,h=crop
    exe=shutil.which("ffmpeg")
    if not exe:
        raise GateError("FFmpeg is required")
    ft=f"trim=start_frame={start}:end_frame={end},format=rgb24,crop={w}:{h}:{x}:{y}"
    env = dict(os.environ,LC_ALL="C")
    env.pop("FFREPORT",None)
    p=subprocess.run([exe,"-v","error","-nostdin","-xerror","-protocol_whitelist","file",
                      "-noautorotate","-threads","2","-f","mov","-i",source,
                      "-map","0:v:0","-an","-vf",ft,"-fps_mode","passthrough",
                      "-threads","2","-pix_fmt","rgb24","-f","rawvideo","-"],
                     stdin=subprocess.DEVNULL,capture_output=True,timeout=90,env=env)
    if p.returncode or len(p.stdout)!=(end-start)*w*h*3:
        raise GateError("failed to decode the requested reference frames")
    return np.frombuffer(p.stdout,dtype=np.uint8).reshape(end-start,h,w,3)


def _verify_frame_clock(source,start,end,fps):
    raw,_=_tool("ffprobe",["-v","error","-protocol_whitelist","file","-f","mov",
               "-select_streams","v:0","-show_frames","-show_entries",
               "stream=time_base:frame=pts,best_effort_timestamp","-of","json",source],timeout=90)
    data=json.loads(raw)
    tb=Fraction(data["streams"][0]["time_base"])
    frames=data.get("frames",[])
    if len(frames)<end or any(Fraction(f.get("pts",f.get("best_effort_timestamp")))*tb
                               != Fraction(i)/fps for i,f in enumerate(frames[:end])):
        raise GateError("reference needs a constant frame clock starting at zero")


def track(reference,plate,start,end,*,x=0,y=0,radius=24):
    if any(type(v) is not int for v in (start,end,x,y,radius)) or not (
        0<=start<end and end-start<=72 and 1<=radius<=64 and abs(x)<=1080 and abs(y)<=1920):
        raise GateError("expected 1–72 frames and a search radius of 1–64 pixels")
    source=_input(reference)
    probe=_probe(source)
    vids=[s for s in probe.get("streams",[]) if s.get("codec_type")=="video"]
    if len(vids)!=1 or any(t.get("rotation",0)!=0 for t in vids[0].get("side_data_list",[])):
        raise GateError("reference needs one unrotated video track")
    meta=_video(source)
    fps=Fraction(meta["avg_frame_rate"])
    duration=Fraction(meta["duration"])
    if (meta["width"],meta["height"])!=(1080,1920) or fps not in (24,25,30):
        raise GateError("reference must be 1080×1920 at 24, 25 or 30 fps")
    if not 0<duration<=90 or end>round(duration*fps):
        raise GateError("motion window exceeds reference duration")
    plate=_png(plate)
    sy,sx,colors=_sample(plate)
    left,right=x-radius,x+radius
    top,bottom=y-radius,y+radius
    xmin,xmax=int(sx.min())+left,int(sx.max())+right
    ymin,ymax=int(sy.min())+top,int(sy.max())+bottom
    if xmin<0 or ymin<0 or xmax>=1080 or ymax>=1920:
        raise GateError("search area crosses the picture boundary; reduce radius or recenter")
    width,height=xmax-xmin+1,ymax-ymin+1
    if width*height>620000:
        raise GateError("searched artwork footprint is too large")
    if (end-start)*width*height*3 > 48*1024*1024:
        raise GateError("reference window exceeds the 48 MiB decoded crop budget; shorten the window or radius")
    _verify_frame_clock(source,start,end,fps)
    frames=_frames(source,start,end,(xmin,ymin,width,height))
    tx=np.arange(left,right+1,dtype=np.intp)[None,:]
    ty=np.arange(top,bottom+1,dtype=np.intp)[:,None]
    motion,quality=[],[]
    total=3*len(colors)
    for i,image in enumerate(frames,start):
        cost=np.zeros((2*radius+1,2*radius+1),dtype=np.int32)
        for yy,xx,c in zip(sy,sx,colors):
            pixels=image[ty+yy-ymin,tx+xx-xmin]
            cost+=np.abs(pixels.astype(np.int16)-c).sum(axis=2,dtype=np.int32)
        row,col=np.unravel_index(np.argmin(cost),cost.shape)
        best=int(cost[row,col])/total
        if best>23:
            raise GateError(f"reference mismatch at frame {i}: color error {best:.2f}")
        if row in (0,2*radius) or col in (0,2*radius):
            raise GateError(f"best match touches the search border at frame {i}")
        competitors=cost.copy()
        competitors[max(0,row-2):row+3,max(0,col-2):col+3]=1000000000
        margin=(int(competitors.min())-int(cost[row,col]))/total
        if margin<1.75:
            raise GateError(f"ambiguous position at frame {i}: margin {margin:.2f}")
        motion.append({"frame":i,"x":left+int(col),"y":top+int(row)})
        quality.append({"frame":i,"color_mae":round(best,3),"margin":round(margin,3)})
    return {"ok":True,"layer":{"path":str(Path(plate).name),"start_frame":start,
                              "end_frame":end,"motion":motion},
            "measured_frames":len(motion),"sampled_opaque_pixels":len(colors),"quality":quality}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("reference",type=Path)
    p.add_argument("approved_plate",type=Path)
    p.add_argument("start",type=int)
    p.add_argument("end",type=int)
    p.add_argument("--x",type=int,default=0)
    p.add_argument("--y",type=int,default=0)
    p.add_argument("--radius",type=int,default=24)
    args=p.parse_args(argv)
    try:
        value=track(args.reference,args.approved_plate,args.start,args.end,x=args.x,y=args.y,radius=args.radius)
    except (OSError,ValueError,KeyError,TypeError,ZeroDivisionError,subprocess.TimeoutExpired) as exc:
        print(json.dumps({"ok":False,"unverified":str(exc)},ensure_ascii=False))
        return 2
    print(json.dumps(value,indent=2))
    return 0


if __name__=="__main__":
    raise SystemExit(main())

