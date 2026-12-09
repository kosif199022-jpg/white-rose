"""Original raster and geometry tools. No dependencies outside the core."""
import base64
import hashlib
import math
import random
import struct
import zlib
from . import drawing_palette
from . import production as p
from .stroke_schedule import schedule
from .render_tools import PNG, _chunk, _rgb

PRESETS = {
    "ink": (0.82, 0.92, 0.0),
    "chalk": (0.50, 0.72, 0.42),
    "wash": (0.15, 0.44, 0.20),
}

def _point(x, extent=8192):
    if not isinstance(x,list) or len(x)!=2:
        raise ValueError("point must have two coordinates")
    return [float(p.num(v,-extent,extent)) for v in x]

def ink_schema(data, *, report=None, palette_overrides=None, palette_report=None):
    w=p.integer(data.get("width"),16,1024)
    h=p.integer(data.get("height"),16,1024)
    seed=p.integer(data.get("seed",0),0,2**32-1)
    background=_rgb(data.get("background","#f6eee0"))
    grain=p.num(data.get("paper_grain",0.04),0,0.25)
    fiber=data.get("paper_fiber","none")
    if fiber not in ("none","horizontal","vertical"):
        raise ValueError("unknown paper fiber")
    rows=p.seq(data.get("strokes"),0,100)
    palette = drawing_palette.read_palette(data.get("drawing_palette", {}))
    if palette_overrides is not None:
        palette.update(drawing_palette.read_palette(palette_overrides))
    strokes=[]
    for s in rows:
        if not isinstance(s,dict): raise ValueError("stroke must be an object")
        brush=s.get("brush","ink")
        if not isinstance(brush,str) or brush not in PRESETS: raise ValueError("unknown brush")
        color=_rgb(drawing_palette.stroke_color(s, palette, palette_report))
        points=[]
        for v in p.seq(s.get("points"),1,180):
            if not isinstance(v,list) or len(v) not in (2,3): raise ValueError("point needs x, y and optional pressure")
            pts=_point(v[:2],2048)
            pressure=p.num(v[2] if len(v)==3 else 1,0,1)
            points.append((*pts,float(pressure)))
        s_start=p.num(s.get("start",0),0,1)
        s_end=p.num(s.get("end",s_start),s_start,1)
        strokes.append((brush,color,p.num(s.get("radius",4),0.5,72),
                        p.num(s.get("opacity",1),0,1),points,s_start,s_end))
    if "stroke_schedule" in data:
        result=schedule(rows,strokes,data["stroke_schedule"])
        for row in result["timeline"]:
            i=row["index"]
            strokes[i]=(*strokes[i][:-2],row["start"],row["end"])
        if report is not None:
            report.update(result)
    return w,h,seed,background,grain,fiber,strokes

def stroke_timing(data):
    result={}
    ink_schema(data if "stroke_schedule" in data else {**data,"stroke_schedule":{}},report=result)
    return result

def _hash(x,y,seed):
    n=(x*374761393+y*668265263+seed*2246822519)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff
    return ((n^(n>>16))&255)/255

def paper(schema):
    w,h,seed,bg,grain,fiber,_=schema
    pixels=bytearray(bg*(w*h))
    if grain:
        for y in range(h):
            for x in range(w):
                value=_hash(x,y,seed)
                if fiber!="none":
                    u,v=(x,y) if fiber=="horizontal" else (y,x)
                    q,r=divmod(u,13)
                    f=(_hash(q,v,seed+91)*(13-r)+_hash(q+1,v,seed+91)*r)/13
                    value=.42*value+.58*f
                shade=round((value-0.5)*255*grain)
                idx=(y*w+x)*3
                for i,v in enumerate(bg):
                    pixels[idx+i]=max(0,min(255,v+shade))
    return bytes(pixels)

def paint(schema,progress=1,background=None):
    w,h,seed,_,_,_,strokes=schema
    pixels=bytearray(paper(schema) if background is None else background)
    budget=0
    for brush,col,r,opacity,points,start,end in strokes:
        if progress<start or opacity==0: continue
        done=1 if progress>=end else (progress-start)/(end-start)
        hardness, flow, grit=PRESETS[brush]
        lengths=[math.dist(a[:2], b[:2]) for a,b in zip(points,points[1:])]
        keep=sum(lengths)*done
        mask=bytearray(w*h)
        segments=list(zip(points,points[1:],lengths)) or [(points[0],points[0],0)]
        for a,b,distance in segments:
            span=min(distance,keep)
            n=max(1,math.ceil(span/max(0.7,r*0.28)))
            per=span/distance if distance else 0
            budget+=(n+1)*(2*math.ceil(r)+3)**2
            if budget>8_500_000: raise ValueError("painting budget exceeded; reduce radii or simplify paths")
            for k in range(n+1):
                t=k/n*per
                cx,cy,pressure=(a[i]+(b[i]-a[i])*t for i in range(3))
                if pressure<=0: continue
                radius=r*(0.16+0.84*pressure)
                cover=opacity*flow*(0.20+0.80*pressure)
                lo=max(0,math.floor(cx-radius));hi=min(w-1,math.ceil(cx+radius))
                for y in range(max(0,math.floor(cy-radius)),min(h-1,math.ceil(cy+radius))+1):
                    for x in range(lo,hi+1):
                        d=math.hypot(x+0.5-cx,y+0.5-cy)/radius
                        if d>=1: continue
                        edge=min(1,(1-d)/(1-hardness))
                        if grit: edge*=1-grit*_hash(x,y,seed+17)
                        i=y*w+x;alpha=round(255*edge*cover)
                        if alpha>mask[i]: mask[i]=alpha
            keep-=span
            if keep<=1e-9 and done<1: break
        for i,alpha in enumerate(mask):
            if alpha:
                off=i*3
                for j,v in enumerate(col):
                    pixels[off+j]=(v*alpha+pixels[off+j]*(255-alpha)+127)//255
    return bytes(pixels)

