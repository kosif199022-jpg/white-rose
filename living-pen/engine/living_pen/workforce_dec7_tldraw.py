"""Optional, loopback development-only tldraw SDK scene export probe."""
import base64
import json
from pathlib import Path
import shutil
import subprocess

from .language_workers import _environment
from .workforce_visual_web import validate_raster

NAMES = ("tldraw",)
VERSION = "5.7.0"
PINS = {"tldraw": VERSION, "react": "19.2.4", "react-dom": "19.2.4",
        "esbuild": "0.25.12", "playwright-core": "1.49.1"}
DRIVER = """
import React from 'react';
import {createRoot} from 'react-dom/client';
import {Box, Tldraw, createShapeId, getIndexAbove, ZERO_INDEX_KEY} from 'tldraw';
const palettes = {black:[29,29,29], grey:[151,151,151], red:[224,49,49],
  'light-red':[255,135,135], blue:[25,113,194], 'light-blue':[77,171,247],
  green:[9,146,104], 'light-green':[64,192,87], violet:[103,65,217],
  'light-violet':[176,151,252], orange:[245,104,26], yellow:[255,212,59]};
const distance = (a,b) => a.reduce((s,x,i)=>s+(x-b[i])**2,0);
const nearest = rgb => Object.keys(palettes).reduce((best,k)=>
  distance(rgb,palettes[k]) < distance(rgb,palettes[best]) ? k : best, 'black');
const size = width => width<2700?'s':width<4250?'m':width<6250?'l':'xl';
const root = createRoot(document.getElementById('editor'));
root.render(React.createElement(Tldraw,{hideUi:true,onMount:(editor)=>{window.penEditor=editor;}}));
window.runProbe = async q => {
  const editor=window.penEditor;
  const ids=q.paths.map((s,i)=>{
    const [x,y]=s.points[0].map(n=>n/1000);
    let idx=ZERO_INDEX_KEY;
    const points={};
    for(const [px,py] of s.points){
      points[idx]={id:idx,index:idx,x:px/1000-x,y:py/1000-y};
      idx=getIndexAbove(idx);
    }
    const id=createShapeId('pen-'+i);
    editor.createShape({id,type:'line',x,y,opacity:s.opacity_permille/1000,
      props:{points,color:nearest(s.color),size:size(s.width_mpx),dash:'solid',spline:'line'}});
    if(editor.getShape(id)?.type!=='line') throw new Error('missing native line shape');
    return id;
  });
  const output=await editor.toImageDataUrl(ids,{format:'png',background:false,
    bounds:new Box(0,0,q.width,q.height),padding:0,pixelRatio:1});
  if(output.width!==q.width || output.height!==q.height) throw new Error('unexpected SDK export size');
  // Only fill the clear background; SDK renders all geometry.
  const image=new Image();
  image.src=output.url;
  await image.decode();
  const canvas=document.createElement('canvas');
  canvas.width=q.width;
  canvas.height=q.height;
  const context=canvas.getContext('2d');
  context.fillStyle='rgb('+q.background.join(',')+')';
  context.fillRect(0,0,q.width,q.height);
  context.drawImage(image,0,0);
  return canvas.toDataURL('image/png').split(',')[1];
};
"""
BUNDLE = """
const esbuild=require(process.argv[1]);
esbuild.buildSync({stdin:{contents:process.argv[2],sourcefile:'tldraw-probe.js',
  resolveDir:process.argv[3]},outfile:process.argv[4],bundle:true,platform:'browser',
  minify:true,define:{'process.env.NODE_ENV':'"development"'}});
"""
RUN = """
const pw=require(process.argv[1]), fs=require('node:fs');
(async()=>{
 const browser=await pw.chromium.launch({executablePath:process.argv[2],timeout:12000,
   args:['--disable-gpu','--disable-background-networking']});
 try {
   const page=await browser.newPage({viewport:{width:600,height:400}});
   page.on('pageerror', e=>console.error(e));
   const base='http://127.0.0.1:38219';
   await page.route('**/*', r=>{
     const u=r.request().url();
     if(u===base+'/') return r.fulfill({contentType:'text/html',body:`<!doctype html>
       <meta charset="utf-8"><meta http-equiv="Content-Security-Policy"
       content="default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; img-src data: blob:; connect-src 'none'">
       <div id="editor" style="position:fixed;inset:0"></div><script src="/probe.js"></script>`});
     if(u===base+'/probe.js') return r.fulfill({contentType:'application/javascript',body:fs.readFileSync(process.argv[3])});
     return r.abort();
   });
   await page.goto(base+'/',{timeout:12000});
   await page.waitForFunction(()=>!!window.penEditor,{},{timeout:12000});
   const out=await page.evaluate(q=>window.runProbe(q),JSON.parse(process.argv[4]));
   process.stdout.write(out);
 } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
"""


def render(packet, root, profiles):
    """Render a fixed probe packet through unmodified tldraw on loopback only."""
    if profiles is None:
        raise FileNotFoundError("pinned isolated tldraw development profile required")
    profile = Path(profiles).resolve()
    modules = profile / "node_modules"
    for name, version in PINS.items():
        pin = json.loads((modules / name / "package.json").read_text(encoding="utf-8"))
        if (pin.get("name"), pin.get("version")) != (name, version):
            raise ValueError("unexpected version for " + name)
    node, chrome = shutil.which("node"), shutil.which("chromium")
    if (profile / "chromium").is_file():
        chrome = str((profile / "chromium").resolve())
    if not node or not chrome:
        raise FileNotFoundError("Node and Chromium required")
    if (packet.get("width"), packet.get("height")) != (96, 96) or not packet.get("paths"):
        raise ValueError("expected fixed 96x96 nonempty probe packet")
    if any(len(s["points"]) < 2 for s in packet["paths"]):
        raise ValueError("native line shapes require at least two points")
    data = json.dumps(packet, allow_nan=False, separators=(",", ":"))
    if len(data) > 24_000:
        raise ValueError("oversized probe packet")
    root = Path(root).resolve()
    bundle = root / "tldraw-driver.js"
    env = dict(_environment(), HOME=str(root), XDG_CONFIG_HOME=str(root), XDG_CACHE_HOME=str(root))
    for cmd in ([node, "-e", BUNDLE, str(modules / "esbuild"), DRIVER, str(profile), str(bundle)],
                [node, "-e", RUN, str(modules / "playwright-core"), chrome, str(bundle), data]):
        result = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=45)
        if result.returncode:
            raise ValueError("tldraw development probe failed: " + result.stderr.decode(errors="replace")[-1200:])
    if not 0 < len(result.stdout) < 200_000:
        raise ValueError("missing native canvas output")
    png = base64.b64decode(result.stdout, validate=True)
    validate_raster(png, packet)
    return png, VERSION
