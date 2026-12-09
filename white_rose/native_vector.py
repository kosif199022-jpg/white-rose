"""Render a self-contained geometric SVG through local Inkscape."""
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import tempfile
import xml.etree.ElementTree as ET

from .local_edit import run_tool

NS = "http://www.w3.org/2000/svg"
NUM = r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]{1,3})?"
ATTR = {
    "g": set(), "rect": {"x","y","width","height","rx","ry"},
    "circle": {"cx","cy","r"}, "ellipse": {"cx","cy","rx","ry"},
    "line": {"x1","y1","x2","y2"}, "polygon": {"points"},
    "polyline": {"points"}, "path": {"d"},
}
PAINT = {"fill","stroke","stroke-width","stroke-linecap","stroke-linejoin",
         "opacity","fill-opacity","stroke-opacity","fill-rule","transform"}


def _fail(message):
    raise ValueError(f"vector SVG {message}")


def _numbers(value, *, path=False):
    pattern = NUM + (r"|[MmLlHhVvCcSsQqTtAaZz]" if path else "")
    values=[]
    end=0
    for match in re.finditer(pattern,value):
        if value[end:match.start()].strip(" ,\t\r\n"):
            _fail("has invalid numeric geometry")
        token=match[0]
        if not path or token[0] in "+-.0123456789":
            x=float(token)
            if not math.isfinite(x) or abs(x)>10000:
                _fail("geometry exceeds coordinate bounds")
            values.append(x)
        end=match.end()
    if value[end:].strip(" ,\t\r\n") or not values or len(values)>1000:
        _fail("has missing or excessive geometry")
    return values


def _attr(key, value):
    if key in ("fill","stroke"):
        if not re.fullmatch(r"none|#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?",value):
            _fail("paint must be none or a hex color")
    elif key in ("stroke-linecap","stroke-linejoin","fill-rule"):
        options={"stroke-linecap":("butt","round","square"),
                 "stroke-linejoin":("miter","round","bevel"),
                 "fill-rule":("nonzero","evenodd")}
        if value not in options[key]:
            _fail("has unsupported stroke/fill settings")
    elif key=="transform":
        m=re.fullmatch(r"(translate|scale|rotate)\(([^()]*)\)",value)
        if m is None:
            _fail("allows one translate, scale or rotate transform per element")
        v=_numbers(m[2]); kind=m[1]
        if (len(v) not in ((1,3) if kind=="rotate" else (1,2))
                or (kind=="scale" and any(not .01<=abs(x)<=10 for x in v))):
            _fail("has invalid transform")
    elif key in ("d","points"):
        if key=="d" and not value.lstrip().startswith(("M","m")):
            _fail("path must begin with a move command")
        r=_numbers(value,path=key=="d")
        if key=="points" and (len(r)<4 or len(r)%2):
            _fail("point lists need coordinate pairs")
    else:
        if not re.fullmatch(NUM,value):
            _fail("needs unitless numeric attributes")
        n=_numbers(value)[0]
        if key.endswith("opacity") and not 0<=n<=1:
            _fail("opacity must lie in 0–1")
        if key in ("width","height","r","rx","ry","stroke-width") and n<0:
            _fail("width, height and radii cannot be negative")


def canonicalize(source,width,height):
    with Path(source).open("rb") as f:
        raw=f.read(131073)
    if len(raw)>131072:
        _fail("exceeds 128 KiB")
    try:
        text=raw.decode("utf-8-sig")
        text=re.sub(r"^\s*<\?xml\s+[^?]*\?>","",text,count=1)
        if "<!" in text or "<?" in text or "&" in text:
            _fail("does not permit declarations, entities or directives")
        parsed=ET.fromstring(text)
    except (UnicodeError,ET.ParseError) as exc:
        raise ValueError("vector SVG needs well-formed UTF-8 XML") from exc
    if parsed.tag!=f"{{{NS}}}svg" or set(parsed.attrib)-{"viewBox","width","height"} or "viewBox" not in parsed.attrib:
        _fail("needs a namespaced svg root and numeric viewBox")
    vb=_numbers(parsed.attrib["viewBox"])
    if len(vb)!=4 or min(vb[2:])<1:
        _fail("viewBox needs four numbers and positive dimensions")
    for key in ("width","height"):
        if key in parsed.attrib:
            _attr(key,parsed.attrib[key])
    rebuilt=ET.Element("svg",{"xmlns":NS,"width":str(width),"height":str(height),
        "viewBox":" ".join(f"{n:.10g}" for n in vb),"preserveAspectRatio":"xMidYMid meet"})
    count=total=0
    def walk(src,dst,depth):
        nonlocal count,total
        if src.text and src.text.strip():
            _fail("does not allow text nodes")
        for node in src:
            total+=1
            tag=node.tag.removeprefix(f"{{{NS}}}")
            if (total>350 or depth>7 or tag not in ATTR or node.tag!=f"{{{NS}}}{tag}"
                    or set(node.attrib)-ATTR[tag]-PAINT or (node.tail and node.tail.strip())
                    or (tag!="g" and len(node))):
                _fail("contains unsupported elements, attributes or nesting")
            for k,v in node.attrib.items():
                _attr(k,v)
            count+=tag!="g"
            child=ET.SubElement(dst,tag,node.attrib)
            walk(node,child,depth+1)
    walk(parsed,rebuilt,0)
    if not count:
        _fail("has no geometric shapes")
    return ET.tostring(rebuilt,encoding="utf-8"),count,hashlib.sha256(raw).hexdigest()


def render(source,dest,*,width,height,frames,fps,ff):
    safe,count,source_sha=canonicalize(source,width,height)
    exe,fp=(shutil.which(x) for x in ("inkscape","ffprobe"))
    if not exe or not fp:
        raise ValueError("vector render needs local Inkscape and ffprobe")
    version=run_tool(exe,["--version"],stdout=True,timeout=8).decode().strip()
    if not version.startswith("Inkscape "):
        raise ValueError("unexpected vector renderer")
    with tempfile.TemporaryDirectory(prefix="vector-",dir=Path(dest).parent) as folder:
        work=Path(folder)
        svg,png=work/"art.svg",work/"art.png"
        svg.write_bytes(safe)
        run_tool(exe,[str(svg),"--export-area-page","--export-type=png",
                      f"--export-filename={png}","--export-background=#101827",
                      "--export-background-opacity=1"],timeout=30)
        probe=run_tool(fp,["-v","error","-protocol_whitelist","file","-f","png_pipe",
                           "-show_entries","stream=codec_name,width,height","-of","json",str(png)],
                       stdout=True,timeout=8)
        stream=json.loads(probe)["streams"][0]
        if (stream.get("codec_name"),stream.get("width"),stream.get("height"))!=("png",width,height):
            raise ValueError("Inkscape output does not match the vector canvas")
        png_sha=hashlib.sha256(png.read_bytes()).hexdigest()
        run_tool(ff,["-v","error","-nostdin","-loop","1","-framerate",str(fps),"-i",str(png),
                    "-frames:v",str(frames),"-an","-c:v","libx264","-threads","2","-pix_fmt","yuv420p",
                    "-crf","18","-movflags","+faststart",str(dest)],timeout=45)
    return {"renderer":version,"width":width,"height":height,"frames":frames,
            "shape_count":count,"source_sha256":source_sha,"raster_png_sha256":png_sha}
