"""Bounded native Context Free and Anti-Grain Geometry adapters."""
from hashlib import sha256
from io import BytesIO
import math
from pathlib import Path
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

from PIL import Image

from .description_plan import compile_plan
from .language_workers import _environment

CFDG_NAME = "CFDG"
AGG_NAME = "Anti-Grain Geometry"
CFDG_VERSION = "3.4.2(v37)"
AGG_VERSION = "2.7.0"
CFDG_HASH = "bb1760328a89deb68ae4ab3f6e45bb935f3a0ad9385840c9fc9e556278d0d171"
AGG_SO_HASH = "52a92cb87baacc99b11b38d517fde7437637cfabf6de213cdd5d4f567b2b6915"
AGG_STATIC_HASH = "889cdb02ab169c8cc8f108e57f2ad1a15938172727f11723c53f9b0bad094a93"
LIBDIR = "usr/lib/x86_64-linux-gnu"
SVG = "{http://www.w3.org/2000/svg}"
LINK = "{http://www.w3.org/1999/xlink}href"
SOURCE = """startshape Bloom
shape Bloom {
  loop 8 [r 45] {
    TRIANGLE [x 1.2 s .62 1.2 r -90 h 325 sat .8 b .72]
  }
}
"""
AGG = r'''
#include <iostream>
#include <vector>
#include <agg_basics.h>
#include <agg_rendering_buffer.h>
#include <agg_pixfmt_rgb.h>
#include <agg_renderer_base.h>
#include <agg_renderer_scanline.h>
#include <agg_rasterizer_scanline_aa.h>
#include <agg_scanline_u.h>
#include <agg_path_storage.h>
#include <agg_conv_stroke.h>
int main() {
    constexpr int N=96;
    std::vector<unsigned char> raw(N*N*3);
    agg::rendering_buffer b(raw.data(), N, N, N*3);
    agg::pixfmt_rgb24 fmt(b);
    agg::renderer_base<agg::pixfmt_rgb24> base(fmt);
    agg::rasterizer_scanline_aa<> ras;
    agg::scanline_u8 scan;
    int bg1,bg2,bg3, count;
    if (!(std::cin>>bg1>>bg2>>bg3>>count) || count<1 || count>16) return 1;
    base.clear(agg::rgba8(bg1,bg2,bg3));
    for (int k=0;k<count;k++) {
        int r,g,b,a,w,n;
        if (!(std::cin>>r>>g>>b>>a>>w>>n) || n<2 || n>4096) return 2;
        agg::path_storage line;
        for (int i=0;i<n;i++) {
            int x,y;
            if (!(std::cin>>x>>y)) return 3;
            if (!i) line.move_to(x/1000.0,y/1000.0);
            else line.line_to(x/1000.0,y/1000.0);
        }
        agg::conv_stroke<agg::path_storage> stroke(line);
        stroke.width(w/1000.0);
        stroke.line_cap(agg::round_cap);
        stroke.line_join(agg::round_join);
        ras.add_path(stroke);
        agg::render_scanlines_aa_solid(ras,scan,base,agg::rgba8(r,g,b,a));
        ras.reset();
    }
    std::cout.write(reinterpret_cast<const char*>(raw.data()), raw.size());
}
'''


def _profile(profiles):
    if not sys.platform.startswith("linux") or profiles is None:
        raise FileNotFoundError("trusted Linux wake-vector profile required")
    return Path(profiles).resolve() / "wake-vector"


def _pin(path, expected, maximum):
    if not path.is_file():
        raise FileNotFoundError(path.name + " missing from the isolated profile")
    if path.stat().st_size > maximum or sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(path.name + " does not match the verified Debian runtime")
    return path


def parse_cfdg(data):
    """Check all vertices, colors, angles and radial placement of a fixed rosette."""
    if not 0 < len(data) < 12000:
        raise ValueError("unexpected Context Free SVG size")
    try:
        scene = ET.fromstring(data)
        children = list(scene)
        if scene.tag != SVG+"svg" or scene.get("width") != "128px" or scene.get("height") != "128px":
            raise ValueError("unexpected Context Free canvas")
        if len(children) != 9 or children[0].tag != SVG+"defs" or len(children[0]) != 1:
            raise ValueError("expected exactly eight native petals")
        tile = children[0][0]
        if tile.tag != SVG+"polygon" or tile.get("id") != "TRIANGLE":
            raise ValueError("wrong Context Free primitive")
        unit = [tuple(map(float,p.split(","))) for p in tile.get("points","").split()]
        expected_unit = [(0, math.sqrt(3)/3),(-.5,-math.sqrt(3)/6),(.5,-math.sqrt(3)/6)]
        if len(unit)!=3 or any(len(pt)!=2 or math.dist(pt, e)>0.000002 for pt,e in zip(unit,expected_unit)):
            raise ValueError("wrong native triangle points")
        out=[]
        for i,node in enumerate(children[1:]):
            if node.tag != SVG+"use" or node.get(LINK)!="#TRIANGLE" or node.get("fill")!="#b8257a":
                raise ValueError("unexpected Context Free paint")
            s=node.get("transform","")
            if not (s.startswith("matrix(") and s.endswith(")")):
                raise ValueError("expected native affine transform")
            vals=list(map(float,s[7:-1].split()))
            if len(vals)!=6 or not all(math.isfinite(v) for v in vals):
                raise ValueError("invalid Context Free transform")
            a,b,c,d,e,f=vals
            theta=i*math.pi/4
            co,si=math.cos(theta),math.sin(theta)
            # Independently derive pixel transforms from native design bounds.
            scale=38.155418/1.2  # fixed preview fit, independent of petal index
            expect=(scale*.62*si,scale*.62*co,scale*1.2*co,-scale*1.2*si,
                    64+scale*1.2*co,64-scale*1.2*si)
            if max(abs(v-w) for v,w in zip(vals,expect))>.002:
                raise ValueError("Context Free petal does not match its affine oracle")
            path=[[(a*x+c*y+e)/128,(b*x+d*y+f)/128] for x,y in unit]
            if any(not -.0001<=v<=1.0001 for pt in path for v in pt):
                raise ValueError("Context Free samples outside the canvas")
            path=[[.08+.84*min(1,max(0,v)) for v in pt] for pt in path]
            out.append(dict(points=path+path[:1],width=3,rgb=[184,37,122]))
        return out
    except (ET.ParseError, TypeError) as e:
        raise ValueError("invalid bounded Context Free SVG") from e


