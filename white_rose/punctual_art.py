"""Punctual 0.5.2 WebGL study: convert measured silhouettes into editable SVG."""
from base64 import b64encode
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory

from . import browser_art

REVISION = "67f846599108ef5179067ad4bf9e1c084bddd8b6"
TARGETS = (((230,76,26),(74,104.5)), ((38,204,191),(181.5,104.5)), ((209,163,41),(127.5,176.5)))
PROGRAM = """
[0.902,0.298,0.102] ++ circle [-0.42,0.18] 0.42 >> blend;
[0.149,0.800,0.749] ++ circle [0.42,0.18] 0.42 >> blend;
[0.820,0.639,0.161] ++ circle [0,-0.38] 0.42 >> blend;
"""


def _hull(points):
    def half(sequence):
        chain = []
        for p in sequence:
            while len(chain) > 1:
                a, b = chain[-2:]
                if (b[0]-a[0])*(p[1]-a[1]) > (b[1]-a[1])*(p[0]-a[0]):
                    break
                chain.pop()
            chain.append(p)
        return chain[:-1]
    order = sorted(points)
    return half(order)+half(reversed(order))


def boundaries(image):
    """Use only the decoded image pixels, never synthetic outlines."""
    if image.size != (256,256):
        raise ValueError("unexpected Punctual canvas shape")
    canvas = image.convert("RGB")
    pixels = canvas.load()
    samples = [[] for _ in TARGETS]
    for y in range(256):
        for x in range(256):
            rgb = pixels[x,y]
            if rgb == (0,0,0):
                continue
            for i, (ref, _) in enumerate(TARGETS):
                if max(abs(a-b) for a,b in zip(rgb,ref)) <= 4:
                    samples[i].append((x,y))
                    break
    result = []
    for points, (rgb, center) in zip(samples, TARGETS):
        if not 1950 <= len(points) <= 2500:
            raise ValueError("incorrect Punctual shape area")
        outline = _hull(points)
        if len(outline) < 18 or any(not 24.5 <= math.dist(p, center) <= 29 for p in outline):
            raise ValueError("wrong Punctual shape contour or placement")
        result.append((rgb, outline, len(points)))
    return result


def to_svg(contours):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">']
    for rgb, outline, _ in contours:
        fill = "#{:02x}{:02x}{:02x}".format(*rgb)
        d = "M " + " L ".join(f"{x},{y}" for x,y in outline) + " Z"
        parts.append(f'<path fill="{fill}" d="{d}"/>')
    parts.append("</svg>")
    return "\n".join(parts)+"\n"


def render(profile, output):
    if not sys.platform.startswith("linux") or platform.machine() != "x86_64":
        raise OSError("the checked Punctual profile requires Linux x86-64")
    profile, output = Path(profile), Path(output)
    if output.suffix.lower() != ".svg":
        raise ValueError("Punctual output must be SVG")
    if output.exists() or output.is_symlink():
        raise FileExistsError("refusing to overwrite an output file")
    from PIL import Image
    with TemporaryDirectory(prefix="white-rose-punctual-") as root:
        work = Path(root)
        bundle = browser_art._stage(profile, work, "punctual.js").read_bytes()
        shell = browser_art._browser(profile, work)
        script = bundle + (
            "\nconst p=new Sv(); p.startAnimation(); p.define({zone:0,text:" +
            json.dumps(PROGRAM) + ",time:Date.now()/1000});"
        ).encode("ascii")
        integrity = b64encode(sha256(script).digest()).decode("ascii")
        page, native = work/"stage.html", work/"native.png"
        prefix = (
            '<!doctype html><meta charset=utf-8><meta http-equiv=Content-Security-Policy '
            'content="default-src \'none\';script-src \'sha256-' + integrity +
            '\';style-src \'unsafe-inline\'"><style>html,body{margin:0;background:#000}'
            'canvas{width:256px!important;height:256px!important}</style><script type=module>'
        )
        page.write_bytes(prefix.encode("ascii")+script+b"</script>")
        cmd = [str(shell), "--disable-background-networking", "--enable-webgl",
               "--use-gl=angle", "--use-angle=swiftshader", "--virtual-time-budget=2800",
               "--window-size=256,256", f"--user-data-dir={work/'profile'}",
               f"--screenshot={native}", page.as_uri()]
        result = subprocess.run(cmd, cwd=work, stdin=subprocess.DEVNULL,
                                capture_output=True, timeout=25,
                                env={"PATH":os.defpath,"HOME":root,"LANG":"C",
                                     "XDG_CACHE_HOME":str(work/"cache")})
        if result.returncode or b"punctual 0.5.2 initialization complete" not in result.stderr:
            raise ValueError("Punctual did not initialize in the isolated browser")
        if not native.is_file() or native.stat().st_size > 500_000:
            raise ValueError("Punctual did not yield its native frame")
        with Image.open(native) as image:
            contours = boundaries(image)
        native_hash = sha256(native.read_bytes()).hexdigest()
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(to_svg(contours))
    return {"engine":"punctual","engine_executed":True,"version":"0.5.2",
            "revision":REVISION,"backend":"webgl2-swiftshader",
            "closed_editable_paths":len(contours),
            "path_vertices":[len(o) for _,o,_ in contours],
            "validated_pixels":[n for _,_,n in contours],"native_png_sha256":native_hash}
