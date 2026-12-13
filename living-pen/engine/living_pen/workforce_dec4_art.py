"""Bounded native Pyxel and LÖVE raster proof of Living Pen stroke geometry."""

import hashlib
import io
import json
import math
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image

PYXEL_VERSION = "3.0.6"
PYXEL_WHEEL_SHA256 = "c15e9e4ff4bc63e3525270ca1f6236ed745c48531e3f726f36292290585cd97f"
PYXEL_FILES = {
    "__init__.py": (4096, "a7ea3cb92b0acb569ca097b8297ccfcab29874059dfbdb575d941d2408ab84a2"),
    "cube/__init__.py": (4096, "3ba8931648e0db7b24c69e31601bb1f33d2f4ade29ad4e0485d15211cdfb0071"),
    "libs/libSDL2-2.0.so.0": (8_000_000, "ac3347d3a69bfb66b31c4c1fb451dccdd7cb7482285a6c78d2991a3dff148e4b"),
    "pyxel_binding.abi3.so": (24_000_000, "6c0d8ad5e4012157843c301825bb43384157a961b159114de46dde8a288ec31b"),
}
SIZE = 96
MAX_PAYLOAD = 48_000
MAX_POINTS = 2048


def _integer(value, lo, hi):
    return type(value) is int and lo <= value <= hi


def _rgb(value):
    return isinstance(value, list) and len(value) == 3 and all(_integer(v, 0, 255) for v in value)


