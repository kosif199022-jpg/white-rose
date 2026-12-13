"""Opt-in native PixelFX over a validated Living Pen stroke endpoint."""
import hashlib
import io
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image, ImageChops

from .frame_exchange import make_packet
from .unified_scene import load

UPSTREAM = "https://github.com/patch-gg/pixelfx"
REVISION = "5294518ce7c72e48b6100a744596e0acf57f2826"
SOURCE_SHA256 = "e0191b685b35effda3f03378d76e767a6e94c97d11cb03a0fb031d5e7e840861"
EFFECTS = {
    "confetti": ("ui/confetti", 200, 140, 100, 126),
    "coin-collect": ("ui/coin-collect", 176, 116, 60, 102),
    "bubbles": ("water/bubbles", 104, 112, 52, 104),
}
_FILES = tuple(sorted(
    ["src/core/" + f + ".js" for f in (
        "act", "actor", "chain", "color", "font", "fx", "index", "math", "painter",
        "particles", "poses", "rig", "scene", "shapes", "sim",
    )] + [
        "src/fx/ui/_lib.js", "src/fx/ui/coin-collect.js", "src/fx/ui/confetti.js",
        "src/fx/water/_lib.js", "src/fx/water/bubbles.js", "tools/lib/png.mjs",
    ]))
_JS = """
import { createFrame, createFx, composite } from "./src/core/index.js";
import { encodePNG } from "./tools/lib/png.mjs";
const key = process.argv[2], age = Number(process.argv[3]), seed = Number(process.argv[4]);
const sources = {
  confetti: () => import("./src/fx/ui/confetti.js"),
  "coin-collect": () => import("./src/fx/ui/coin-collect.js"),
  bubbles: () => import("./src/fx/water/bubbles.js")
};
if (!Object.hasOwn(sources,key) || !Number.isFinite(age) || age < 0 || age > 4
    || !Number.isSafeInteger(seed) || seed < 0 || seed > 2147483647) throw new Error("bad fixture");
const mod = await sources[key]();
const [w,h] = mod.meta.size, [x,y] = mod.meta.origin;
const layer = createFrame(w,h), fx=createFx(mod,{x,y,seed});
const n = Math.ceil(age*120);
for (let i=0; i<n; i++) fx.update(age/n);
fx.draw(layer);
process.stdout.write(encodePNG(w,h,composite(layer,new Uint8ClampedArray(w*h*4),null)));
"""


def _stage(profile, root):
    """Hash trusted upstream bytes, then copy just these files to an isolated working tree."""
    profile = Path(profile).resolve(strict=True)
    digest = hashlib.sha256()
    files = {}
    for rel in _FILES:
        p = profile / rel
        if not p.resolve().is_relative_to(profile) or not p.is_file() or p.stat().st_size > 512_000:
            raise ValueError("PixelFX profile must contain the pinned, bounded sources")
        files[rel] = p.read_bytes()
        digest.update(rel.encode("ascii") + b"\0" + hashlib.sha256(files[rel]).digest())
    if digest.hexdigest() != SOURCE_SHA256:
        raise ValueError("unrecognized PixelFX source tree for the pinned commit")
    for rel,data in files.items():
        dest=root/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(data)
    (root/"package.json").write_text('{"type":"module"}',encoding="ascii")
    (root/"worker.mjs").write_text(_JS,encoding="ascii")


def _overlay(profile, effect, age, seed):
    exe=shutil.which("node")
    if exe is None:
        raise FileNotFoundError("Node.js 22.13+ with the permission model is required")
    with tempfile.TemporaryDirectory(prefix="pen-pixelfx-") as d:
        root=Path(d).resolve()
        _stage(profile,root)
        env={k:os.environ[k] for k in ("PATH","SYSTEMROOT","WINDIR","TEMP","TMP") if k in os.environ}
        run=subprocess.run([str(Path(exe).resolve()),"--permission","--allow-fs-read="+str(root),
                            str(root/"worker.mjs"),effect,str(age),str(seed)],cwd=root,
                           stdin=subprocess.DEVNULL,env=env,capture_output=True,timeout=20)
        if run.returncode:
            raise RuntimeError("pinned PixelFX renderer failed; Node.js 22.13+ required")
    _, w, h, _, _ = EFFECTS[effect]
    if len(run.stdout)>4*w*h+8192:
        raise ValueError("oversized PixelFX output")
    with Image.open(io.BytesIO(run.stdout)) as im:
        if im.format!="PNG" or im.mode!="RGBA" or im.size!=(w,h):
            raise ValueError("invalid native PixelFX raster")
        im.load()
        return im.copy()


