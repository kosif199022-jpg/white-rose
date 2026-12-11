"""Fixed FishDraw and LineDraw art bridges with native Living Pen raster output."""
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

from .language_workers import _environment
from . import frame_exchange, unified_scene

PINS = {
    "FishDraw": ("fishdraw-a514372de1d05b4aa32a9e35aadec9a5299689a2", {
        "fishdraw.js": "eedd3cfd816e78374bca3a62f30d900b1faacddfb5f49f49f04284a39285f1e0",
    }),
    "LineDraw": ("linedraw-3aedc2f61d0ef3a3eb2e1ba18b933cbcd95a44ad", {
        "linedraw.py": "0ff820d32c7c7b542ebf053dca87d40799587b31fd32ca55e6d15360e493188f",
        "filters.py": "5fe00ee668a76ec0cf5a1087b9a7b1c111dea42d378961edb9097e22b701a0d6",
        "perlin.py": "97769f4aa3ccd5f8959a018247ba00b25086bdf512eeffde2fd7c1960fccc2cf",
        "strokesort.py": "754619b36378c281d1fd44f87e3b870b090284e1fa41bf3477da9d71e69c86f9",
        "util.py": "06e5560f86a7953c2571944097e5cdab6a2ec17a268cdbeab28c01c3ae383a97",
    }),
}
NAMES = tuple(PINS) + ('Processing',)
PROCESSING_SHA = '245f454ceb89c2cd03bc9b1ea85159769495279af8293ffab688f330c6a80ce1'
LINE_RUN = """
import contextlib, json, random, sys
sys.path.insert(0, sys.argv[1])
random.seed(381)
with contextlib.redirect_stdout(sys.stderr):
    import linedraw
    linedraw.no_cv = True
    linedraw.resolution = 256
    linedraw.draw_hatch = False
    linedraw.export_path = "native-linedraw.svg"
    result = linedraw.sketch("fixture.png")
print(json.dumps(result, allow_nan=False))
"""


def stage(name, root, profiles):
    if profiles is None:
        raise FileNotFoundError("trusted --extension-profiles/art-native required")
    folder, pins = PINS[name]
    sources = Path(profiles).resolve() / "art-native" / folder
    dst = root / "upstream"
    dst.mkdir()
    for filename, expected in pins.items():
        with (sources / filename).open("rb") as f:
            data = f.read(1_048_577)
        if len(data) > 1_048_576 or hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("upstream source hash mismatch: " + filename)
        (dst / filename).write_bytes(data)
    return dst, folder.split("-")[1]


def scene(strokes, bg):
    return unified_scene.LivingPenScene(dict(
        version=1,width=256,height=256,fps=12,frames=12,background=bg,
        layers=[dict(id="native-art",strokes=strokes)]))


def sample_scene():
    # Our own fixed Living Pen rosette and leaf; no outside image rights.
    points = [[128+(49+20*math.sin(5*t))*math.cos(t),
               106+(49+20*math.sin(5*t))*math.sin(t)]
              for t in (math.tau*i/60 for i in range(61))]
    rows = [dict(id="rosette",points=points,color=[57,28,44],radius=2),
            dict(id="stem",points=[[126,165],[123,188],[125,210],[129,232]],
                 color=[63,52,39],radius=2),
            dict(id="leaf",points=[[125,209],[150,188],[185,180],[173,201],[125,209]],
                 color=[48,58,44],radius=2)]
    return scene(rows,[253,250,243])


def sample_source(root):
    artifact = root / "fixture.png"
    unified_scene.export(sample_scene(),artifact,approved=True)
    return hashlib.sha256(artifact.read_bytes()).hexdigest()


