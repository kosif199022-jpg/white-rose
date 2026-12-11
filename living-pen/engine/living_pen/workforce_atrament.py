"""Fixed Atrament canvas renderer for sampled Living Pen frame geometry."""
import base64
import json
from pathlib import Path
import shutil
import subprocess

from .language_workers import _environment

from .workforce_visual_web import validate_raster

VERSION = "4.0.0"
DRIVER = """
const q=JSON.parse(document.querySelector('#packet').textContent);
const c=document.querySelector('canvas');
const art=new exports.default(c,{width:q.width,height:q.height});
const ctx=c.getContext("2d");
ctx.fillStyle='rgb('+q.background.join(',')+')';
ctx.fillRect(0,0,q.width,q.height);
art.adaptiveStroke=false;
art.smoothing=0;
for(const s of q.paths){
  art.color='rgba('+s.color.join(',')+','+(s.opacity_permille/1000)+')';
  art.weight=s.width_mpx/1000;
  let [x,y]=s.points[0].map(v=>v/1000);
  art.beginStroke(x,y);
  for(const [nx,ny] of s.points.slice(1)) ({x,y}=art.draw(nx/1000,ny/1000,x,y));
  art.endStroke(x,y);
}
document.querySelector('#output').textContent=c.toDataURL('image/png');
"""


def render_atrament(packet, root, profiles):
    if profiles is None:
        raise FileNotFoundError("Atrament 4.0.0 isolated Node profile required")
    package=Path(profiles).resolve()/"node_modules"/"atrament"
    meta=json.loads((package/"package.json").read_text(encoding="utf8"))
    if (meta.get("name"),meta.get("version")) != ("atrament",VERSION):
        raise ValueError("unexpected Atrament version")
    binary=Path(profiles).resolve()/"chromium"
    if not binary.is_file():
        found=shutil.which("chromium")
        if found is None:
            raise FileNotFoundError("Chromium required")
        binary=Path(found).resolve()
    if (packet.get("width"),packet.get("height")) != (96,96) or not packet.get("paths"):
        raise ValueError("expected fixed 96x96 nonempty probe packet")
    data=json.dumps(packet,allow_nan=False).replace("<",r"\u003c")
    if len(data)>250000:
        raise ValueError("oversized fixed packet")
    (root/"atrament.js").write_bytes(b"const exports={};\n"+(package/"dist"/"cjs"/"index.js").read_bytes())
    (root/"driver.js").write_text(DRIVER,encoding="ascii")
    html=root/"probe.html"
    html.write_text(
        '<!doctype html><meta charset="UTF-8"><meta http-equiv="Content-Security-Policy" '
        'content="default-src \'none\'; script-src file:; worker-src blob:; style-src \'unsafe-inline\'">'
        '<canvas></canvas><output id="output"></output><script type="application/json" id="packet">'+data+
        '</script><script src="atrament.js"></script><script src="driver.js"></script>',encoding="utf8")
    env=dict(_environment(),HOME=str(root),XDG_CONFIG_HOME=str(root),XDG_CACHE_HOME=str(root))
    runner=Path(profiles).resolve()/"node_modules"/"playwright-core"
    pin=json.loads((runner/"package.json").read_text(encoding="utf8"))
    if (pin.get("name"),pin.get("version"))!=("playwright-core","1.49.1"):
        raise ValueError("unexpected local Playwright version")
    node=shutil.which("node")
    if node is None:
        raise FileNotFoundError("Node required for headless Atrament")
    run = """
const pw=require(process.argv[1]);
(async()=>{
  const browser=await pw.chromium.launch({executablePath:process.argv[2],timeout:10000,
    args:['--disable-gpu','--disable-background-networking']});
  try {
    const p=await browser.newPage();
    await p.route(/^https?:/,r=>r.abort());
    await p.goto(process.argv[3],{timeout:10000});
    await p.waitForFunction(()=>document.querySelector('#output').textContent.startsWith('data:image/png;base64,'),{},{timeout:9000});
    process.stdout.write((await p.textContent('#output')).split(',')[1]);
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1});
"""
    result=subprocess.run([node,"-e",run,str(runner),str(binary),html.as_uri()],
                          cwd=root,env=env,capture_output=True,check=True,timeout=35).stdout
    if not 0<len(result)<200000:
        raise ValueError("Atrament did not produce a bounded canvas PNG")
    raw=base64.b64decode(result,validate=True)
    validate_raster(raw,packet)
    return raw,VERSION
