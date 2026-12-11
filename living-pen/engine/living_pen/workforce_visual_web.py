"""Fixed p5.js canvas renderer for sampled Living Pen frame geometry."""
import base64
import io
import json
from pathlib import Path
import shutil
import subprocess

from .language_workers import _environment

VERSION = "1.11.3"
DRIVER = """
const q=JSON.parse(document.querySelector('#packet').textContent);
new p5(p=>{
  p.setup=()=>{
    const c=p.createCanvas(q.width,q.height);
    p.pixelDensity(1);
    p.background(...q.background);
    p.strokeCap(p.ROUND);
    p.strokeJoin(p.ROUND);
    p.noFill();
    for(const s of q.paths) {
      p.stroke(...s.color,s.opacity_permille*255/1000);
      p.strokeWeight(s.width_mpx/1000);
      if(s.points.length===1) p.point(...s.points[0].map(x=>x/1000));
      else {
        p.beginShape();
        for(const [x,y] of s.points) p.vertex(x/1000,y/1000);
        p.endShape();
      }
    }
    document.querySelector('#output').textContent=c.elt.toDataURL('image/png');
    p.noLoop();
  };
});
"""


def render_p5(packet, root, profiles):
    if profiles is None:
        raise FileNotFoundError("p5.js 1.11.3 isolated Node profile required")
    package=Path(profiles).resolve()/"node_modules"/"p5"
    meta=json.loads((package/"package.json").read_text(encoding="utf8"))
    if (meta.get("name"),meta.get("version")) != ("p5",VERSION):
        raise ValueError("unexpected p5.js version")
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
    shutil.copyfile(package/"lib"/"p5.min.js",root/"p5.js")
    (root/"driver.js").write_text(DRIVER,encoding="ascii")
    html=root/"probe.html"
    html.write_text(
        '<!doctype html><meta charset="UTF-8"><meta http-equiv="Content-Security-Policy" '
        'content="default-src \'none\'; script-src file:; style-src \'unsafe-inline\'">'
        '<output id="output"></output><script type="application/json" id="packet">'+data+
        '</script><script src="p5.js"></script><script src="driver.js"></script>',encoding="utf8")
    env=dict(_environment(),HOME=str(root),XDG_CONFIG_HOME=str(root),XDG_CACHE_HOME=str(root))
    runner=Path(profiles).resolve()/"node_modules"/"playwright-core"
    pin=json.loads((runner/"package.json").read_text(encoding="utf8"))
    if (pin.get("name"),pin.get("version"))!=("playwright-core","1.49.1"):
        raise ValueError("unexpected local Playwright version")
    node=shutil.which("node")
    if node is None:
        raise FileNotFoundError("Node required for headless p5.js")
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
        raise ValueError("p5 did not produce a bounded canvas PNG")
    raw=base64.b64decode(result,validate=True)
    validate_raster(raw,packet)
    return raw,VERSION


def validate_raster(raw,packet):
    from PIL import Image
    from PIL.ImageChops import difference
    with Image.open(io.BytesIO(raw)) as f:
        if f.format!="PNG" or f.size!=(packet["width"],packet["height"]):
            raise ValueError("unexpected canvas format")
        im=f.convert("RGB")
        bg=tuple(packet["background"])
        mask=difference(im,Image.new("RGB",im.size,bg)).convert("L")
        if sum(mask.histogram()[1:])<12 or im.getpixel((0,0))!=bg:
            raise ValueError("missing rendered marks or unexpected background")
        for path in packet["paths"]:
            for x,y in path["points"]:
                x,y=round(x/1000),round(y/1000)
                if 2<=x<im.width-2 and 2<=y<im.height-2 and not mask.crop((x-2,y-2,x+3,y+3)).getbbox():
                    raise ValueError("missing predicted stroke location")
