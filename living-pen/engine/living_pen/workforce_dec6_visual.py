"""Pinned native Excalidraw canvas export of the Living Pen frame probe."""
import base64
import json
from pathlib import Path
import shutil
import subprocess

from .language_workers import _environment
from .workforce_visual_web import validate_raster

VERSION = "0.18.1"
NAMES = ("Excalidraw",)
PINS = {"@excalidraw/excalidraw": VERSION, "react": "19.2.4", "react-dom": "19.2.4",
        "esbuild": "0.25.10", "playwright-core": "1.49.1"}
DRIVER = """
import {convertToExcalidrawElements, exportToCanvas} from '@excalidraw/excalidraw';
window.runProbe = async (q) => {
  const hex = (rgb) => '#' + rgb.map((c) => c.toString(16).padStart(2, '0')).join('');
  const skeleton = [
    {type:'rectangle', x:0, y:0, width:q.width,height:q.height, strokeColor:'transparent',
      backgroundColor:hex(q.background),fillStyle:'solid',roughness:0,strokeWidth:0}
  ];
  for (const s of q.paths) {
    const [x,y] = s.points[0].map(v=>v/1000);
    const points = s.points.map(([px,py])=>[px/1000-x,py/1000-y]);
    if(points.length===1) points.push([0.01,0]);
    skeleton.push({type:'line', x,y, points, roughness:0, strokeStyle:'solid',
       strokeColor:hex(s.color), strokeWidth:s.width_mpx/1000, opacity:s.opacity_permille/10});
  }
  const elements = convertToExcalidrawElements(skeleton.map((el,i)=>
    ({...el,id:'pen-'+i,seed:1729+i,versionNonce:i+1})),{regenerateIds:false});
  const canvas = await exportToCanvas({elements, exportPadding:0, files:null,
     appState:{exportBackground:true,viewBackgroundColor:hex(q.background),exportScale:1}});
  return canvas.toDataURL('image/png').split(',')[1];
};
"""
BUNDLE = """
const esbuild=require(process.argv[1]);
esbuild.buildSync({stdin:{contents:process.argv[2],sourcefile:'pen-driver.js',
 resolveDir:process.argv[3]},outfile:process.argv[4],bundle:true,platform:'browser',
 minify:true,loader:{'.css':'empty'},define:{'process.env.NODE_ENV':'"production"'}});
"""
RUN = """
const pw=require(process.argv[1]);
(async()=>{
 const browser=await pw.chromium.launch({executablePath:process.argv[2],timeout:12000,
   args:['--disable-gpu','--disable-background-networking']});
 try {
   const page=await browser.newPage();
   await page.route(/^https?:/,r=>r.abort());
   await page.goto(process.argv[3],{timeout:12000});
   const out=await page.evaluate(q=>window.runProbe(q),JSON.parse(process.argv[4]));
   process.stdout.write(out);
 } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
"""


def render(packet, root, profiles):
    """Return genuine Excalidraw PNG bytes and the verified package version."""
    if profiles is None:
        raise FileNotFoundError("pinned isolated Excalidraw profile required")
    profile = Path(profiles).resolve()
    modules = profile / "node_modules"
    for name, version in PINS.items():
        pin = json.loads((modules / name / "package.json").read_text(encoding="utf8"))
        if (pin.get("name"), pin.get("version")) != (name, version):
            raise ValueError("unexpected version for " + name)
    node, chrome = shutil.which("node"), shutil.which("chromium")
    if (profile / "chromium").is_file():
        chrome = str((profile / "chromium").resolve())
    if not node or not chrome:
        raise FileNotFoundError("Node and Chromium required")
    if (packet.get("width"), packet.get("height")) != (96, 96) or not packet.get("paths"):
        raise ValueError("expected fixed 96x96 nonempty probe packet")
    data = json.dumps(packet, allow_nan=False, separators=(",", ":"))
    if len(data) > 24_000:
        raise ValueError("oversized probe packet")
    root = Path(root).resolve()
    html = root / "probe.html"
    bundle = root / "excalidraw-driver.js"
    html.write_text(
        '<!doctype html><meta charset="UTF-8"><meta http-equiv="Content-Security-Policy" '
        'content="default-src \'none\'; script-src file:; style-src \'unsafe-inline\'">'
        '<script src="excalidraw-driver.js"></script>', encoding="utf-8")
    env = dict(_environment(), HOME=str(root), XDG_CONFIG_HOME=str(root), XDG_CACHE_HOME=str(root))
    subprocess.run([node, "-e", BUNDLE, str(modules / "esbuild"), DRIVER, str(profile), str(bundle)],
                   cwd=root, env=env, capture_output=True, check=True, timeout=45)
    result = subprocess.run([node, "-e", RUN, str(modules / "playwright-core"), chrome,
                             html.as_uri(), data], cwd=root, env=env, capture_output=True,
                            check=True, timeout=45).stdout
    if not 0 < len(result) < 200_000:
        raise ValueError("missing native canvas output")
    png = base64.b64decode(result, validate=True)
    validate_raster(png, packet)
    return png, VERSION
