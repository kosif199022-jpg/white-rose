"""Offline style, shot and brush bridges. External catalogues are data only."""
from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from . import frame_exchange, unified_scene
from .language_workers import _environment

LEMO = "https://github.com/lemomo-ai/lemo-opuscar"
SHOTS = "https://github.com/Vincentwei1021/video-shotcraft"
PINS = {
    "lemo-cat.json": "226ee78b33b0aaa64b1250b55b3e7eaa5bddbc0c02118c692448fc07df83e418",
    "shot-library.json": "1adcdf77a3681eac6f94a3c180dcd52f7483e84f4ac33b8aef013b48a12ed590",
    "lemo-ink.js": "5edbfcd8b53325e4b3107ddb2952cb297636e4c35bab513fbbd0635c5f559e41",
    "lemo-core.js": "f6aafa10a156d52b066a39b9445b4d23f3261b326042a92b95bdea4ba71bac24",
}
STYLES = {
    "ink-wash": ("washi", "ink", (35, 39, 41)),
    "watercolor": ("cold_press", "watercolor", None),
    "urban-sketch": ("cold_press", "graphite", (39, 46, 51)),
    "woodcut": ("parchment", "toon", (28, 31, 33)),
}
SHOTS_LOCAL = ("draw-svg-trace", "stroke-segment-build", "crane-rise-reveal", "line-carry-transition")


def load_pinned(profile, name):
    file = Path(profile) / name
    with file.open("rb") as fp:
        data = fp.read(3_000_001)
    if len(data) > 3_000_000 or sha256(data).hexdigest() != PINS[name]:
        raise ValueError(f"missing matching upstream checksum: {name}")
    return data


def safe_id(s):
    if not isinstance(s, str) or not re.fullmatch(r"[a-zA-Z0-9-]{1,90}", s):
        raise ValueError("invalid source ID")
    return s


def catalog(profile):
    lemo = json.loads(load_pinned(profile, "lemo-cat.json"))
    shot = json.loads(load_pinned(profile, "shot-library.json"))
    styles = [
        {"id": safe_id(x["slug"]), "title": x["en"], "category": x["cat_en"],
         "mode": "pen-preset" if x["slug"] in STYLES else "reference",
         "source": LEMO + "/tree/439b98af08b04400f8fd8a8dd19cd773c0c96532/styles/" + x["slug"]}
        for x in lemo
    ]
    cards = [
        {"id": safe_id(x["name"]), "category": safe_id(x["category"]),
         "variants": [safe_id(y["key"]) for y in x["styles"]],
         "mode": "pen-preset" if x["name"] in SHOTS_LOCAL else "reference"}
        for x in shot["cards"]
    ]
    assert len(styles) == len({x["id"] for x in styles})
    assert len(cards) == len({x["id"] for x in cards})
    return dict(schema="living-pen.creative-catalog.v1", lemo=styles, shotcraft=cards)


def read_json(p, limit=1_000_000):
    with Path(p).open("rb") as f:
        b = f.read(limit + 1)
    if len(b) > limit:
        raise ValueError("input too large")
    return json.loads(b.decode("utf-8-sig"))


def _time(n, high):
    if type(n) not in (float, int) or not math.isfinite(n) or not 0 <= n <= high:
        raise ValueError("invalid shot timing")
    return n


def shotcraft_cues(plan, frames):
    """Only scene times and beats cross the boundary. No markup, media or code."""
    seconds = _time(plan["duration_s"], 120)
    scenes = plan["content"]["scenes"]
    if seconds <= 0 or not isinstance(scenes, list) or not 1 <= len(scenes) <= 128:
        raise ValueError("shot duration/scene count outside bounds")
    times = set()
    prev = 0
    for sc in scenes:
        start, end = _time(sc["start"], seconds), _time(sc["end"], seconds)
        if start < prev or end <= start:
            raise ValueError("overlapping or empty shot")
        prev = end
        times.add(start)
        beats = sc.get("beats", [])
        if not isinstance(beats, list) or len(beats) > 300:
            raise ValueError("too many shot beats")
        for beat in beats:
            at = _time(beat, end)
            if at < start:
                raise ValueError("beat precedes the shot")
            times.add(at)
    return sorted({min(frames-2, round(t / seconds * (frames-1))) for t in times})