def render(scene, frame, profile, *, effect="confetti", stroke=None, age=.75, seed=10, scale=1):
    if effect not in EFFECTS:
        raise ValueError("unknown fixed PixelFX preset")
    if type(frame) is not int or not 0<=frame<scene.n or scene.w*scene.h>2_500_000:
        raise ValueError("out-of-bounds Living Pen frame")
    if type(age) not in (int,float) or not math.isfinite(age) or not 0<=age<=4:
        raise ValueError("effect age must be 0–4 seconds")
    if type(seed) is not int or not 0<=seed<=2147483647 or type(scale) is not int or not 1<=scale<=4:
        raise ValueError("seed or scale outside bounds")
    packet=make_packet(scene,frame)
    candidates=[p for p in packet["paths"] if p["points"] and (stroke is None or p["id"]==stroke)]
    if not candidates:
        raise ValueError("choose a visible stroke for the PixelFX origin")
    anchor=candidates[0]
    x,y=[round(q/1000) for q in anchor["points"][-1]]
    if not 0<=x<scene.w or not 0<=y<scene.h:
        raise ValueError("stroke endpoint lies outside the frame")
    sprite=_overlay(profile,effect,age,seed)
    source_bbox=sprite.getchannel("A").getbbox()
    if not source_bbox:
        raise ValueError("native PixelFX effect is transparent at that time")
    native, w,h,px,py=EFFECTS[effect]
    if scale!=1:
        sprite=sprite.resize((w*scale,h*scale),Image.Resampling.NEAREST)
    rgb,_=scene.render_frame(frame)
    base=Image.fromarray(rgb)
    merged=base.convert("RGBA")
    merged.alpha_composite(sprite,dest=(x-px*scale,y-py*scale))
    out=merged.convert("RGB")
    changed=ImageChops.difference(base,out).getbbox()
    if not changed:
        raise ValueError("effect did not reach the rendered Living Pen frame")
    receipt=dict(ok=True, upstream=UPSTREAM, backend="PixelFX 0.3.1", source_commit=REVISION,
                 native_effect=native, effect_age_s=age, seed=seed, frame=frame, stroke=anchor["id"],
                 anchor_xy=[x,y], changed_bbox=list(changed), fallback=False)
    return out,receipt


def handle(args):
    if not args.approve_write:
        print(json.dumps({"ok":False,"error":"--approve-write required"})); return 3
    try:
        target=Path(args.out)
        if target.suffix.lower()!=".png" or target.exists() or target.is_symlink():
            raise ValueError("unused PNG destination required")
        out,receipt=render(load(args.scene),args.frame,args.profile,effect=args.effect,
                           stroke=args.stroke,age=args.age,seed=args.seed,scale=args.scale)
        buf=io.BytesIO()
        out.save(buf,format="PNG")
        raw=buf.getvalue()
        with target.open("xb") as f:
            f.write(raw)
        print(json.dumps(dict(receipt, output=str(target), sha256=hashlib.sha256(raw).hexdigest())))
        return 0
    except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as exc:
        print(json.dumps({"ok":False,"error":str(exc)})); return 1


def register(actions):
    p=actions.add_parser("creative-pixelfx",help="compose a pinned PixelFX preset at a visible stroke endpoint")
    p.add_argument("scene")
    p.add_argument("--profile",required=True,help="local patch-gg/pixelfx checkout at "+REVISION)
    p.add_argument("--effect",choices=tuple(EFFECTS),default="confetti")
    p.add_argument("--frame",type=int,default=0)
    p.add_argument("--stroke",help="visible stroke ID; defaults to the first")
    p.add_argument("--age",type=float,default=.75)
    p.add_argument("--seed",type=int,default=10)
    p.add_argument("--scale",type=int,default=1)
    p.add_argument("--out",required=True)
    p.add_argument("--approve-write",action="store_true")
    p.set_defaults(ext_func=handle)
