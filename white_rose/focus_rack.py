"""An authored 2D transfer of sharpness between two screen-space regions."""
from math import ceil, floor, hypot


def _pair(v, low, high):
    if (not isinstance(v,list) or len(v)!=2 or any(
            type(x) not in (int,float) or not low<=x<=high for x in v)):
        raise ValueError("focus_rack needs two bounded coordinates")
    return tuple(v)


def _softstep(v):
    v=min(1,max(0,v))
    return v*v*(3-2*v)


def _mask(image,w,h,center,radius):
    cx,cy=center[0]*w,center[1]*h
    rx,ry=radius[0]*w,radius[1]*h
    data=bytearray(w*h)
    for y in range(max(0,floor(cy-ry)),min(h,ceil(cy+ry))):
        for x in range(max(0,floor(cx-rx)),min(w,ceil(cx+rx))):
            d=hypot((x+.5-cx)/rx,(y+.5-cy)/ry)
            data[y*w+x]=round(255*_softstep((1-d)/.32))
    return image.frombytes("L",(w,h),bytes(data))


def prepare(spec,w,h,frames):
    if not isinstance(spec,dict) or set(spec)!={"from","to","radius","start_frame","end_frame","blur_px"}:
        raise ValueError("focus_rack requires from, to, radius, start_frame, end_frame and blur_px")
    a,b=(_pair(spec[k],0,1) for k in ("from","to"))
    r=_pair(spec["radius"],.04,.44)
    start,end=spec["start_frame"],spec["end_frame"]
    blur=spec["blur_px"]
    if type(start) is not int or type(end) is not int or not 0<=start<end<frames:
        raise ValueError("focus_rack frame range is outside the shot")
    if type(blur) not in (int,float) or not 1<=blur<=14:
        raise ValueError("focus_rack blur must be 1–14 pixels")
    if a==b or any(not radius<=v<=1-radius for c in (a,b) for v,radius in zip(c,r)):
        raise ValueError("focus_rack needs distinct focus regions entirely inside the canvas")
    try:
        from PIL import Image,ImageChops,ImageFilter
    except ImportError as exc:
        raise ValueError("focus_rack requires Pillow") from exc
    aa,bb=(_mask(Image,w,h,c,r) for c in (a,b))
    receipt={**spec,"space":"screen_after_camera","mode":"two_region_defocus"}
    return receipt,aa,bb,Image,ImageChops,ImageFilter.GaussianBlur(blur)


def apply(pixels,w,h,frame,prepared):
    opts,a,b,image,chops,blur=prepared
    start,end=opts["start_frame"],opts["end_frame"]
    if frame<=start:
        keep=a
    elif frame>=end:
        keep=b
    else:
        v=_softstep((frame-start)/(end-start))
        keep=chops.lighter(a.point([round(x*(1-v)) for x in range(256)]),
                           b.point([round(x*v) for x in range(256)]))
    sharp=image.frombytes("RGB",(w,h),bytes(pixels))
    return image.composite(sharp,sharp.filter(blur),keep).tobytes()
