"""Native drawing exercises derived from Living Pen's gesture, squash and painting concepts.
Independent implementation; no old runtime or book assets required.
"""
import math
import hashlib
import base64
import io

def number(v, name, lo, hi):
    if type(v) not in (int,float) or not math.isfinite(v) or not lo <= v <= hi:
        raise ValueError(f"{name} must be finite in [{lo}, {hi}]")
    return float(v)

def integer(v,name,lo,hi):
    if type(v) is not int or not lo <= v <= hi:
        raise ValueError(f"{name} must be an integer in [{lo}, {hi}]")
    return v

def pair(v,name):
    if not isinstance(v,(list,tuple)) or len(v)!=2:
        raise ValueError(name+" must have two coordinates")
    return [number(x,name,-1e6,1e6) for x in v]

def svg(w,h,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'+body+'</svg>'

def gesture(payload):
    """Build a C or S action line and measure discrete signed curvature."""
    kind=payload.get("kind","S")
    if kind not in ("C","S"): raise ValueError("kind must be C or S")
    w=integer(payload.get("width",480),"width",64,2048)
    h=integer(payload.get("height",480),"height",64,2048)
    n=integer(payload.get("samples",61),"samples",9,401)
    bend=number(payload.get("bend",0.22),"bend",0.02,0.45)
    points=[]
    for i in range(n):
        t=i/(n-1)
        x=w*(0.5+bend*(math.sin(math.pi*t) if kind=="C" else math.sin(2*math.pi*t)))
        y=h*(0.08+0.84*t)
        points.append([round(x,6),round(y,6)])
    turns=[]
    length=0
    for a,b in zip(points,points[1:]):
        length+=math.dist(a,b)
    for a,b,c in zip(points,points[1:],points[2:]):
        u=(b[0]-a[0],b[1]-a[1]); v=(c[0]-b[0],c[1]-b[1])
        turns.append(math.atan2(u[0]*v[1]-u[1]*v[0],u[0]*v[0]+u[1]*v[1]))
    signs=[1 if x>0 else -1 for x in turns if abs(x)>1e-6]
    changes=sum(a!=b for a,b in zip(signs,signs[1:]))
    poly=" ".join(f"{x:.6f},{y:.6f}" for x,y in points)
    return {"kind":kind,"points":points,"length":length,"curvature_sign_changes":changes,
            "matches_requested_curve":changes==(1 if kind=="S" else 0),
            "max_turn_degrees":max(map(abs,turns))*180/math.pi,
            "svg":svg(w,h,f'<rect width="{w}" height="{h}" fill="#faf7ef"/><polyline points="{poly}" fill="none" stroke="#244966" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')}

def squash(payload):
    """Animate an ellipse and attached feature coordinates with conserved 2D area."""
    a=number(payload.get("radius_x",60),"radius_x",1,200)
    b=number(payload.get("radius_y",60),"radius_y",1,200)
    frames=integer(payload.get("frames",25),"frames",3,241)
    peak=number(payload.get("peak_stretch",1.5),"peak_stretch",0.35,2.5)
    features=payload.get("features",{"left_eye":[-20,-10],"right_eye":[20,-10],"mouth":[0,20]})
    if not isinstance(features,dict) or len(features)>100: raise ValueError("invalid features")
    points={k:pair(v,"feature") for k,v in features.items()}
    if any((x/a)**2+(y/b)**2>1+1e-9 for x,y in points.values()):
        raise ValueError("features must be inside the undeformed ellipse")
    seq=[]
    for i in range(frames):
        phase=math.sin(math.pi*i/(frames-1))**2
        sy=math.exp(math.log(peak)*phase); sx=1/sy
        rx=a*sx; ry=b*sy
        f={k:[x*sx,y*sy] for k,(x,y) in points.items()}
        seq.append({"index":i,"radii":[rx,ry],"features":f,"area":math.pi*rx*ry})
    return {"frames":seq,"original_area":math.pi*a*b,
            "max_area_relative_error":max(abs(z["area"]/(math.pi*a*b)-1) for z in seq),
            "dimension":"2D area, not 3D volume"}

def sphere(payload):
    """Render a value-first Lambertian sphere as an original RGB PNG."""
    from PIL import Image
    size=integer(payload.get("size",192),"size",32,512)
    ambient=number(payload.get("ambient",0.18),"ambient",0,0.9)
    rgb=payload.get("rgb",[75,143,207])
    light=payload.get("light",[-0.6,-0.6,0.8])
    if not isinstance(rgb,list) or len(rgb)!=3 or not isinstance(light,list) or len(light)!=3:
        raise ValueError("rgb and light require three components")
    rgb=[integer(x,"rgb",0,255) for x in rgb]
    light=[number(x,"light",-10,10) for x in light]
    norm=math.sqrt(sum(x*x for x in light))
    if norm<1e-9: raise ValueError("light must be nonzero")
    lx,ly,lz=(v/norm for v in light)
    radius=(size-4)/2; center=(size-1)/2
    image=Image.new("RGB",(size,size),(238,235,227))
    px=image.load(); vals=[]; mask=0
    for y in range(size):
        for x in range(size):
            nx=(x-center)/radius; ny=(y-center)/radius
            r2=nx*nx+ny*ny
            if r2>1: continue
            nz=math.sqrt(max(0,1-r2))
            value=ambient+(1-ambient)*max(0,nx*lx+ny*ly+nz*lz)
            vals.append(value); mask+=1
            px[x,y]=tuple(round(c*value) for c in rgb)
    out=io.BytesIO(); image.save(out,format="PNG")
    data=out.getvalue()
    return {"width":size,"height":size,"lit_pixels":mask,"min_value":min(vals),"max_value":max(vals),
            "value_span":max(vals)-min(vals),"png_sha256":hashlib.sha256(data).hexdigest(),
            "png_base64":base64.b64encode(data).decode("ascii"),
            "method":"value-first diffuse sphere; no cast shadow or specular"}

HANDLERS={"visual.action_line":gesture,"motion.area_preserving_squash":squash,"visual.value_sphere":sphere}
INFO={
"visual.action_line":("رسم خط حركة C أو S وقياس تغيرات الانحناء وإخراج SVG","kind?, width?, height?, samples?, bend?"),
"motion.area_preserving_squash":("تحريك الانضغاط والاستطالة مع حفظ مساحة الشكل ثنائي الأبعاد وتثبيت نسب ملامحه","radius_x?, radius_y?, frames?, peak_stretch?, features?"),
"visual.value_sphere":("رسم كرة ضوئية بقيم الظل والإضاءة قبل اللون وإخراج PNG أصلي","size?, rgb?, light?, ambient?"),
}
