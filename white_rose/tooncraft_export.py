"""Render local transparent PNG symbols using a compiled Tooncraft rig."""
from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image, ImageColor

MAX_JSON = 8 * 1024 * 1024


def _integer(v,lo,hi):
    if type(v) not in (int,float) or not lo <= v <= hi or int(v) != v:
        raise ValueError("invalid dimension, frame rate or frame count")
    return int(v)


def _validated(plan, files):
    if not isinstance(plan,dict) or not isinstance(files,dict):
        raise ValueError("expected a compiled plan and a symbol files object")
    content = dict(plan)
    claimed = content.pop("sha256",None)
    data = json.dumps(content,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    if len(data)>MAX_JSON or hashlib.sha256(data).hexdigest()!=claimed:
        raise ValueError("compiled rig hash does not match")
    w,h,fps = (_integer(plan[k],*limits) for k,limits in
               (("width",(16,1920)),("height",(16,1920)),("fps",(12,60))))
    if w%2 or h%2:
        raise ValueError("output width and height must be even")
    stats = plan["stats"]
    if any(stats[k] for k in ("orphans","unknown_symbols","cycles","unresolved",
                              "duplicate_bones","duplicate_symbols","joint_violation_count",
                              "unknown_pose_bones","outside_poses","duplicate_pose_times","out_of_order")):
        raise ValueError("rig has invalid references, limits or positions")
    frames = plan["frames"]
    n = _integer(stats["frames"],1,240)
    bones = {b["id"]:b["symbol"] for b in plan["bones"]}
    order = [b for b,s in bones.items() if s is not None]
    needed = {bones[b] for b in order}
    if not needed or set(files)!=needed:
        raise ValueError("provide PNG files for exactly the rig's bound symbols")
    if len(bones)>128 or len(order)>32 or n*w*h>96_000_000 or n*w*h*len(order)>360_000_000:
        raise ValueError("rig render exceeds the preview work budget")
    if len(frames)!=n:
        raise ValueError("rig frames are incomplete")
    library = {}
    for spec in plan["symbols"]:
        name = spec["id"]
        if name not in needed:
            continue
        sw,sh = (_integer(spec[k],1,1024) for k in ("width","height"))
        px,py = spec["pivot_x"],spec["pivot_y"]
        if not all(type(t) in (float,int) and 0<=t<=1 for t in (px,py)):
            raise ValueError("symbol pivot must be normalized")
        path = Path(files[name])
        if not path.is_file() or not 32<=path.stat().st_size<=8*1024*1024:
            raise ValueError("expected a local PNG asset up to 8 MiB")
        with Image.open(path) as im:
            if im.format!="PNG" or im.size!=(sw,sh) or getattr(im,"n_frames",1)!=1:
                raise ValueError("PNG must be a still matching the declared symbol dimensions")
            if "A" not in im.getbands() and "transparency" not in im.info:
                raise ValueError("symbol PNG needs an alpha channel")
            picture = im.convert("RGBA")
        library[name] = picture, px*sw, py*sh
    if set(library)!=needed:
        raise ValueError("missing declared symbols")
    return w,h,fps,frames,bones,order,library


def _encode(tool,args):
    binary=shutil.which(tool)
    if not binary:
        raise ValueError(f"{tool} is required")
    env=dict(os.environ,LC_ALL="C")
    env.pop("FFREPORT",None)
    p=subprocess.run([binary,*args],env=env,stdin=subprocess.DEVNULL,
                     capture_output=True,check=True,timeout=120)
    return p.stdout


def render(plan, files, output, *, background="#0e1424"):
    output=Path(output)
    if output.suffix.lower()!=".mp4" or output.exists() or output.is_symlink():
        raise ValueError("choose a new MP4 output")
    try:
        w,h,fps,frames,bones,order,library=_validated(plan,files)
        color=ImageColor.getrgb(background)
        if len(color)!=3:
            raise ValueError("MP4 background must be opaque")
        with tempfile.TemporaryDirectory(dir=output.parent,prefix=".tooncraft-") as folder:
            raw=Path(folder)/"frames.rgb"
            movie=Path(folder)/"preview.mp4"
            with raw.open("wb") as dest:
                for i,frame in enumerate(frames):
                    if frame["frame"]!=i or abs(frame["t"]-i/fps)>0.000002:
                        raise ValueError("misordered rig frame clock")
                    if set(frame["bones"])!=set(bones):
                        raise ValueError("frame does not contain the complete rig")
                    canvas=Image.new("RGBA",(w,h),color+(255,))
                    for bone in order:
                        row=frame["bones"][bone]
                        name=bones[bone]
                        if row["symbol"]!=name:
                            raise ValueError("frame symbol changed from the declared rig")
                        x,y,angle=(row[k] for k in ("x","y","world_angle_deg"))
                        if not all(type(t) in (int,float) and math.isfinite(t) for t in (x,y,angle)):
                            raise ValueError("invalid bone transform")
                        graphic,px,py=library[name]
                        c,s=math.cos(math.radians(angle)),math.sin(math.radians(angle))
                        matrix=(c,s,px-c*x-s*y,-s,c,py+s*x-c*y)
                        layer=graphic.transform((w,h),Image.Transform.AFFINE,matrix,Image.Resampling.BICUBIC)
                        canvas.alpha_composite(layer)
                    dest.write(canvas.convert("RGB").tobytes())
            _encode("ffmpeg",["-v","error","-nostdin","-xerror","-f","rawvideo",
                               "-pixel_format","rgb24","-video_size",f"{w}x{h}",
                               "-framerate",str(fps),"-i",str(raw),"-an",
                               "-c:v","libx264","-threads","2","-pix_fmt","yuv420p",
                               "-movflags","+faststart",str(movie)])
            proof=json.loads(_encode("ffprobe",["-v","error","-count_frames",
                       "-select_streams","v:0","-show_entries","stream=width,height,nb_read_frames,avg_frame_rate",
                       "-of","json",str(movie)]))["streams"][0]
            if (proof["width"],proof["height"],int(proof["nb_read_frames"]),Fraction(proof["avg_frame_rate"])) != (
                    w,h,len(frames),fps):
                raise ValueError("exported video failed frame clock or dimensions")
            os.link(movie,output)
    except (KeyError,TypeError,IndexError,subprocess.SubprocessError) as exc:
        raise ValueError("could not verify or encode the rig") from exc
    return {"frames":len(frames),"fps":fps,"width":w,"height":h,
            "symbols":len(library),"plan_sha256":plan["sha256"]}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan",type=Path)
    p.add_argument("symbols",type=Path,help="JSON object mapping symbol IDs to PNG paths")
    p.add_argument("output",type=Path)
    p.add_argument("--background",default="#0e1424")
    args=p.parse_args(argv)
    try:
        def read(path):
            with path.open("rb") as fp:
                raw=fp.read(MAX_JSON+1)
            if len(raw)>MAX_JSON:
                raise ValueError("JSON exceeds 8 MiB")
            return json.loads(raw)
        result=render(read(args.plan),read(args.symbols),args.output,background=args.background)
    except (OSError,ValueError) as exc:
        p.exit(2,f"tooncraft-export: {exc}\n")
    print(json.dumps(result))


if __name__=="__main__":
    main()
