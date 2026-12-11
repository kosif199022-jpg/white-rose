"""Bounded BASIC-256 WASM interpreter to a native Living Pen stroke."""
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess

from .language_workers import _environment

NAMES = ("BASIC-256",)
VERSION = "2.3.2"
URL = "https://github.com/uglymike17/basic256/releases/download/v2.3.2/BASIC256-WASM.zip"
ARCHIVE_SHA256 = "3df883e0fc152c47a050bbadc38b1f7221fd404af0bbf25b4b0b161c5e1b2942"
FILES = {
    "basic256.js": "d05f9d61038fb722c5eb6298d008be1921eb16416ab6d339217c690c9a27286c",
    "basic256.wasm": "c681ba9be00d00cb7beed2d157dc840c53147852898fadeed212d4be622ef247",
    "qtloader.js": "6c29094d01932a6fc4b22051139b47aa84c33653902f6a2d8b2043316b077be9",
}
SHELL_SHA256 = "ca54e4dd0b4c7f8dd9b923df8f4fe6d21f703179592f4135d7821eef24558e2c"
SOURCE = """print "living-pen-basic256-1"
for i = 0 to 48
  t = i / 48
  q = 1 - t
  x = 0.1*q*q*q + 3*0.25*q*q*t + 3*0.75*q*t*t + 0.9*t*t*t
  y = 0.72*q*q*q + 3*0.15*q*q*t + 3*0.12*q*t*t + 0.65*t*t*t
  print x + "," + y
next i
print "living-pen-basic256-complete"
"""
RUN = r"""
const fs=require('node:fs'), path=require('node:path');
const [pw, chrome, assets, src]=process.argv.slice(1);
const {chromium}=require(pw);
(async()=>{
 const browser=await chromium.launch({executablePath:chrome,timeout:12000,
  args:['--disable-background-networking','--disable-gpu']});
 try{
  const page=await browser.newPage({serviceWorkers:'block'});
  const pageErrors=[];
  page.on('pageerror',error=>pageErrors.push(error.message));
  const types={'':'text/html','basic256.js':'text/javascript',
   'qtloader.js':'text/javascript','basic256.wasm':'application/wasm'};
  await page.route('**/*',async route=>{
   const u=new URL(route.request().url()), f=u.pathname.slice(1);
   if(u.origin!=='https://probe.invalid'||!Object.hasOwn(types,f))return route.abort();
   const body=f?fs.readFileSync(path.join(assets,f)):
    '<meta charset="utf-8"><div id="screen"></div><script src="/basic256.js"></script>'+
    '<script src="/qtloader.js"></script>';
   await route.fulfill({status:200,body,headers:{'Content-Type':types[f],
    'Cross-Origin-Opener-Policy':'same-origin','Cross-Origin-Embedder-Policy':'require-corp',
    'Cross-Origin-Resource-Policy':'same-origin'}});
  });
  await page.goto('https://probe.invalid/',{timeout:12000});
  const out=await page.evaluate(async source=>{
   const lines=[];
   const m=await qtLoad({noInitialRun:true,print:s=>lines.push(s),
    qt:{entryFunction:window.basic256_entry,containerElements:[document.querySelector('#screen')]}});
   m.FS.writeFile('/probe.kbs',source);
   let teardown='';
   try{m.callMain(['-s','/probe.kbs']);}
   catch(e){teardown=String(e);}
   await new Promise(r=>setTimeout(r,700));
   return {lines,teardown};
  },src);
  process.stdout.write(JSON.stringify({...out,pageErrors}));
 }finally{await browser.close();}
})().catch(e=>{console.error(e); process.exitCode=1;});
"""


def validate(raw):
    if not 0 < len(raw) < 8192:
        raise ValueError("invalid BASIC-256 output size")
    report = json.loads(raw)
    if not isinstance(report,dict):
        raise ValueError("malformed BASIC-256 report")
    # The browser build's documented CLI entry runs the program, then its
    # Emscripten runtime can abort while tearing down Qt. No other error passes.
    if (report.get("teardown") not in ("", "RuntimeError: Aborted(). Build with -sASSERTIONS for more info.") or
        report.get("pageErrors") not in ([], ["Aborted(). Build with -sASSERTIONS for more info."])):
        raise ValueError("unexpected BASIC-256 runtime failure")
    rows = report.get("lines")
    if (not isinstance(rows, list) or len(rows) != 51 or
        rows[0] != "living-pen-basic256-1" or rows[-1] != "living-pen-basic256-complete"):
        raise ValueError("BASIC-256 did not complete the 49-point sample")
    points = []
    for i, row in enumerate(rows[1:-1]):
        if not isinstance(row,str) or row.count(",") != 1:
            raise ValueError("malformed BASIC-256 output row")
        x,y = map(float,row.split(","))
        t = i/48
        # Independent de Casteljau interpolation, not the fixture's Bernstein polynomial.
        control = [(0.1,0.72),(0.25,0.15),(0.75,0.12),(0.9,0.65)]
        while len(control) > 1:
            control = [(a+t*(c-a), b+t*(d-b)) for (a,b),(c,d) in zip(control,control[1:])]
        if not (0 <= x <= 1 and 0 <= y <= 1 and math.dist((x,y),control[0]) <= 1e-6):
            raise ValueError("BASIC-256 output differs from geometry oracle")
        points.append([round(x,8),round(y,8)])
    return points


def _check(path, digest, limit):
    if not path.is_file():
        raise FileNotFoundError(f"optional BASIC-256 profile missing {path.name}")
    if not 0 < path.stat().st_size <= limit:
        raise ValueError(f"invalid BASIC-256 profile size: {path.name}")
    with path.open("rb") as handle:
        actual = hashlib.file_digest(handle, "sha256").hexdigest()
    if actual != digest:
        raise ValueError(f"BASIC-256 profile hash mismatch: {path.name}")


def geometry(name, root, profiles):
    if name not in NAMES:
        raise ValueError("unknown BASIC-256 probe")
    if profiles is None:
        raise FileNotFoundError("requires isolated dec7-basic256-wasm profile")
    profile = (Path(profiles) / "dec7-basic256-wasm").resolve()
    for name_ in FILES:
        _check(profile / name_, FILES[name_], 18_000_000)
    chrome = (profile / "chromium").resolve()
    _check(chrome, SHELL_SHA256, 350_000_000)
    pw = profile / "node_modules/playwright-core"
    manifest = json.loads((pw / "package.json").read_bytes())
    if (manifest.get("name"),manifest.get("version")) != ("playwright-core","1.49.1"):
        raise ValueError("unexpected Playwright version for BASIC-256")
    node = shutil.which("node")
    if not node:
        raise FileNotFoundError("Node required for isolated Playwright")
    root = Path(root).resolve()
    env = dict(_environment(),HOME=str(root),XDG_CONFIG_HOME=str(root),XDG_CACHE_HOME=str(root))
    out = subprocess.run([node,"-e",RUN,str(pw),str(chrome),str(profile),SOURCE],cwd=root,
                         env=env,stdin=subprocess.DEVNULL,capture_output=True,check=True,timeout=40)
    points = validate(out.stdout)
    report = json.loads(out.stdout)
    return [points], dict(executed=name, version=f"{VERSION} (official WASM)", native=True,
                          fallback=False, backend="BASIC-256 WebAssembly interpreter",
                          points=len(points),source_url=URL,source_sha256=ARCHIVE_SHA256,
                          wasm_sha256=FILES["basic256.wasm"],
                          browser_teardown=report["pageErrors"] or report["teardown"] or "clean",
                          geometry_sha256=hashlib.sha256(json.dumps(points).encode()).hexdigest())
