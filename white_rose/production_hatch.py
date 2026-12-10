"""Animate production pen hatching, clipping the ink footprint, not just its path."""
import hashlib
from math import dist
from pathlib import Path
import re
import tempfile

from . import local_edit, penfill


_FACTOR=2


def _color(spec,name,default):
    value=spec.get(name,default)
    if not isinstance(value,str) or re.fullmatch(r"#[0-9a-fA-F]{6}",value) is None:
        raise ValueError(f"hatch {name} must be an RGB hex color")
    return value.lower()


def prepare(spec,width,height):
    keys={"polygon","holes","spacing","angle_deg","stroke_width","passes"}
    if not isinstance(spec,dict) or "polygon" not in spec or spec.keys()-keys-{"paper","ink"}:
        raise ValueError("hatch shot needs a polygon and documented settings")
    def points(seq):
        if not isinstance(seq,list) or not 3<=len(seq)<=64:
            raise ValueError("hatch rings require 3–64 distinct points")
        out=[]
        for p in seq:
            if (not isinstance(p,list) or len(p)!=2 or any(type(x) not in (int,float) for x in p)
                    or not (0<=p[0]<width and 0<=p[1]<height)):
                raise ValueError("hatch points must be finite canvas coordinates")
            out.append(tuple(p))
        if len(set(out))!=len(out):
            raise ValueError("hatch rings require distinct points")
        for i,a in enumerate(out):
            b=out[(i+1)%len(out)]
            for j in range(i+2,len(out)):
                if i==0 and j==len(out)-1:
                    continue
                if penfill._segments_touch(a,b,out[j],out[(j+1)%len(out)]):
                    raise ValueError("hatch ring crosses or touches itself")
        return out
    polygon=points(spec["polygon"])
    holes=spec.get("holes",[])
    if not isinstance(holes,list) or len(holes)>8:
        raise ValueError("hatch allows up to eight polygon holes")
    if type(spec.get("passes",1)) is not int:
        raise ValueError("hatch passes must be 1 or 2")
    params={}
    for key,lo,hi,default in (("spacing",2,200,14),("angle_deg",-360,360,35),
                              ("stroke_width",.5,50,3)):
        x=spec.get(key,default)
        if type(x) not in (int,float) or not lo<=x<=hi:
            raise ValueError(f"hatch {key} must be within [{lo}, {hi}]")
        params[key]=x
    rings=[points(x) for x in holes]
    source={"polygon":polygon,"holes":rings,"passes":spec.get("passes",1),**params}
    plan=penfill.penfill_hatch(**source)
    check=penfill.penfill_report(penfill.penfill_plan(
        {"film":{"name":"production hatch"},"source":source,"measured":plan}))
    if not check["penfill_ready"] or not 1<=plan["segment_count"]<=4096:
        raise ValueError("hatch needs verified geometry and ink coverage; review polygon and spacing")
    paper,ink=_color(spec,"paper","#122033"),_color(spec,"ink","#ebc895")
    if paper==ink:
        raise ValueError("hatch paper and ink must differ")
    return plan,polygon,rings,paper,ink


def canvases(plan, polygon, holes, paper, ink, *, width,height,frames):
    from PIL import Image, ImageChops, ImageDraw

    size=(width*_FACTOR,height*_FACTOR)
    def xy(p):
        return tuple(round(x*_FACTOR) for x in p)
    stencil=Image.new("L",size)
    m=ImageDraw.Draw(stencil)
    m.polygon([xy(x) for x in polygon],fill=255)
    for hole in holes:
        m.polygon([xy(x) for x in hole],fill=0)
    high=Image.new("L",size)
    pen=ImageDraw.Draw(high)
    segments=plan["segments"]
    lengths=[dist(a,b) for a,b in segments]
    total=sum(lengths)
    thickness=max(1,round(plan["stroke_width"]*_FACTOR))
    paper_layer=Image.new("RGB",(width,height),paper)
    ink_layer=Image.new("RGB",(width,height),ink)
    index,used=0,0.
    for f in range(frames):
        budget=total*f/(frames-1)
        while index<len(segments) and (f==frames-1 or used+lengths[index]<=budget):
            a,b=segments[index]
            if lengths[index]>0:
                pen.line([xy(a),xy(b)],fill=255,width=thickness)
            used+=lengths[index]
            index+=1
        reveal=high
        if index<len(segments) and budget>used:
            a,b=segments[index]
            fraction=min(1.,(budget-used)/lengths[index])
            tip=tuple(a[i]+fraction*(b[i]-a[i]) for i in range(2))
            reveal=high.copy()
            ImageDraw.Draw(reveal).line([xy(a),xy(tip)],fill=255,width=thickness)
        # BOX resampling gives each output pixel ink only from its own
        # in-shape subpixels. It cannot create a halo outside the stencil.
        mask=ImageChops.multiply(reveal,stencil).resize((width,height),Image.Resampling.BOX)
        frame=Image.composite(ink_layer,paper_layer,mask)
        yield frame,round(used,4),index


def render(spec,output,*,width,height,fps,frames,ff):
    if (any(type(x) is not int for x in (width,height,fps,frames)) or
        not (64<=width<=1080 and 64<=height<=1920 and 12<=fps<=30 and 12<=frames<=96) or
        width%2 or height%2 or width*height*frames>160_000_000):
        raise ValueError("hatch shot exceeds the raster or frame budget")
    args=prepare(spec,width,height)
    plan,polygon,holes,_,_=args
    hashes=[]
    output=Path(output)
    with tempfile.TemporaryDirectory(prefix="hatch-shot-",dir=output.parent) as folder:
        for i,(frame,_,done) in enumerate(canvases(*args,width=width,height=height,frames=frames)):
            hashes.append(hashlib.sha256(frame.tobytes()).hexdigest())
            frame.save(Path(folder)/f"frame-{i:03}.png",compress_level=1)
        if len(set(hashes))<2 or done!=plan["segment_count"]:
            raise ValueError("hatch needs visibly progressive ink")
        local_edit.run_tool(ff,["-v","error","-nostdin","-protocol_whitelist","file","-f","image2",
            "-framerate",str(fps),"-start_number","0","-i",str(Path(folder)/"frame-%03d.png"),
            "-frames:v",str(frames),"-an","-c:v","libx264","-preset","veryfast","-crf","17",
            "-pix_fmt","yuv420p","-threads","2",str(output)],timeout=120)
    return {"segments":done,"passes":spec.get("passes",1),"holes":len(holes),
            "path_sha256":plan["sha256"],"unique_source_canvases":len(set(hashes)),
            "final_canvas_sha256":hashes[-1],"stencil":"2x_outer_polygon_minus_holes"}