def _validated(packet):
    if not isinstance(packet, dict):
        raise ValueError("expected a bounded Living Pen frame")
    bg, paths = packet.get("background"), packet.get("paths")
    if (packet.get("schema") != "living-pen.stroke-frame.v1" or
            packet.get("coordinate_unit") != "millipixel" or
            packet.get("axes") != "x-right,y-down" or
            (packet.get("width"), packet.get("height")) != (SIZE, SIZE) or
            not _rgb(bg) or not isinstance(paths, list) or not 1 <= len(paths) <= 8):
        raise ValueError("expected a bounded 96x96 Living Pen frame")
    result, count = [], 0
    for row in paths:
        if not isinstance(row, dict):
            raise ValueError("invalid Pyxel path")
        rgb, pts = row.get("color"), row.get("points")
        width, alpha = row.get("width_mpx"), row.get("opacity_permille")
        if not (_rgb(rgb) and _integer(width, 1000, 16000) and _integer(alpha, 50, 1000)
                and isinstance(pts, list) and 1 <= len(pts) <= MAX_POINTS):
            raise ValueError("invalid Pyxel path")
        count += len(pts)
        if count > MAX_POINTS:
            raise ValueError("too many Pyxel points")
        for p in pts:
            if not isinstance(p, list) or len(p) != 2 or not all(_integer(v, 2000, 93000) for v in p):
                raise ValueError("Pyxel coordinates must fit the 96x96 probe")
        # Explicit indexed approximation: each stroke is composited against
        # the fixed background, with whole-pixel widths and no paper effects.
        color = tuple((c * alpha + b * (1000 - alpha) + 500) // 1000 for c, b in zip(rgb, bg))
        if color == tuple(bg):
            raise ValueError("invisible Pyxel stroke")
        result.append((tuple(tuple(p) for p in pts), max(0, (width + 1000)//2000 - 1), color))
    return tuple(bg), result


def _check_profile(profiles):
    if (profiles is None or not sys.platform.startswith("linux") or
            platform.machine() not in {"x86_64", "AMD64"}):
        raise FileNotFoundError("pinned Pyxel 3.0.6 Linux x86-64 profile required")
    root = Path(profiles).resolve()
    for name, (limit, expected) in PYXEL_FILES.items():
        part = root / "pyxel" / name
        if not part.is_file():
            raise FileNotFoundError("incomplete pinned Pyxel profile")
        if not part.resolve().is_relative_to(root) or part.stat().st_size > limit:
            raise ValueError("unexpected Pyxel profile")
        if hashlib.sha256(part.read_bytes()).hexdigest() != expected:
            raise ValueError("Pyxel package hash mismatch")
    return root


def _near_segment(px, py, a, b, radius):
    ax, ay = [n/1000 for n in a]
    bx, by = [n/1000 for n in b]
    dx, dy = bx-ax, by-ay
    denom = dx*dx+dy*dy
    t = min(1., max(0., ((px-ax)*dx+(py-ay)*dy)/denom)) if denom else 0.
    return math.hypot(px-ax-t*dx, py-ay-t*dy) <= radius


def _verify_raster(raw, spec, *, runtime="Pyxel", indexed=False):
    bg, paths = spec
    if not 0 < len(raw) <= 65_536:
        raise ValueError(f"invalid {runtime} PNG length")
    with Image.open(io.BytesIO(raw)) as opened:
        if opened.format != "PNG" or opened.size != (SIZE, SIZE) or not (opened.mode == "RGB" or (indexed and opened.mode == "P")):
            raise ValueError(f"invalid {runtime} PNG")
        if "transparency" in opened.info:
            raise ValueError("unexpected raster transparency")
        image = opened.convert("RGB")
    if any(image.getpixel(p) != bg for p in ((0, 0), (0, SIZE-1), (SIZE-1, 0), (SIZE-1, SIZE-1))):
        raise ValueError(f"{runtime} background was not preserved")
    allowed = {color for _, _, color in paths}
    marked = [(x, y, image.getpixel((x, y))) for y in range(SIZE) for x in range(SIZE)
              if image.getpixel((x, y)) != bg]
    if len(marked) < 20 or any(color not in allowed for _, _, color in marked):
        raise ValueError(f"missing or wrong-color native {runtime} marks")
    # Check each intended sampled location and reject art unrelated to the path.
    segments = [(a, b, radius+1.6) for pts, radius, _ in paths
                for a, b in zip(pts, pts[1:] if len(pts)>1 else pts)]
    for pts, _, _ in paths:
        for mx, my in set([*pts[::max(1, len(pts)//12)], pts[-1]]):
            x, y = (mx+500)//1000, (my+500)//1000
            if image.getpixel((x, y)) == bg:
                raise ValueError(f"{runtime} missed a sampled stroke center")
    for x, y, _ in marked:
        if not any(_near_segment(x, y, a, b, r) for a, b, r in segments):
            raise ValueError(f"native {runtime} marked pixels away from stroke geometry")


def render_pyxel(packet, root, profiles):
    """Render via Pyxel's native offscreen Image and PNG writer; no display."""
    spec = _validated(packet)
    profile = _check_profile(profiles)
    payload = json.dumps(packet, ensure_ascii=True, allow_nan=False, separators=(",", ":")).encode()
    if len(payload) > MAX_PAYLOAD:
        raise ValueError("Pyxel payload is too large")
    with TemporaryDirectory(prefix="pen-pyxel-", dir=root) as d:
        destination = Path(d).resolve() / "pyxel.png"
        subprocess.run([sys.executable, "-IB", str(Path(__file__).resolve()), str(profile), str(destination)],
                       input=payload, cwd=d, capture_output=True, check=True, timeout=20,
                       env={"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "HOME": d})
        if not destination.is_file() or destination.stat().st_size > 65_536:
            raise ValueError("incomplete or oversized Pyxel PNG")
        raw = destination.read_bytes()
    _verify_raster(raw, spec)
    return raw, PYXEL_VERSION


def _worker(profile, output):
    bg, paths = _validated(json.loads(sys.stdin.buffer.read(MAX_PAYLOAD+1)))
    sys.path.insert(0, str(profile))
    import pyxel
    if pyxel.VERSION != PYXEL_VERSION:
        raise ValueError("unexpected Pyxel version")
    colors = [bg]+[c for _, _, c in paths]
    pyxel.colors[:] = [(r << 16) | (g << 8) | b for r, g, b in colors]
    image = pyxel.Image(SIZE, SIZE)
    image.cls(0)
    for index, (pts, radius, _) in enumerate(paths, 1):
        pixels = [((x+500)//1000, (y+500)//1000) for x, y in pts]
        offsets = [(dx, dy) for dx in range(-radius, radius+1)
                   for dy in range(-radius, radius+1) if dx*dx+dy*dy <= radius*radius]
        for (x, y), (xx, yy) in zip(pixels, pixels[1:]):
            for dx, dy in offsets:
                image.line(x+dx, y+dy, xx+dx, yy+dy, index)
        for x, y in pixels:
            image.circ(x, y, radius, index)
    image.save(str(output), 1)



LOVE_VERSION = "11.5 (Debian 11.5-2, SDL offscreen software)"
LOVE_DEB_SHA256 = "5a1a1060747e849c5e3c4ce92d00c3a32c12443643c0ef8c3654ec3d12fd542e"
LUAJIT_DEB_SHA256 = "bff40b395d3036deb69e55d25ccf780e01b4e874c7738bea3e1a824be01c3f09"
LOVE_EXEC = "usr/bin/love-11.5"
LOVE_LIB = "usr/lib/x86_64-linux-gnu"
LOVE_FILES = {
    LOVE_EXEC: (12_000_000, "00ad4c630ff3f7c3caff9fa7bf34ebade2f6bcac672afdc2a07a4a5bfe04d28a"),
    LOVE_LIB + "/libluajit-5.1.so.2": (2_000_000, "5168c9cbd4caeb9d6a5220f8db2f9a97feef11d2cad649f10eff4b3dfc0a3981"),
}

LOVE_CONF = r'''
function love.conf(t)
    t.window.width = 96
    t.window.height = 96
    t.window.vsync = 0
    t.window.msaa = 0
    t.window.highdpi = false
    t.modules.audio = false
    t.console = true
end
'''

LOVE_RENDER = r'''
local frame = require("frame")
local function rgb(c)
    return c[1]/255, c[2]/255, c[3]/255, 1
end
local function render()
    local major, minor = love.getVersion()
    assert(major == 11 and minor == 5, "unexpected version")
    local api, _, _, driver = love.graphics.getRendererInfo()
    assert(api == "OpenGL" or api == "OpenGL ES", "unexpected graphics API")
    assert(string.find(driver, "llvmpipe", 1, true) or string.find(driver, "softpipe", 1, true),
           "software renderer not established")
    local canvas = love.graphics.newCanvas(96, 96, {format="rgba8", msaa=0})
    love.graphics.setCanvas(canvas)
    love.graphics.clear(rgb(frame[1]))
    love.graphics.setLineStyle("rough")
    love.graphics.setBlendMode("replace")
    for _, stroke in ipairs(frame[2]) do
        local color, r, pts = stroke[1], stroke[2], stroke[3]
        love.graphics.setColor(rgb(color))
        love.graphics.setLineWidth(2*r+1)
        for i=2,#pts do
            local a,b=pts[i-1],pts[i]
            love.graphics.line(a[1]+0.5,a[2]+0.5,b[1]+0.5,b[2]+0.5)
        end
        for _, p in ipairs(pts) do
            if r > 0 then
                love.graphics.circle("fill",p[1]+0.5,p[2]+0.5,r+0.55,24)
            else
                love.graphics.rectangle("fill",p[1],p[2],1,1)
            end
        end
    end
    love.graphics.setCanvas()
    local bytes = canvas:newImageData():encode("png"):getString()
    local output = assert(io.open("native.png", "wb"))
    assert(output:write(bytes))
    output:close()
    print("LIVING_PEN_LOVE_OK:" .. driver)
end
function love.load()
    local ok,err = pcall(render)
    if not ok then io.stderr:write(tostring(err) .. "\n") end
    love.event.quit(ok and 0 or 1)
end
'''


def _love_frame(spec):
    # Build a Lua data literal from validated integers only, never from
    # external strings or executable input.
    def table(items):
        return "{" + ",".join(str(x) for x in items) + "}"

    bg, paths = spec
    strokes = [table((table(color), radius,
                table(table((n+500)//1000 for n in pt) for pt in pts)))
               for pts, radius, color in paths]
    return "return " + table((table(bg), table(strokes))) + "\n"


def render_love(packet, root, profiles):
    """Validate LÖVE's software-OpenGL Canvas PNG from fixed scene geometry."""
    spec = _validated(packet)
    if (profiles is None or not sys.platform.startswith("linux") or
            platform.machine() not in {"x86_64", "AMD64"}):
        raise FileNotFoundError("pinned LÖVE 11.5 Debian amd64 profile required")
    profile = Path(profiles).resolve()
    for name, (limit, expected) in LOVE_FILES.items():
        part = profile / name
        if not part.is_file():
            raise FileNotFoundError("incomplete LÖVE profile")
        if not part.resolve().is_relative_to(profile) or part.stat().st_size > limit:
            raise ValueError("unexpected LÖVE profile")
        if hashlib.sha256(part.read_bytes()).hexdigest() != expected:
            raise ValueError("LÖVE package hash mismatch")
    with TemporaryDirectory(prefix="pen-love-", dir=root) as d:
        work = Path(d).resolve()
        for name, text in (("conf.lua", LOVE_CONF), ("main.lua", LOVE_RENDER), ("frame.lua", _love_frame(spec))):
            (work/name).write_text(text, encoding="ascii")
        env = {"PATH":"/usr/bin:/bin", "LC_ALL":"C.UTF-8", "HOME":str(work),
               "XDG_RUNTIME_DIR":str(work), "XDG_CONFIG_HOME":str(work),
               "LD_LIBRARY_PATH":str(profile/LOVE_LIB), "SDL_VIDEODRIVER":"offscreen",
               "LIBGL_ALWAYS_SOFTWARE":"1", "MESA_SHADER_CACHE_DISABLE":"true"}
        result = subprocess.run([str(profile/LOVE_EXEC), str(work)], cwd=work, env=env,
                                stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=15)
        destination = work/"native.png"
        if b"LIVING_PEN_LOVE_OK:" not in result.stdout or not destination.is_file() or destination.stat().st_size > 65_536:
            raise ValueError("incomplete or oversized LÖVE PNG")
        raw = destination.read_bytes()
    _verify_raster(raw, spec, runtime="LÖVE", indexed=True)
    return raw, LOVE_VERSION


if __name__ == "__main__":
    _worker(Path(sys.argv[1]), Path(sys.argv[2]))
