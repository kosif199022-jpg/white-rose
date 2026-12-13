"""Native Typst/CeTZ probes consuming the Living Pen frame schema.

No user source is accepted: fixed templates are populated only with bounded
numeric values, or reference the SVG emitted by the core frame exporter.
"""
from io import BytesIO
import hashlib
import importlib.metadata
from pathlib import Path
import subprocess
import sys
import tarfile

from .frame_exchange import svg_bytes
from .language_workers import _environment

NAMES = ("Typst", "CeTZ")
TYPST_VERSION = "0.14.2"
CETZ_VERSION = "0.4.2"
CETZ_SHA256 = "e1d2f121b166f1520fc529cad834e2ca5e0b6bcab6816e1d0e07d70836aa0b59"
COMPILE = """
import sys
sys.path.insert(0,sys.argv[1])
import typst
assert typst.__version__==sys.argv[2]
result = typst.compile('drawing.typ', root='.', package_path='packages',
                      ignore_system_fonts=True, format='png', ppi=72)
sys.stdout.buffer.write(result)
"""


def profile(profiles):
    if profiles is None:
        raise FileNotFoundError("pass the trusted Typst extension profile")
    location = Path(profiles).resolve() / "python"
    version = next((d.version for d in importlib.metadata.distributions(path=[str(location)])
                    if d.metadata["Name"].lower() == "typst"), None)
    if version is None:
        raise FileNotFoundError("isolated typst wheel missing")
    if version != TYPST_VERSION:
        raise ValueError("incorrect version for Typst profile")
    return location


def color(value):
    if len(value) != 3 or any(type(v) is not int or not 0 <= v <= 255 for v in value):
        raise ValueError("invalid frame color")
    return 'rgb("#%02x%02x%02x")' % tuple(value)


def source_for(name, packet):
    w, h = packet["width"], packet["height"]
    if any(type(v) is not int or not 16 <= v <= 1024 for v in (w, h)):
        raise ValueError("dimensions outside fixed renderer bounds")
    top = f"#set page(width: {w}pt, height: {h}pt, margin: 0pt)\n"
    if name == "Typst":
        return top + f'#image("source.svg", width: {w}pt, height: {h}pt)\n'
    if name != "CeTZ":
        raise ValueError("unknown typesetting worker")
    paths = packet["paths"]
    if not 1 <= len(paths) <= 16:
        raise ValueError("invalid frame path count")
    src = f'#import "@local/cetz:{CETZ_VERSION}" as cetz\n'
    src += '#cetz.canvas(length: 1pt, {\n'
    src += f'cetz.draw.rect((0,0),({w},{h}),fill:{color(packet["background"])},stroke:none)\n'
    for row in paths:
        points = row["points"]
        width, opacity = row["width_mpx"], row["opacity_permille"]
        if not (type(width) is int and 0 < width <= 64000 and type(opacity) is int and 0 < opacity <= 1000):
            raise ValueError("invalid stroke width or opacity")
        if not 2 <= len(points) <= 2048:
            raise ValueError("invalid point count")
        if any(len(point) != 2 or any(type(v) is not int or abs(v) > 2_000_000 for v in point)
               for point in points):
            raise ValueError("invalid point coordinates")
        coordinates = ",".join(f"({x/1000:.3f},{h-y/1000:.3f})" for x,y in points)
        paint = color(row["color"])
        src += (f"cetz.draw.line({coordinates},stroke:(paint:{paint}.transparentize({100-opacity/10:.1f}%),"
                f'thickness:{width/1000:.3f}pt,cap:"round",join:"round"))\n')
    return top + src + "})\n"


def validate_image(raw, packet):
    from PIL import Image
    w,h = packet["width"],packet["height"]
    if len(raw) > 5_000_000:
        raise ValueError("excessive raster output")
    with Image.open(BytesIO(raw)) as image:
        if image.format != "PNG" or image.size != (w,h):
            raise ValueError("incorrect typeset raster dimensions")
        rgb = image.convert("RGB")
        bg = tuple(packet["background"])
        if rgb.getpixel((0,0)) != bg:
            raise ValueError("wrong frame background")
        # Probe an interior sample of the actual incoming stroke, not a fixed
        # position independent of the incoming geometry.
        points = packet["paths"][0]["points"]
        x,y = points[len(points)//2]
        x,y = round(x/1000),round(y/1000)
        if not 1 <= x < w-1 or not 1 <= y < h-1:
            raise ValueError("expected interior verification point")
        if not any(sum(abs(a-b) for a,b in zip(rgb.getpixel((i,j)),bg)) > 90
                   for i in range(x-1,x+2) for j in range(y-1,y+2)):
            raise ValueError("incoming stroke is missing from output")


def unpack_profile_archive(profiles, root, namespace, name, version, expected):
    archive = Path(profiles).resolve()/f"{name}-{version}.tar.gz"
    with archive.open("rb") as source:
        data = source.read(500001)
    if len(data)>500000 or hashlib.sha256(data).hexdigest()!=expected:
        raise ValueError(f"{name} archive does not match the pinned upstream bytes")
    target=root/"packages"/namespace/name/version
    target.mkdir(parents=True)
    with tarfile.open(fileobj=BytesIO(data),mode="r:gz") as tar:
        if any(not (m.isdir() or m.isfile()) for m in tar.getmembers()):
            raise ValueError(f"{name} archive contained non-file data")
        tar.extractall(target,filter="data")


def render(name, packet, root, profiles):
    if name not in NAMES:
        raise ValueError("unknown typesetting worker")
    location = profile(profiles)
    if name == "CeTZ":
        unpack_profile_archive(profiles,root,"local","cetz",CETZ_VERSION,CETZ_SHA256)
        unpack_profile_archive(profiles,root,"preview","oxifmt","1.0.0",
                               "7d17a1fc8ad01740ec3cb2b03c7360a4225ff9318e5710765fa98ea6fd59594f")
    else:
        (root/"source.svg").write_bytes(svg_bytes(packet))
    source=source_for(name,packet)
    (root/"drawing.typ").write_text(source,encoding="ascii")
    env=dict(_environment(),HOME=str(root),XDG_CACHE_HOME=str(root/"cache"),
             XDG_DATA_HOME=str(root/"data"))
    result=subprocess.run([sys.executable,"-I","-c",COMPILE,str(location),TYPST_VERSION],
                          cwd=root,env=env,check=True,capture_output=True,timeout=40)
    validate_image(result.stdout,packet)
    version = TYPST_VERSION if name=="Typst" else f"{CETZ_VERSION} via Typst {TYPST_VERSION}"
    return result.stdout,version