def compose(spec, style=None, shot=None, plan=None):
    original = unified_scene.LivingPenScene(spec)
    if style is None and shot is None and plan is None:
        raise ValueError("select a style, shot, or timing plan")
    spec = deepcopy(spec)
    n = original.n
    rows = [q for layer in spec["layers"] for q in layer["strokes"]]
    if style:
        paper, medium, tint = STYLES[style]
        spec["paper"] = paper
        spec.pop("background", None)
        for q in rows:
            q["medium"] = medium
            if tint:
                q["color"] = list(tint)
    cues = shotcraft_cues(plan, n) if plan is not None else []
    if shot or cues:
        if shot == "crane-rise-reveal":
            spec["camera"] = [0, min(32, max(2, round(original.h * .09)))]
        if shot == "line-carry-transition":
            spec["camera"] = [min(32, max(2, round(original.w * .08))),0]
        span = round((n-2)*(.70 if shot == "stroke-segment-build" else .52))
        for i, q in enumerate(rows):
            if len(cues)>1:
                start = cues[min(len(cues)-1, i*len(cues)//len(rows))]
            else:
                start = min(n-2, round(span*i/len(rows)))
            finish = min(n-1, start+max(1,round(n*(.14 if shot=="stroke-segment-build" else .29))))
            q["reveal"]=[start, finish]
    adapted = unified_scene.LivingPenScene(spec)
    return spec,adapted,cues


BRUSH = r"""
import { mk } from "./ink.mjs";
import { readFileSync } from "node:fs";
const rows=JSON.parse(readFileSync(process.argv[2],"utf8")).paths;
const shapes=rows.map((row,i)=>{
  const pts=row.points.map(p=>[p[0]/1000,p[1]/1000,Math.max(.3,row.opacity_permille/1000)]);
  const s=mk(pts,{w:Math.max(1,row.width_mpx/1000),seed:17+7919*i,nb:8,ds:2,dry:.45});
  return {id:row.id,points:s.P,widths:s.ws,normals:s.nx.map((x,i)=>[x,s.ny[i]]),
          bristles:s.br.map(b=>[b.off,b.load,b.end])};
});
console.log(JSON.stringify(shapes));
"""


def lemo_brush(scene, frame, profile):
    from PIL import Image, ImageDraw
    from .paper_surface import make_surface
    packet = frame_exchange.make_packet(scene,frame)
    source = packet["paths"]
    if not 1 <= len(source) <= 64 or sum(len(x["points"]) for x in source)>9000:
        raise ValueError("choose a visible frame within the brush budget")
    exe=shutil.which("node")
    if not exe:
        raise FileNotFoundError("Node.js 24 with filesystem permissions is required")
    core = load_pinned(profile, "lemo-core.js")
    ink = load_pinned(profile, "lemo-ink.js")
    assert ink.count(b"'/core/lib.js'") == 1
    with tempfile.TemporaryDirectory(prefix="pen-lemo-") as d:
        d=Path(d)
        (d/"lib.mjs").write_bytes(core)
        (d/"ink.mjs").write_bytes(ink.replace(b"'/core/lib.js'",b"'./lib.mjs'"))
        (d/"worker.mjs").write_text(BRUSH)
        (d/"frame.json").write_bytes(frame_exchange.json_bytes(packet))
        pr=subprocess.run([exe,"--permission",f"--allow-fs-read={d}",str(d/"worker.mjs"),str(d/"frame.json")],
                          cwd=d,env=_environment(),stdin=subprocess.DEVNULL,capture_output=True,
                          check=True,timeout=25)
        if len(pr.stdout)>4_000_000:
            raise ValueError("oversized brush output")
    shapes=json.loads(pr.stdout)
    if len(shapes)!=len(source):
        raise ValueError("Lemo did not account for every visible path")
    surface=make_surface(scene.w,scene.h,"washi",scene.seed)
    base=Image.fromarray(surface.canvas.round().clip(0,255).astype("uint8"))
    dest=Image.new("RGBA",base.size)
    draw=ImageDraw.Draw(dest)
    samples=0
    for original, shape in zip(source,shapes):
        p=shape["points"]; w=shape["widths"]; norms=shape["normals"]; br=shape["bristles"]
        if original["id"]!=shape["id"] or not 2<=len(p)==len(w)==len(norms)<=600 or len(br)!=8:
            raise ValueError("invalid Lemo brush output")
        if not all(len(t)==3 and all(math.isfinite(v) for v in t) and abs(t[0])<=4096
                   and abs(t[1])<=4096 and 0<=t[2]<=1 for t in p):
            raise ValueError("invalid Lemo samples")
        if not all(0<v<=120 and math.isfinite(v) for v in w) or not all(
                len(t)==2 and all(math.isfinite(v) and abs(v)<=1.01 for v in t) for t in norms):
            raise ValueError("invalid Lemo widths or normals")
        for which,end in ((0,0),(-1,-1)):
            if math.hypot(*(p[which][j]-original["points"][end][j]/1000 for j in range(2)))>.03:
                raise ValueError("Lemo stroke endpoint changed")
        for off,load,end in br:
            if not (-.55<=off<=.55 and 0<=load<=1 and .70<=end<=1):
                raise ValueError("invalid Lemo bristle")
            points=[(x+off*width*nx,y+off*width*ny)
                    for (x,y,_),width,(nx,ny) in zip(p,w,norms)][:max(2,math.ceil(len(p)*end))]
            draw.line(points,fill=tuple(original["color"])+(int(215*load),),width=max(1,round(max(w)/7)),joint="curve")
        samples+=len(p)
    if dest.getbbox() is None:
        raise ValueError("Lemo brush generated no visible ink")
    return Image.alpha_composite(base.convert("RGBA"),dest).convert("RGB"),{
        "source":"Lemo-Opuscar ink-wash brush mk()", "paths":len(shapes),
        "samples":samples, "geometry_sha256":sha256(pr.stdout).hexdigest(),
        "rasterizer":"Living Pen paper and local bristle compositor", "upstream_demo_compositor":False,
    }


def handle(args):
    try:
        if args.pen_action=="creative-catalog":
            print(json.dumps(catalog(args.profile),ensure_ascii=False));return 0
        if not args.approve_write:
            raise PermissionError("--approve-write required")
        output = Path(args.out)
        if args.pen_action=="creative-ink":
            if output.suffix.lower()!=".png":
                raise ValueError("PNG destination required")
            scene=unified_scene.load(args.scene)
            image,result=lemo_brush(scene,args.frame if args.frame is not None else scene.n-1,args.profile)
            with output.open("xb") as f: image.save(f,format="PNG")
        else:
            plan=read_json(args.shot_plan) if args.shot_plan else None
            spec,scene,cues=compose(read_json(args.scene),args.style,args.shot,plan)
            if output.suffix.lower()==".json":
                with output.open("x",encoding="utf-8") as f: json.dump(spec,f,ensure_ascii=False,allow_nan=False)
                result={"schema":"living-pen.scene.v1"}
            else:
                result=unified_scene.export(scene,output,True,args.frame if args.frame is not None else scene.n-1)
            result.update(cues=cues,style=args.style,shot=args.shot,native_renderer="Living Pen")
        print(json.dumps(dict(result,ok=True,sha256=sha256(output.read_bytes()).hexdigest()),ensure_ascii=False))
        return 0
    except PermissionError as e:
        print(json.dumps(dict(ok=False,error=str(e))));return 3
    except (OSError, ValueError, TypeError, KeyError, ImportError, subprocess.SubprocessError) as e:
        print(json.dumps(dict(ok=False,error=str(e))));return 1


def register(actions):
    p=actions.add_parser("creative-catalog",help="list verified upstream style/shot metadata, not executable effects")
    p.add_argument("--profile",required=True);p.set_defaults(ext_func=handle)
    for cmd in ("creative-compose","creative-ink"):
        p=actions.add_parser(cmd,help="apply film recipes or native Lemo brush geometry")
        p.add_argument("scene");p.add_argument("--out",required=True)
        p.add_argument("--frame",type=int);p.add_argument("--approve-write",action="store_true")
        if cmd=="creative-ink": p.add_argument("--profile",required=True)
        else:
            p.add_argument("--style",choices=STYLES);p.add_argument("--shot",choices=SHOTS_LOCAL);p.add_argument("--shot-plan")
        p.set_defaults(ext_func=handle)
