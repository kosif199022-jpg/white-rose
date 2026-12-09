"""Seeded looping petal silhouettes for an authored drawing scene."""
from math import cos,sin,tau
import random
import re

from .production import integer
from .visual import _number

# A curved, notched petal, with a lighter edge on one side.
_SHAPE=((-1,0),(-.58,-.29),(.11,-.39),(.83,-.31),(1,-.12),
        (.69,.01),(.98,.25),(.65,.38),(-.37,.33))
_RIM=((-1,0),(-.55,-.25),(.10,-.36),(.83,-.3),(1,-.12),(.28,-.16),(-.24,-.14))


def prepare(spec,w,h,frames):
    if not isinstance(spec,dict) or set(spec)!={"count","seed","period_frames","palette","drift"}:
        raise ValueError("drifting_petals needs count, seed, period_frames, palette and drift")
    palette=spec["palette"]
    if (not isinstance(palette,list) or not 1<=len(palette)<=5
            or any(not isinstance(s,str) or not re.fullmatch(r"#[0-9a-fA-F]{6}",s) for s in palette)):
        raise ValueError("drifting_petals palette must have 1–5 #RRGGBB colors")
    try:
        count=integer(spec["count"],1,36)
        seed=integer(spec["seed"],0,2**31-1)
        cycle=integer(spec["period_frames"],12,frames)
        drift=_number(spec["drift"],0,.25)
    except ValueError as exc:
        raise ValueError(f"drifting_petals: {exc}") from exc
    try:
        from PIL import Image,ImageColor,ImageDraw
    except ImportError as exc:
        raise ValueError("drifting_petals requires Pillow") from exc
    colors=[ImageColor.getrgb(s) for s in palette]
    rng=random.Random(seed)
    petals=[]
    for i in range(count):
        depth=rng.uniform(.45,1)
        size=max(2,min(20,depth*rng.uniform(.022,.047)*min(w,h)))
        petals.append((depth,size,rng.uniform(.06,.94)*w,rng.random(),rng.random()*tau,
                       rng.random()*tau,rng.choice((-2,-1,1,2)),1 if i%5 else 2,rng.choice(colors)))
    petals.sort()
    return (Image,ImageDraw,petals),{"count":count,"seed":seed,"period_frames":cycle,
                                   "drift":drift,"palette":[s.lower() for s in palette],"loop":"effect_only"}


def apply(pixels,w,h,frame,prepared):
    (image,draw,petals),proof=prepared
    phase=(frame%proof["period_frames"])/proof["period_frames"]
    layer=image.frombytes("RGB",(w,h),bytes(pixels))
    painter=draw.Draw(layer,"RGBA")
    for depth,size,x0,y0,sway,angle0,rolls,trips,color in petals:
        pad=2*size+2
        y=((y0+phase*trips)%1)*(h+2*pad)-pad
        x=x0+proof["drift"]*depth*w*sin(tau*phase+sway)
        angle=angle0+tau*rolls*phase
        tilt=.31+.69*abs(cos(2*tau*phase+sway))
        ca,sa=cos(angle),sin(angle)
        def points(shape):
            return [(x+size*(u*ca-v*sa*tilt),y+size*(u*sa+v*ca*tilt)) for u,v in shape]
        painter.polygon(points(_SHAPE),fill=(*color,round(65+166*depth)))
        rim=tuple(round(z+(255-z)*.37) for z in color)
        painter.polygon(points(_RIM),fill=(*rim,round(42+133*depth)))
    return layer.tobytes()
