"""Project a bundled OpenSCAD medallion, validate contours and stage its cuts."""
import hashlib
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

from . import native_vector
from .local_edit import run_tool

NS = native_vector.NS
NUMBER = native_vector.NUM
PAIR = rf"({NUMBER}),({NUMBER})"
DOCTYPE = '<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">'
TEMPLATE = Path(__file__).resolve().parent/"workers"/"rosette.scad"


def _stages(spec, frames):
    if not isinstance(spec,dict) or set(spec)!={"metal","background","stages"}:
        raise ValueError("CAD needs metal, background and stages")
    for key in ("metal","background"):
        if not isinstance(spec[key],str) or not re.fullmatch(r"#[0-9a-fA-F]{6}",spec[key]):
            raise ValueError("CAD colors must be six-digit hex")
    if spec["metal"].lower()==spec["background"].lower():
        raise ValueError("CAD metal and background colors must differ")
    rows=spec["stages"]
    if not isinstance(rows,list) or not 2<=len(rows)<=min(frames,5):
        raise ValueError("CAD needs two to five stages")
    plan=[]
    for row in rows:
        if not isinstance(row,dict) or set(row)!={"frame","petals"}:
            raise ValueError("CAD stage needs frame and petals")
        frame,petals=row["frame"],row["petals"]
        if (type(frame) is not int or not 0<=frame<frames or (not plan and frame!=0) or
                (plan and frame<=plan[-1][0]) or type(petals) is not int or
                (petals!=0 and not 4<=petals<=14) or (plan and petals==plan[-1][1])):
            raise ValueError("CAD stage frames must increase from zero and cut counts must change")
        plan.append((frame,petals))
    return plan


def _read_projection(path,expected):
    with path.open("rb") as src:
        raw=src.read(50_001)
    if len(raw)>50_000:
        raise ValueError("CAD projection exceeds the bounded SVG format")
    text=raw.decode("ascii")
    text=re.sub(r"^<\?xml [^?]{1,120}\?>\s*","",text,count=1)
    if text.startswith(DOCTYPE):
        text=text[len(DOCTYPE):].lstrip()
    if any(token in text for token in ("<!", "<?", "&")):
        raise ValueError("CAD projection includes unsupported XML")
    try:
        svg=ET.fromstring(text)
    except ET.ParseError as e:
        raise ValueError("CAD projection is not well-formed") from e
    if (svg.tag!=f"{{{NS}}}svg" or set(svg.attrib)-{"width","height","viewBox","version"} or
            len(svg)!=2 or svg[0].tag!=f"{{{NS}}}title" or len(svg[0]) or
            svg[1].tag!=f"{{{NS}}}path" or len(svg[1]) or
            set(svg[1].attrib)-{"d","stroke","fill","stroke-width","fill-rule"}):
        raise ValueError("CAD projection lacks a single flat contour path")
    d=svg[1].get("d","")
    parts=d.strip().split("z")
    if parts[-1].strip() or len(parts)-1!=expected:
        raise ValueError("CAD projection has unexpected contour count")
    contours=[]
    n=0
    for part in parts[:-1]:
        m=re.fullmatch(rf"\s*M\s+({PAIR})((?:\s+L\s+{PAIR}){{2,180}})\s*",part)
        if not m:
            raise ValueError("CAD projection uses unsupported path geometry")
        points=[(float(x),float(y)) for x,y in re.findall(PAIR,part)]
        if not all(-31<=x<=31 and -31<=y<=31 for x,y in points):
            raise ValueError("CAD projection has out-of-bounds geometry")
        n+=len(points)
        contours.append("M "+" L ".join(f"{x:.7g},{y:.7g}" for x,y in points)+" z")
    if n>400:
        raise ValueError("CAD projection exceeds the point budget")
    return " ".join(contours),n,hashlib.sha256(raw).hexdigest()


def render(spec,dest,*,width,height,frames,fps,ff):
    plan=_stages(spec,frames)
    if width*height*len(plan)>12_000_000:
        raise ValueError("CAD stages exceed the raster budget")
    exe=shutil.which("openscad")
    if not exe:
        raise ValueError("CAD needs local OpenSCAD")
    with tempfile.TemporaryDirectory(prefix="cad-",dir=Path(dest).parent) as temp:
        folder=Path(temp)
        version=subprocess.check_output([exe,"--version"],cwd=temp,stderr=subprocess.STDOUT,
                                          stdin=subprocess.DEVNULL,timeout=8).decode("ascii").strip()
        if not re.fullmatch(r"OpenSCAD version [0-9.]+",version):
            raise ValueError("CAD could not identify OpenSCAD")
        source=folder/"rosette.scad"
        shutil.copyfile(TEMPLATE,source)
        # Enlarge only the long axis of the canvas, keeping a circular center.
        x=40*max(1,width/height)
        y=40*max(1,height/width)
        docs=ET.Element("svg",{"xmlns":NS,"viewBox":f"{-x:.8g} {-y:.8g} {2*x:.8g} {2*y:.8g}"})
        records=[]
        for idx,(f,petals) in enumerate(plan):
            output=folder/f"projection{idx}.svg"
            run_tool(exe,["-o",str(output),"-D",f"petals={petals}",str(source)],cwd=temp,timeout=20)
            holes=petals+1 if petals else 0
            d,n,sha=_read_projection(output,holes+1)
            group=ET.SubElement(docs,"g")
            ET.SubElement(group,"rect",{"x":f"{-x:.8g}","y":f"{-y:.8g}","width":f"{2*x:.8g}",
                                      "height":f"{2*y:.8g}","fill":spec["background"]})
            for radius,stroke in [(32.2,"0.55"),(35.8,"0.20")]:
                ET.SubElement(group,"circle",{"cx":"0","cy":"0","r":str(radius),"fill":"none",
                                            "stroke":spec["metal"],"stroke-width":stroke})
            ET.SubElement(group,"path",{"d":d,"fill":spec["metal"],"fill-rule":"evenodd"})
            records.append({"frame":f,"petals":petals,"holes":holes,"points":n,"projection_sha256":sha})
        layered=folder/"staged.svg"
        layered.write_bytes(ET.tostring(docs,encoding="utf-8"))
        proof=native_vector.render(layered,dest,width=width,height=height,frames=frames,fps=fps,ff=ff,
                                   stages=[{"frame":f,"visible_layers":i+1} for i,(f,_) in enumerate(plan)])
        model_sha=hashlib.sha256(source.read_bytes()).hexdigest()
    return {"runtime":version,"model_sha256":model_sha,"stages":records,"vector":proof}
