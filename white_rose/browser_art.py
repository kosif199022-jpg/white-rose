"""Offline editable-SVG proofs using Pencil Code, DXOpal and Punctual."""
import argparse
import base64
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
from zipfile import ZipFile

from .physx_art import render_svg

FILES = {
    "punctual.js": (1_048_576, "9c66299d748f0b84fd76cb2427aa09757c95e9d68d48457f60c0b930f2db8b2d"),
    "shell.zip": (140_000_000, "eedea32429230ac7be812a57b6a067db8cd582bc3f8815b106e1d3a57e050056"),
    "playwright.tgz": (12_000_000, "fc7544a2dbc24341dfc63c4a67c62ce593bc2e7e3257690f2d12d2f7d2b2d636"),
    "turtlebits.js": (900_000, "3f76539f4dcfbbd4c124e4e23172ccac6732728a8b1ed9954228ac2c7e13f409"),
    "dxopal.min.js": (5_000_000, "512f9262dbd5e64843b668774611f76ac8d99224a7cea122cbb7929ae367195e"),
}


PENCIL_SOURCE = """speed Infinity
pen 'red', 3
out = [getxy()]
for i in [0...36]
  fd 3 + i * 0.5
  rt 31
  out.push getxy()
window.penProof = out
"""
PENCIL_RUN = r"""
const fs=require('node:fs'), path=require('node:path');
const [pw,chrome,engine,source]=process.argv.slice(1);
const p=require(pw);
(async()=>{
 const b=await p.chromium.launch({executablePath:chrome,chromiumSandbox:true,
   args:['--disable-background-networking','--disable-gpu'],timeout:12000});
 try{
  const page=await b.newPage({serviceWorkers:'block',viewport:{width:256,height:256}});
  const errors=[]; page.on('pageerror',e=>errors.push(e.message));
  await page.route('**/*',r=>{
   const u=new URL(r.request().url());
   if(u.origin!=='https://probe.invalid'||u.search)return r.abort();
   if(u.pathname==='/')return r.fulfill({contentType:'text/html',body:'<!doctype html><meta charset="utf-8"><body><script src="/turtlebits.js"></script></body>'});
   if(u.pathname==='/turtlebits.js')return r.fulfill({contentType:'text/javascript',body:fs.readFileSync(engine)});
   return r.abort();
  });
  await page.goto('https://probe.invalid/',{timeout:12000});
  const report=await page.evaluate(src=>{
    if(typeof CoffeeScript?.compile!=='function'||typeof getxy!=='function')throw Error('Pencil Code runtime missing');
    (0,eval)(CoffeeScript.compile(src,{bare:true}));
    return {points:window.penProof,coffee:CoffeeScript.VERSION};
  },source);
  process.stdout.write(JSON.stringify({...report,errors,browser:b.version()}));
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
"""

DX_SOURCE = """img = DXOpal::Image.new(224, 144, [0,0,0])
(0..16).each do |i|
  x = 12 + 12*i
  y = 48 + (3*(i-8)**2).div(4) + (i % 3)
  img.box_fill(x-1,y-1,x+2,y+2,[255,0,0])
end
img"""
DX_RUN = r"""
const [pw,chrome,engine,source] = process.argv.slice(1);
const {chromium}=require(pw);
(async()=>{
  const browser=await chromium.launch({executablePath:chrome,chromiumSandbox:true,timeout:12000,
    args:['--disable-background-networking','--disable-gpu']});
  try {
    const page=await browser.newPage({serviceWorkers:'block'});
    const errors=[]; page.on('pageerror',e=>errors.push(e.message));
    await page.route('**/*',r=>r.abort());
    await page.setContent('<!doctype html><meta charset=utf-8>');
    await page.addScriptTag({path:engine});
    const proof=await page.evaluate(source=>{
      const image=window.Opal.eval(source);
      const canvas=image.$canvas();
      const rgba=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
      const chunks=[];
      for(let i=0;i<rgba.length;i+=4096) chunks.push(String.fromCharCode(...rgba.slice(i,i+4096)));
      return {version:window.Opal.eval('DXOpal::VERSION'),w:canvas.width,h:canvas.height,
              rgba:btoa(chunks.join(''))};
    },source);
    process.stdout.write(JSON.stringify({...proof,errors,chromium:browser.version()}));
  } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
"""

def pencil_points(report):
    if not isinstance(report,dict):raise ValueError("invalid Pencil Code report")
    points=report.get("points")
    if report.get("coffee")!="1.8.0-c" or report.get("errors")!=[] or not isinstance(points,list) or len(points)!=37 or points[0]!=[0,0]:
        raise ValueError("Pencil Code fixture did not complete")
    clean=[]
    for i,p in enumerate(points):
        if not isinstance(p,list) or len(p)!=2:raise ValueError("invalid Pencil Code point")
        x,y=p
        if type(x) not in (int,float) or type(y) not in (int,float) or not all(math.isfinite(v) for v in (x,y)):
            raise ValueError("nonfinite Pencil Code coordinates")
        if i:
            ax,ay=points[i-1]
            # Independent verification by measuring the measured segment length and direction.
            d=math.hypot(x-ax,y-ay)
            heading=math.degrees(math.atan2(x-ax,y-ay))%360
            err=(heading-(31*(i-1))%360 + 180)%360-180
            if abs(d-(3+(i-1)*.5))>1e-4 or abs(err)>0.001:
                raise ValueError("Pencil Code segment differs from its geometric oracle")
        clean.append([round(.5+x/100,8),round(.5-y/100,8)])
    if any(not 0.07<=v<=.93 for p in clean for v in p):
        raise ValueError("Pencil Code geometry is outside the fixed frame")
    return clean

