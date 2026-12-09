"""Circular frame-space reveal or close for locally drawn scenes."""
from math import hypot
import re

from .production import integer
from .visual import _number


def prepare(spec,w,h,frames):
    keys={"mode","center","start_frame","end_frame","matte","feather_px"}
    if not isinstance(spec,dict) or set(spec)!=keys:
        raise ValueError("iris_aperture requires mode, center, frame bounds, matte and feather_px")
    mode,center,matte=(spec[k] for k in ("mode","center","matte"))
    if mode not in ("open","close") or not isinstance(center,list) or len(center)!=2:
        raise ValueError("iris_aperture needs open or close and a two-coordinate center")
    if not isinstance(matte,str) or not re.fullmatch(r"#[0-9a-fA-F]{6}",matte):
        raise ValueError("iris_aperture matte must be #RRGGBB")
    try:
        x,y=(_number(v,0,1) for v in center)
        start=integer(spec["start_frame"],0,frames-2)
        end=integer(spec["end_frame"],start+1,frames-1)
        feather=integer(spec["feather_px"],0,16)
    except ValueError as exc:
        raise ValueError(f"iris_aperture: {exc}") from exc
    try:
        from PIL import Image, ImageDraw, ImageFilter
    except ImportError as exc:
        raise ValueError("iris_aperture requires Pillow") from exc
    cx,cy=x*w,y*h
    max_radius=hypot(max(cx,w-cx),max(cy,h-cy))+3*feather+1
    plate=Image.new("RGB",(w,h),matte)
    proof={"mode":mode,"center":[x,y],"start_frame":start,"end_frame":end,
           "matte":matte.lower(),"feather_px":feather,"stage":"after_drawing_effects"}
    return (Image,ImageDraw,ImageFilter,plate,plate.tobytes(),cx,cy,max_radius),proof


def apply(pixels,w,h,frame,prepared):
    (image,draw,filters,plate,matte,cx,cy,max_radius),proof=prepared
    a,b=proof["start_frame"],proof["end_frame"]
    t=min(1,max(0,(frame-a)/(b-a)))
    if proof["mode"]=="close":
        t=1-t
    if t<=0:
        return matte
    if t>=1:
        return pixels
    radius=max_radius*t*t*(3-2*t)
    mask=image.new("L",(2*w,2*h))
    draw.Draw(mask).ellipse((2*(cx-radius),2*(cy-radius),2*(cx+radius),2*(cy+radius)),fill=255)
    mask=mask.resize((w,h),resample=image.Resampling.BOX)
    feather=proof["feather_px"]
    if feather:
        mask=mask.filter(filters.GaussianBlur(feather))
    src=image.frombytes("RGB",(w,h),bytes(pixels))
    return image.composite(src,plate,mask).tobytes()