def paint_png(d):
    sc=ink_schema(d)
    w,h=sc[:2]
    pixels=paint(sc,p.num(d.get("progress",1),0,1))
    scan=b"".join(b"\0"+pixels[y*w*3:(y+1)*w*3] for y in range(h))
    raw=(PNG+_chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+
         _chunk(b"IDAT",zlib.compress(scan,6))+_chunk(b"IEND",b""))
    return {"width":w,"height":h,"png_base64":base64.b64encode(raw).decode(),
            "sha256":hashlib.sha256(raw).hexdigest(),"brushes_used":sorted({r[0] for r in sc[-1]})}

def ik(d):
    x,y=_point(d.get("root"))
    gx,gy=_point(d.get("target"))
    a=p.num(d.get("length_a"),0.01,5000);b=p.num(d.get("length_b"),0.01,5000)
    side=p.integer(d.get("bend",1),-1,1)
    if not side: raise ValueError("bend must be -1 or 1")
    raw=math.hypot(gx-x,gy-y); aim=math.atan2(gy-y,gx-x)
    clamped=min(a+b,max(abs(a-b),raw))
    if clamped<1e-10:
        angle=aim+side*math.pi/2
    else:
        angle=aim+side*math.acos(max(-1,min(1,(a*a+clamped*clamped-b*b)/(2*a*clamped))))
    return {"joint":[x+a*math.cos(angle),y+a*math.sin(angle)],
            "tip":[x+clamped*math.cos(aim),y+clamped*math.sin(aim)],
            "reached":math.isclose(raw,clamped,abs_tol=1e-9),"target_error":abs(raw-clamped)}

def bezier(d):
    coords=[_point(x) for x in p.seq(d.get("points"),4,4)]
    count=p.integer(d.get("samples",32),2,256);res=[]
    for i in range(count):
        t=i/(count-1);u=1-t
        w=[u*u*u,3*u*u*t,3*u*t*t,t*t*t]
        res.append([round(sum(wi*c[j] for wi,c in zip(w,coords)),8) for j in (0,1)])
    return {"points":res,"approx_length":sum(math.dist(a,b) for a,b in zip(res,res[1:]))}

def rain(d):
    seed=p.integer(d.get("seed",0),0,2**32-1)
    count=p.integer(d.get("count",25),1,200)
    fps=p.integer(d.get("fps",24),1,60)
    frames=p.integer(d.get("frames",24),1,240)
    if count*frames>10000: raise ValueError("particle output exceeds budget")
    wind=p.num(d.get("wind",0.2),-2,2)
    rng=random.Random(seed)
    drops=[(rng.random(),rng.random(),rng.uniform(0.4,1.1),rng.uniform(0.02,0.08)) for _ in range(count)]
    out=[]
    for i in range(frames):
        ts=i/fps;items=[]
        for x,y,v,ln in drops:
            px=(x+wind*ts)%1;py=(y+v*ts)%1
            items.append([round(k,6) for k in (px,py,px-ln*wind/v,py-ln)])
        out.append(items)
    return {"frames":out,"fps":fps,"space":"normalized x1,y1,x2,y2; clip tails to frame"}

HANDLERS={"visual.stroke_schedule":stroke_timing,"visual.pressure_png":paint_png,"rig.two_bone":ik,
          "visual.bezier":bezier,"fx.rain_paths":rain}
INFO={"visual.stroke_schedule":("رتّب مراحل الرسم ووقت ظهور الضربات من غير تغيير ترتيب الطبقات","width, height, strokes[], stroke_schedule?"),
      "visual.pressure_png":("فرش ضغط وحبر وطباشير وغسلة شفافة على ورق محبّب","width, height, strokes[], progress?, seed?"),
      "rig.two_bone":("حل ذراع أو رجل بمفصلين وهدف قابل للوصول","root, target, length_a, length_b, bend?"),
      "visual.bezier":("تحويل منحنى رباعي النقاط إلى مسار رسم","points[4], samples?"),
      "fx.rain_paths":("مسارات قطرات مطر حتمية مع رياح وإطارات","seed?, count?, frames?, fps?, wind?")}