def cfdg_plan(name, root, profiles):
    if name != CFDG_NAME:
        raise ValueError("unknown Context Free probe")
    profile=_profile(profiles)
    cmd=_pin(profile/"usr/bin/cfdg",CFDG_HASH,3_000_000)
    so=_pin(profile/LIBDIR/"libagg.so.2.2.0",AGG_SO_HASH,1_000_000)
    soname=profile/LIBDIR/"libagg.so.2"
    if not soname.exists() or soname.resolve()!=so.resolve():
        raise ValueError("invalid AGG runtime layout")
    env={**_environment(),"LD_LIBRARY_PATH":str(so.parent)}
    root=Path(root).resolve()
    src,out=root/"bloom.cfdg",root/"bloom.svg"
    with src.open("x",encoding="ascii") as f:
        f.write(SOURCE)
    subprocess.run([str(cmd),"-V","-s128","-b0","-m32","-vPEN","-q",str(src),str(out)],
                   stdin=subprocess.DEVNULL,cwd=root,env=env,
                   capture_output=True,check=True,timeout=20)
    if out.stat().st_size>12000:
        raise ValueError("oversized fixed Context Free output")
    raw=out.read_bytes()
    strokes=parse_cfdg(raw)
    return compile_plan(256,256,{},strokes),dict(
        executed=name, version=CFDG_VERSION, backend="native-cfdg-svg-geometry",
        petals=len(strokes), geometry_sha256=sha256(raw).hexdigest(), fallback=False)


def _agg_input(packet):
    def bounded(v,lo,hi):
        return type(v) is int and lo<=v<=hi
    def rgb(v):
        return isinstance(v,list) and len(v)==3 and all(bounded(x,0,255) for x in v)
    bg,paths=packet.get("background"),packet.get("paths")
    if (packet.get("schema")!="living-pen.stroke-frame.v1" or
            (packet.get("width"),packet.get("height"))!=(96,96) or not rgb(bg) or
            not isinstance(paths,list) or not 1<=len(paths)<=16):
        raise ValueError("expected fixed 96x96 Living Pen geometry")
    fields=bg+[len(paths)]
    total=0
    for p in paths:
        coords,w,o,color=p.get("points"),p.get("width_mpx"),p.get("opacity_permille"),p.get("color")
        if (not isinstance(coords,list) or not 2<=len(coords)<=4096 or
                not bounded(w,1000,16000) or not bounded(o,100,1000) or not rgb(color)):
            raise ValueError("invalid AGG geometry")
        total+=len(coords)
        fields+=color+[round(o*255/1000),w,len(coords)]
        for pt in coords:
            if not isinstance(pt,list) or len(pt)!=2 or not all(bounded(x,2000,93000) for x in pt):
                raise ValueError("AGG stroke exceeds the fixed canvas")
            fields+=pt
    if total>4096:
        raise ValueError("AGG vertex budget exceeded")
    return " ".join(map(str,fields)).encode("ascii")


def _agg_validate(raw,packet):
    if len(raw)!=96*96*3:
        raise ValueError("AGG returned the wrong RGB length")
    image=Image.frombytes("RGB",(96,96),raw)
    bg=tuple(packet["background"])
    sample=bytes(bg)
    if image.getpixel((0,0))!=bg or sum(raw[i:i+3]!=sample for i in range(0,len(raw),3))<20:
        raise ValueError("missing native AGG marks")
    for path in packet["paths"]:
        for a,b in path["points"][::max(1,len(path["points"])//12)]:
            x,y=round(a/1000),round(b/1000)
            if not any(image.getpixel((i,j))!=bg for i in range(x-2,x+3) for j in range(y-2,y+3)):
                raise ValueError("AGG output missed an expected stroke point")
    return image


def render_agg(packet, root, profiles):
    payload=_agg_input(packet)
    profile=_profile(profiles)
    include=profile/"usr/include/agg2"
    if not (include/"agg_path_storage.h").is_file():
        raise FileNotFoundError("AGG development header profile missing")
    archive=_pin(profile/LIBDIR/"libagg.a",AGG_STATIC_HASH,12_000_000)
    cc=shutil.which("g++")
    if not cc:
        raise FileNotFoundError("g++ not found")
    root=Path(root).resolve()
    src=root/"agg-fixed.cpp"
    native=root/"agg-fixed"
    with src.open("x",encoding="ascii") as f:
        f.write(AGG)
    opts=dict(cwd=root,env=_environment(),check=True,capture_output=True)
    subprocess.run([cc,"-std=c++17","-O2","-I",str(include),str(src),str(archive),"-o",str(native)],
                   stdin=subprocess.DEVNULL,timeout=60,**opts)
    proc=subprocess.run([str(native)],input=payload,timeout=10,**opts)
    image=_agg_validate(proc.stdout,packet)
    f=BytesIO()
    image.save(f,format="PNG")
    return f.getvalue(),AGG_VERSION
