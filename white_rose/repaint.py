"""Fit a bounded local reference to original White Rose brush strokes."""
import argparse
import base64
import hashlib
import json
import math
from pathlib import Path
from statistics import median_low
from .drawing import ink_schema, paint, paint_png
from .production import integer

def _color(rgb):
    return "#"+bytes(rgb).hex()

def _err(a,b):
    return sum((x-y)**2 for x,y in zip(a,b))

def _patch(im,w,x0,y0,x1,y1):
    return b"".join(im[3*(y*w+x0):3*(y*w+x1)] for y in range(y0,y1))

def _trial(target, canvas,w,h,pts,rgb,r):
    margin=math.ceil(r)+2
    x0=max(0,min(x for x,y in pts)-margin); x1=min(w,max(x for x,y in pts)+margin)
    y0=max(0,min(y for x,y in pts)-margin); y1=min(h,max(y for x,y in pts)+margin)
    before=_patch(canvas,w,x0,y0,x1,y1)
    ref=_patch(target,w,x0,y0,x1,y1)
    local=[(x-x0,y-y0,1.) for x,y in pts]
    cropped=(x1-x0,y1-y0,0,(0,0,0),0,"none",[("ink",rgb,r,1.,local,0.,0.)])
    after=paint(cropped,background=before)
    return _err(ref,before)-_err(ref,after),x0,y0,x1,y1,after

def fit(rgb,w,h,*,max_strokes=75):
    """Return editable JSON and a per-pass metric; pixel values are RGB bytes."""
    w=integer(w,16,160);h=integer(h,16,160);max_strokes=integer(max_strokes,9,100)
    if not isinstance(rgb,bytes) or len(rgb)!=w*h*3:
        raise ValueError("RGB buffer has the wrong length")
    edge=[x for x in range(w)]+[(h-1)*w+x for x in range(w)]+[y*w+i for y in range(1,h-1) for i in (0,w-1)]
    bg=tuple(median_low(rgb[3*p+k] for p in edge) for k in range(3))
    result={"width":w,"height":h,"background":_color(bg),"paper_grain":0,
            "stroke_schedule":{"direction":"source","hold":.12,"travel_weight":.08,"pause_px":.4},
            "strokes":[]}
    canvas=bytearray(bytes(bg)*(w*h)); initial=_err(rgb,canvas); error=initial
    trace=[]
    rad=max(4,round(min(w,h)/9))
    radii=[rad,max(2,round(rad*.55)),max(1,round(rad*.29))]
    for level,(r,cap,stage) in enumerate(zip(radii,[max_strokes//3,2*max_strokes//3,max_strokes],
                                            ["construction","outline","detail"])):
        count=0
        # Rank cells by the worst local residual, then refresh actual gain at each attempt.
        ranked=[]
        step=max(2,r)
        for ay in range(0,h,step):
            for ax in range(0,w,step):
                best=(-1,ax,ay)
                for y in range(ay,min(h,ay+step)):
                    for x in range(ax,min(w,ax+step)):
                        j=(y*w+x)*3
                        score=sum((rgb[j+c]-canvas[j+c])**2 for c in range(3))
                        if score>best[0]: best=(score,x,y)
                ranked.append(best)
        ranked.sort(key=lambda v:(-v[0],v[2],v[1]))
        for _,x,y in ranked[:max_strokes*7]:
            if len(result["strokes"])>=cap:break
            j=(y*w+x)*3
            color=tuple(rgb[j:j+3])
            if sum((color[c]-canvas[j+c])**2 for c in range(3))<27:continue
            choices=[[(x,y)]]
            for dx,dy in ((r,0),(0,r),(max(1,r*2//3),max(1,r*2//3)),(max(1,r*2//3),-max(1,r*2//3))):
                a=(max(0,min(w-1,x-dx)),max(0,min(h-1,y-dy)))
                b=(max(0,min(w-1,x+dx)),max(0,min(h-1,y+dy)))
                ai=3*(a[1]*w+a[0]); bi=3*(b[1]*w+b[0])
                if _err(color,rgb[ai:ai+3])<3600 and _err(color,rgb[bi:bi+3])<3600:
                    choices.append([a,b])
            best=None
            for pts in choices:
                hit=_trial(rgb,canvas,w,h,pts,color,r)
                if best is None or hit[0]>best[0][0]:best=(hit,pts)
            (gain,x0,y0,x1,y1,after),pts=best
            if gain<=0:continue
            line=3*(x1-x0)
            for k,y2 in enumerate(range(y0,y1)):
                j=3*(y2*w+x0); canvas[j:j+line]=after[k*line:(k+1)*line]
            error-=gain;count+=1
            result["strokes"].append({"points":[list(pt) for pt in pts],"stage":stage,
                                       "brush":"ink","radius":r,"color":_color(color)})
        trace.append({"stage":stage,"radius_px":r,"accepted":count,"sse":error})
    replay=paint(ink_schema(result))
    if replay!=canvas or _err(rgb,replay)!=error:
        raise RuntimeError("repaint metrics and final replay diverged")
    return result,{"width":w,"height":h,"strokes":len(result["strokes"]),"initial_sse":initial,
                   "final_sse":error,"passes":trace,"reference_rgb_sha256":hashlib.sha256(rgb).hexdigest(),
                   "render_rgb_sha256":hashlib.sha256(replay).hexdigest(),"source_pixels_in_scene":False,
                   "verified_scene_replay":True}

def read_reference(path, max_side):
    try:
        from PIL import Image, ImageOps
    except ImportError as exc:
        raise ValueError("Pillow required for reading PNG/JPEG") from exc
    if path.is_symlink() or not path.is_file() or path.stat().st_size>12_000_000:
        raise ValueError("reference must be a local file, up to 12 MB")
    with Image.open(path,formats=["PNG","JPEG"]) as im:
        if im.width*im.height>12_000_000 or getattr(im,"n_frames",1)!=1:
            raise ValueError("reference must be a single image, up to 12 megapixels")
        im=ImageOps.exif_transpose(im)
        im.thumbnail((max_side,max_side),Image.Resampling.LANCZOS)
        rgba=im.convert("RGBA")
        rgb=Image.new("RGB",rgba.size,(250,244,230))
        rgb.paste(rgba,mask=rgba.getchannel("A"))
        return rgb.tobytes(),*rgb.size

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("source",type=Path);a.add_argument("output",type=Path)
    a.add_argument("--max-side",type=int,default=128);a.add_argument("--strokes",type=int,default=75)
    v=a.parse_args()
    try:
        if v.output.exists() or v.output.is_symlink():
            raise ValueError("choose a new output directory")
        rgb,w,h=read_reference(v.source,integer(v.max_side,32,160))
        scene,note=fit(rgb,w,h,max_strokes=v.strokes)
        preview=base64.b64decode(paint_png(scene)["png_base64"],validate=True)
        v.output.mkdir()
        (v.output/"scene.json").write_text(json.dumps(scene,indent=2)+"\n")
        (v.output/"preview.png").write_bytes(preview)
        (v.output/"receipt.json").write_text(json.dumps(note,indent=2)+"\n")
        print(json.dumps(note))
    except (ValueError,OSError,RuntimeError) as exc:
        a.exit(2,f"White Rose repaint: {exc}\n")

if __name__=="__main__":
    main()