def dx_pixels(raw):
    if not 0 < len(raw) < 180_000:
        raise ValueError("invalid DXOpal report length")
    report = json.loads(raw)
    if not isinstance(report, dict) or (report.get("version"), report.get("w"), report.get("h"),
                                      report.get("errors")) != ("1.6.0", 224, 144, []):
        raise ValueError("DXOpal build or canvas mismatch")
    raster = base64.b64decode(report.get("rgba", ""), validate=True)
    if len(raster) != 224*144*4:
        raise ValueError("invalid DXOpal canvas length")
    # Independent integer parabola in centered-free form; inspect EVERY native
    # pixel, including background, not vectors reported by the Ruby fixture.
    oracle = {(x+dx, 96 - (3*i*(16-i)+3)//4 + i%3 + dy)
              for i,x in enumerate(range(12,205,12))
              for dx in (-1,0,1) for dy in (-1,0,1)}
    marks = {i: [] for i in range(17)}
    for p in range(224*144):
        y,x = divmod(p,224)
        rgba = raster[p*4:p*4+4]
        if (x,y) in oracle:
            if rgba != b"\xff\x00\x00\xff":
                raise ValueError("DXOpal raster differs from independent ink oracle")
            marks[(x-11)//12].append((x,y))
        elif rgba != b"\x00\x00\x00\xff":
            raise ValueError("DXOpal raster differs from independent background oracle")
    points = [[round(sum(x for x,_ in mark)/9/223,8), round(sum(y for _,y in mark)/9/143,8)]
              for mark in marks.values()]
    return points, len(oracle), hashlib.sha256(raster).hexdigest(), report.get("chromium")


def _stage(profile, work, name):
    src, dst = profile / name, work / name
    if src.is_symlink() or not src.is_file():
        raise FileNotFoundError(f"missing fixed profile file: {name}")
    maximum, expected = FILES[name]
    checksum = hashlib.sha256()
    size = 0
    with src.open("rb") as stream, dst.open("xb") as out:
        while block := stream.read(1048576):
            size += len(block)
            if size > maximum:
                raise ValueError(f"profile file exceeds safe size: {name}")
            checksum.update(block)
            out.write(block)
    if checksum.hexdigest() != expected:
        raise ValueError(f"profile SHA-256 mismatch: {name}")
    return dst


def _browser(profile, work):
    browser = _stage(profile, work, "shell.zip")
    # Verified archives are unpacked into a fresh temporary directory.
    with ZipFile(browser) as archive:
        for row in archive.infolist():
            member = Path(row.filename)
            if member.is_absolute() or ".." in member.parts or stat.S_ISLNK(row.external_attr >> 16):
                raise ValueError("unsafe browser archive member")
        archive.extractall(work)
    executable = work / "chrome-headless-shell-linux64" / "chrome-headless-shell"
    executable.chmod(0o700)
    return executable


def _assets(profile, work, engine):
    bundle = _stage(profile, work, "turtlebits.js" if engine == "pencil" else "dxopal.min.js")
    node_package = _stage(profile, work, "playwright.tgz")
    executable = _browser(profile, work)
    with tarfile.open(node_package) as archive:
        for row in archive:
            member = Path(row.name)
            if member.is_absolute() or ".." in member.parts or not (row.isfile() or row.isdir()):
                raise ValueError("unsafe Node package archive member")
            dst = work / member
            if row.isdir():
                dst.mkdir(parents=True, exist_ok=True)
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            with archive.extractfile(row) as src, dst.open("xb") as stream:
                shutil.copyfileobj(src, stream)
    return work / "package", executable, bundle


def render_art(engine, profile, output):
    if engine == "punctual":
        from .punctual_art import render
        return render(profile, output)
    if engine not in ("pencil", "dxopal") or output.suffix.lower() != ".svg":
        raise ValueError("select pencil or dxopal and a new .svg output")
    if output.exists():
        raise FileExistsError("refusing to overwrite an output file")
    if not sys.platform.startswith("linux") or platform.machine() != "x86_64":
        raise OSError("the reviewed browser profile needs Linux x86-64")
    node = shutil.which("node")
    if node is None:
        raise FileNotFoundError("Node is required")
    with tempfile.TemporaryDirectory(prefix="white-rose-browser-art-") as root:
        work = Path(root)
        package, shell, bundle = _assets(profile, work, engine)
        runner, source = (PENCIL_RUN, PENCIL_SOURCE) if engine == "pencil" else (DX_RUN, DX_SOURCE)
        env = dict(PATH=os.defpath, LANG="C", LC_ALL="C", HOME=root,
                   XDG_CONFIG_HOME=root, XDG_CACHE_HOME=root)
        result = subprocess.run([node, "-e", runner, str(package), str(shell), str(bundle), source],
                                cwd=work, env=env, stdin=subprocess.DEVNULL,
                                capture_output=True, timeout=35, check=False)
        if result.returncode != 0:
            raise ValueError("isolated browser failed: " + result.stderr.decode("utf-8", "replace")[:500])
    note = {"engine": engine, "engine_executed": True, "network": "page_requests_blocked"}
    if engine == "pencil":
        if not 0 < len(result.stdout) <= 12_000:
            raise ValueError("unexpected Pencil Code report size")
        report = json.loads(result.stdout)
        browser = report.get("browser")
        points = pencil_points(report)
    else:
        points, marks, rgba_digest, browser = dx_pixels(result.stdout)
        note.update(ink_pixels=marks, checked_canvas_pixels=224*144, native_rgba_sha256=rgba_digest)
    if browser != "131.0.6778.0":
        raise ValueError("unexpected browser version")
    note.update(points=len(points), browser=browser)
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(render_svg([points]))
    return note


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", choices=("pencil", "dxopal", "punctual"))
    parser.add_argument("profile", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        note = render_art(args.engine, args.profile, args.output)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(note))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