def drawable(raw, tone):
    if len(raw)>1_000_000:
        raise ValueError("native art output too large")
    items = json.loads(raw)
    if not isinstance(items,list) or not 4<=len(items)<=2500:
        raise ValueError("invalid native stroke count")
    total=0; raw_points=0; valid=[]
    for index,row in enumerate(items):
        if not isinstance(row,list) or not 1<=len(row)<=2048:
            raise ValueError("invalid native polyline")
        raw_points+=len(row)
        if raw_points>35_000:
            raise ValueError("native geometry exceeds point budget")
        coords=[]
        for point in row:
            if (not isinstance(point,list) or len(point)!=2
                or any(type(v) not in (int,float) or not math.isfinite(v)
                       or abs(v)>10_000 for v in point)):
                raise ValueError("invalid native geometry coordinate")
            if not coords or coords[-1]!=point:
                coords.append(point)
        length=sum(math.dist(a,b) for a,b in zip(coords,coords[1:]))
        if length>0.5:
            valid.append((index,coords,length))
            total+=len(coords)
        if total>25_000:
            raise ValueError("native drawing exceeds point budget")
    if len(valid)<4:
        raise ValueError("native output lacks useful paths")
    bounds=[(min(p[j] for _,row,_ in valid for p in row),
             max(p[j] for _,row,_ in valid for p in row)) for j in (0,1)]
    width,height=(hi-lo for lo,hi in bounds)
    if min(width,height)<8:
        raise ValueError("native geometry is too narrow to be artwork")
    scale=220/max(width,height)
    origins=[(256-(hi-lo)*scale)/2-lo*scale for lo,hi in bounds]
    # The original path order is maintained; shorter paths are omitted only
    # when necessary to stay within the engine's explicit verification limits.
    chosen=[]; work=0
    for index,row,length in sorted(valid,key=lambda s:(-s[2],s[0])):
        n=min(64,len(row))
        row=[row[round(i*(len(row)-1)/(n-1))] for i in range(n)]
        used=math.ceil(sum(math.dist(a,b)*scale for a,b in zip(row,row[1:])))
        if used>1800 or work+used>9000:
            continue
        work+=used
        chosen.append((index,row))
        if len(chosen)==128:
            break
    if len(chosen)<4:
        raise ValueError("insufficient geometry within Living Pen bounds")
    strokes=[dict(id=f"native-{i}",points=[[a*scale+origins[0],b*scale+origins[1]]
                                         for a,b in row],
                  color=tone,radius=.7,opacity=.93)
             for i,row in sorted(chosen)]
    return strokes,len(items),raw_points


def tool(name, root, profiles):
    """Run a pinned art engine and render its bounded native stroke geometry."""
    if name not in NAMES:
        raise ValueError("unknown native visual worker")
    root=Path(root).resolve()
    if name=="Processing":
        return processing(root,profiles)
    src,version=stage(name,root,profiles)
    env=dict(_environment(),HOME=str(root),XDG_CACHE_HOME=str(root/"cache"))
    evidence={}
    if name=="FishDraw":
        exe=shutil.which("node")
        if not exe:
            raise FileNotFoundError("Node is required for FishDraw")
        cmd=[exe,str(src/"fishdraw.js"),"--seed","Living Pen Rose","--format","json"]
        tone=[28,71,91]
    else:
        evidence["input_sha256"]=sample_source(root)
        cmd=[sys.executable,"-I","-B","-c",LINE_RUN,str(src)]
        tone=[89,29,51]
    raw=subprocess.run(cmd,cwd=root,env=env,check=True,capture_output=True,timeout=30).stdout
    rows,upstream_count,point_count=drawable(raw,tone)
    pen=scene(rows,[250,244,232])
    out=root/(name.lower()+".png")
    proof=unified_scene.export(pen,out,approved=True)
    from PIL import Image, ImageChops
    with Image.open(out) as im:
        pic=im.convert("RGB")
        bg=pic.getpixel((0,0))
        diff=ImageChops.difference(pic,Image.new("RGB",pic.size,bg))
        # max across channels catches every nonzero delta, even below grayscale rounding.
        changed=ImageChops.lighter(ImageChops.lighter(*diff.split()[:2]),diff.split()[2])
        if im.size!=(256,256) or bg!=(250,244,232) or sum(changed.histogram()[1:])<120:
            raise ValueError("native path raster had insufficient marks")
    return "verified_png",dict(executed=name,version=version,
        backend="pinned upstream polyline engine + Living Pen",license="MIT",
        artifact=out.name,width=256,height=256,
        artifact_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
        geometry_sha256=hashlib.sha256(raw).hexdigest(),native_strokes=upstream_count,
        native_points=point_count,rendered_strokes=len(rows),marks=proof["marks"],
        fallback=False,**evidence)


