"""Recolor one bounded RGB region while preserving shading and alpha."""
import argparse
import colorsys
import json
import os
from pathlib import Path
import re
import tempfile

def _color(s):
    if not isinstance(s,str) or not re.fullmatch(r"#[0-9a-fA-F]{6}",s):raise ValueError("use #RRGGBB colors")
    return tuple(bytes.fromhex(s[1:]))

def rgba(pixels, width, height, rgb_from, rgb_to, *, region=None, tolerance=45):
    if type(width) is not int or type(height) is not int or min(width,height)<1 or width*height>2_100_000 or len(pixels)!=4*width*height:
        raise ValueError("invalid RGBA layout")
    if type(tolerance) is not int or not 0<=tolerance<=120:raise ValueError("tolerance 0–120")
    box=region if region is not None else [0,0,width,height]
    if not isinstance(box,(list,tuple)) or len(box)!=4 or any(type(x) is not int for x in box):raise ValueError("expected four region coordinates")
    x0,y0,x1,y1=box
    if not (0<=x0<x1<=width and 0<=y0<y1<=height):raise ValueError("region outside image")
    old=_color(rgb_from);new=_color(rgb_to)
    if old==new:return bytes(pixels),0
    _,ls,_=colorsys.rgb_to_hls(*(x/255 for x in old))
    hd,ld,sd=colorsys.rgb_to_hls(*(x/255 for x in new))
    out=bytearray(pixels);n=0
    limit=tolerance**2
    for y in range(y0,y1):
        for x in range(x0,x1):
            i=(y*width+x)*4
            if not out[i+3]:continue
            r,g,b=out[i:i+3]
            if (r-old[0])**2+(g-old[1])**2+(b-old[2])**2>limit:continue
            if (r,g,b)==old: change=new
            else:
                lig=(max(r,g,b)+min(r,g,b))/510
                adj=ld+(lig-ls)*(ld/max(ls,.001) if lig<ls else (1-ld)/max(1-ls,.001))
                change=tuple(round(c*255) for c in colorsys.hls_to_rgb(hd,min(1,max(0,adj)),sd))
            if tuple(out[i:i+3])!=change:
                out[i:i+3]=bytes(change);n+=1
    return bytes(out),n

def png(input_path, output_path, **options):
    try:from PIL import Image
    except ImportError as e:raise ValueError("Pillow required for the optional PNG file adapter") from e
    input_path,output_path=Path(input_path),Path(output_path)
    if input_path.suffix.lower()!=".png" or output_path.suffix.lower()!=".png" or output_path.exists() or output_path.is_symlink():
        raise ValueError("choose a PNG input and a new PNG output")
    if not 0<input_path.stat().st_size<=16_000_000:raise ValueError("PNG exceeds 16 MB input limit")
    with Image.open(input_path,formats=["PNG"]) as im:
        if getattr(im,"n_frames",1)!=1 or im.width*im.height>2_100_000:raise ValueError("only bounded static PNG supported")
        w,h=im.size
        data,count=rgba(im.convert("RGBA").tobytes(),w,h,**options)
    with tempfile.TemporaryDirectory(dir=output_path.parent) as td:
        dst=Path(td)/"result.png"
        Image.frombytes("RGBA",(w,h),data).save(dst)
        with Image.open(dst,formats=["PNG"]) as result:
            if result.tobytes()!=data:raise ValueError("PNG roundtrip failed")
        os.link(dst,output_path)
    return {"changed_pixels":count,"width":w,"height":h,"alpha_preserved":True}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--from-color",required=True);p.add_argument("--to-color",required=True)
    p.add_argument("--region",nargs=4,type=int);p.add_argument("--tolerance",type=int,default=45)
    a=p.parse_args()
    try:
        print(json.dumps(png(a.input,a.output,rgb_from=a.from_color,rgb_to=a.to_color,region=a.region,tolerance=a.tolerance)))
    except (ValueError,OSError) as e:p.exit(2,f"White Rose color: {e}\n")

if __name__=="__main__":main()

