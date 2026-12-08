"""Export precomposited OpenRaster packages and split timed stroke paths."""
import base64
import hashlib
import io
import math
from itertools import pairwise
from xml.etree.ElementTree import Element, SubElement, tostring
import zipfile
from . import production as p, render_tools

def ora(d):
    width=p.integer(d.get("width"),1,512)
    height=p.integer(d.get("height"),1,512)
    rows=p.seq(d.get("layers"),1,16)
    merged=d.get("merged_png_base64")
    if sum(len(s) if isinstance(s,str) else 0 for s in
           [merged,*(r.get("png_base64") for r in rows)])>1_100_000:
        raise ValueError("layer data exceeds budget")
    xml=Element("image",{"w":str(width),"h":str(height),"version":"0.0.3"})
    stack=SubElement(xml,"stack")
    buff=io.BytesIO()
    def validate(s, w, h):
        info=render_tools.png_integrity({"png_base64":s})
        if info["width"]!=w or info["height"]!=h: raise ValueError("layer dimensions mismatch")
        return base64.b64decode(s,validate=True)
    with zipfile.ZipFile(buff,"w") as archive:
        def add(name,data):
            archive.writestr(zipfile.ZipInfo(name),data)
        add("mimetype",b"image/openraster")
        add("mergedimage.png",validate(merged,width,height))
        for i,r in enumerate(rows):
            name=p.label(r["name"],120)
            if any(ord(a)<32 for a in name): raise ValueError("layer name contains a control character")
            w=p.integer(r.get("width",width),1,width)
            h=p.integer(r.get("height",height),1,height)
            x=p.integer(r.get("x",0),0,width-w)
            y=p.integer(r.get("y",0),0,height-h)
            op=p.num(r.get("opacity",1),0,1)
            visible=r.get("visible",True)
            if type(visible) is not bool: raise ValueError("visibility must be a boolean")
            src=f"data/layer{i:02d}.png"
            add(src,validate(r.get("png_base64"),w,h))
            SubElement(stack,"layer",{"name":name,"src":src,"x":str(x),"y":str(y),
                                     "opacity":str(op),"visibility":"visible" if visible else "hidden",
                                     "composite-op":"svg:src-over"})
        add("stack.xml",tostring(xml,encoding="utf-8",xml_declaration=True))
    raw=buff.getvalue()
    return {"format":"ora","layer_count":len(rows),"ora_base64":base64.b64encode(raw).decode(),
            "sha256":hashlib.sha256(raw).hexdigest(),
            "limits":"ordered top-to-bottom; caller supplies flattened preview; no auto compositing"}

def stroke_reveal(d):
    points=[]
    for pt in p.seq(d.get("points"),2,256):
        if not isinstance(pt,list) or len(pt)!=2: raise ValueError("expected [x,y]")
        xy=tuple(p.num(v,-10000,10000) for v in pt)
        if not points or xy!=points[-1]:points.append(xy)
    if len(points)<2: raise ValueError("stroke has zero length")
    frames=p.integer(d.get("frames"),2,500)
    lengths=[math.dist(a,b) for a,b in pairwise(points)]
    total=sum(lengths)
    index=0;prev=0; data=[]
    for k in range(frames):
        remaining=total*k/(frames-1)
        while index<len(lengths)-1 and remaining>prev+lengths[index]:
            prev+=lengths[index];index+=1
        t=max(0,min(1,(remaining-prev)/lengths[index]))
        a,b=points[index:index+2]
        end=[round(x+(y-x)*t,7) for x,y in zip(a,b)]
        data.append({"frame":k,"complete_vertex_index":index,"tip":end})
    return {"points":points,"samples":data,"length":total,"limits":"arc-length reveal samples, not rendered frames"}

HANDLERS={"visual.export_ora":ora,"visual.stroke_reveal":stroke_reveal}
INFO={"visual.export_ora":("تجميع طبقات PNG معلومة وترتيبها في ملف ORA قابل للتحرير",
                           "width, height, merged_png_base64, layers[]"),
      "visual.stroke_reveal":("توقيت رأس الضربة بسرعة ثابتة على طول المسار",
                              "points[], frames")}