PROCESSING_RUN = """
import java.io.File;
import java.util.Scanner;
import java.util.Locale;
import processing.awt.PGraphicsJava2D;
import processing.core.PApplet;
import processing.core.PConstants;
public class PenFrame {
    public static void main(String[] args) throws Exception {
        try (Scanner f = new Scanner(new File("frame.txt")).useLocale(Locale.ROOT)) {
            PGraphicsJava2D g = new PGraphicsJava2D();
            g.setParent(new PApplet());
            g.setSize(256,256);
            g.beginDraw();
            g.background(f.nextInt(), f.nextInt(), f.nextInt());
            g.noFill();
            g.strokeCap(PConstants.ROUND);
            g.strokeJoin(PConstants.ROUND);
            int paths=f.nextInt();
            for(int i=0;i<paths;i++){
                g.stroke(f.nextInt(),f.nextInt(),f.nextInt(),f.nextFloat());
                g.strokeWeight(f.nextFloat());
                int len=f.nextInt();
                g.beginShape();
                for(int j=0;j<len;j++)g.vertex(f.nextFloat(),f.nextFloat());
                g.endShape();
            }
            if(f.hasNext())throw new Exception("trailing frame data");
            g.endDraw();
            if(!g.save(new File("processing.png").getAbsolutePath()))
                throw new Exception("could not save Processing PNG");
        }
    }
}
"""


def processing(root, profiles):
    if profiles is None:
        raise FileNotFoundError("trusted --extension-profiles/art-native required")
    jar=Path(profiles).resolve()/"art-native"/"processing-4.3.1.jar"
    with jar.open("rb") as f:
        data=f.read(2_000_001)
    if len(data)>2_000_000 or hashlib.sha256(data).hexdigest()!=PROCESSING_SHA:
        raise ValueError("Processing Core JAR hash mismatch")
    exe=shutil.which("java")
    if not exe:
        raise FileNotFoundError("Java source runner required for Processing")
    (root/"processing.jar").write_bytes(data)
    (root/"PenFrame.java").write_text(PROCESSING_RUN,encoding="ascii")
    packet=frame_exchange.make_packet(sample_scene(),0)
    values=[*packet["background"],len(packet["paths"])]
    for row in packet["paths"]:
        values.extend((*row["color"],row["opacity_permille"]*255/1000,
                       row["width_mpx"]/1000,len(row["points"])))
        values.extend(k/1000 for p in row["points"] for k in p)
    payload=(" ".join(map(str,values))+"\n").encode("ascii")
    (root/"frame.txt").write_bytes(payload)
    env=dict(_environment(),HOME=str(root),XDG_CACHE_HOME=str(root/"cache"))
    subprocess.run([exe,"-Djava.awt.headless=true","-Duser.home="+str(root),
                    "--class-path","processing.jar","PenFrame.java"],
                   cwd=root,env=env,check=True,capture_output=True,timeout=30)
    out=root/"processing.png"
    from PIL import Image
    with Image.open(out) as im:
        pic=im.convert("RGB")
        bg=tuple(packet["background"])
        if im.format!="PNG" or im.size!=(256,256) or pic.getpixel((0,0))!=bg:
            raise ValueError("Processing frame dimensions or background mismatch")
        for row in packet["paths"]:
            for a,b in row["points"][::4]:
                x,y=round(a/1000),round(b/1000)
                if not any(sum(abs(a-b) for a,b in zip(bg,pic.getpixel((i,j))))>50
                           for i in range(x-1,x+2) for j in range(y-1,y+2)):
                    raise ValueError("Processing expected stroke not rasterized")
    return "verified_raster",dict(executed="Processing",version="4.3.1",
        backend="Processing Core JAVA2D",artifact=out.name,width=256,height=256,
        artifact_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
        input_sha256=hashlib.sha256(frame_exchange.json_bytes(packet)).hexdigest(),
        rendered_strokes=len(packet["paths"]),fallback=False)
