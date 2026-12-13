"""Native TIC-80 fantasy-console indexed raster of one Living Pen probe."""
import hashlib
import io
from pathlib import Path
import platform
import re
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image

from .frame_exchange import SCHEMA
from .language_workers import _environment
from .workforce_visual_web import validate_raster

VERSION = "TIC-80 v1.4.1 Linux x86_64"
NAMES = ("TIC-80",)
LINUX_ZIP_SHA256 = "c46ea4fee2ca2dd1848fb7584f86717b22c448746b744ab19558ae78483c29bb"
LINUX_BINARY_SHA256 = "2a28ec78a7bb8511e4809629e8a9531782ccd834a54eaf02807671e354754f30"
SIZE = 96
DRIVER = """-- title: Living Pen frame
-- script: lua
local points=POINTS
local palette=PALETTE
local radius=RADIUS
function TIC()
  vbank(0)
  for i=1,#palette do poke(0x3fc0+i-1,palette[i]) end
  cls(0)
  for _,p in ipairs(points) do circ(p[1],p[2],radius,1) end
  for i=2,#points do
    local a,b=points[i-1],points[i]
    for x=-radius,radius do
      for y=-radius,radius do
        if x*x+y*y<=radius*radius then
          line(a[1]+x,a[2]+y,b[1]+x,b[2]+y,1)
        end
      end
    end
  end
  local colors={}
  for i=1,#palette do
    colors[i]=string.format("%02x",peek(0x3fc0+i-1))
  end
  trace("LP_COLORS:"..table.concat(colors)..string.char(10))
  for y=0,95 do
    local row={}
    for x=0,95 do row[x+1]=string.format("%x",pix(x,y)) end
    trace("LP_ROW:"..table.concat(row)..string.char(10))
  end
  exit()
end
"""


def _int(value, lo, hi):
    return type(value) is int and lo <= value <= hi


def _rgb(value):
    return isinstance(value, list) and len(value) == 3 and all(_int(v, 0, 255) for v in value)


def _cart(packet):
    """Encode our fixed Lua template as a bank-0 TIC-80 CHUNK_CODE payload."""
    if (not isinstance(packet, dict) or packet.get("schema") != SCHEMA
            or packet.get("coordinate_unit") != "millipixel"
            or packet.get("axes") != "x-right,y-down"
            or (packet.get("width"), packet.get("height")) != (SIZE, SIZE)):
        raise ValueError("expected a 96x96 Living Pen frame packet")
    paths, bg = packet.get("paths"), packet.get("background")
    if (not _rgb(bg) or not isinstance(paths, list) or len(paths) != 1
            or not isinstance(paths[0], dict)):
        raise ValueError("expected one visible TIC-80 probe stroke")
    row = paths[0]
    points, rgb = row.get("points"), row.get("color")
    alpha, width = row.get("opacity_permille"), row.get("width_mpx")
    if (not isinstance(points, list) or not 2 <= len(points) <= 512
            or not _rgb(rgb) or not _int(alpha, 50, 1000) or not _int(width, 1000, 16000)):
        raise ValueError("invalid TIC-80 probe stroke")
    coords = []
    for point in points:
        if (not isinstance(point, list) or len(point) != 2
                or not all(_int(n, 2000, 93000) for n in point)):
            raise ValueError("invalid TIC-80 probe coordinate")
        coords.append(tuple(round(n/1000) for n in point))
    fg = [(c * alpha + b * (1000-alpha) + 500)//1000 for c, b in zip(rgb, bg)]
    if fg == bg:
        raise ValueError("invisible TIC-80 stroke")
    radius = max(0, (width + 1000)//2000 - 1)
    palette = bytes(bg + fg)
    # Serialize bounded numeric coordinates only; never run Lua supplied by a caller.
    lua = DRIVER.replace("POINTS", "{" + ",".join("{%d,%d}" % p for p in coords) + "}")
    lua = lua.replace("PALETTE", "{" + ",".join(map(str, palette)) + "}")
    lua = lua.replace("RADIUS", str(radius)).encode("ascii")
    return struct.pack("<BHB", 5, len(lua), 0) + lua, palette, coords


def _runtime(profile):
    if profile is None or not sys.platform.startswith("linux") or platform.machine() != "x86_64":
        raise FileNotFoundError("pinned TIC-80 Linux x86-64 profile required")
    home = Path(profile).resolve()
    exe = home / "tic80"
    if not exe.is_file():
        raise FileNotFoundError("missing TIC-80 binary")
    if (exe.is_symlink() or exe.stat().st_size != 13_644_920
            or hashlib.sha256(exe.read_bytes()).hexdigest() != LINUX_BINARY_SHA256):
        raise ValueError("TIC-80 binary hash mismatch")
    return exe


def _decode(output, palette, coords, packet):
    if not 0 < len(output) <= 12_000:
        raise ValueError("unexpected TIC-80 framebuffer size")
    lines = output.splitlines()
    colors = [line.removeprefix(b"LP_COLORS:") for line in lines if line.startswith(b"LP_COLORS:")]
    rows = [line.removeprefix(b"LP_ROW:") for line in lines if line.startswith(b"LP_ROW:")]
    if (colors != [palette.hex().encode("ascii")] or len(rows) != SIZE
            or any(not re.fullmatch(rb"[01]{96}", row) for row in rows)):
        raise ValueError("invalid TIC-80 indexed framebuffer")
    if any(rows[y][x] != ord("1") for x, y in coords):
        raise ValueError("TIC-80 framebuffer missed a supplied stroke center")
    indices = b"".join(rows).translate(bytes.maketrans(b"01", b"\x00\x01"))
    # Host only losslessly wraps the native pixel indices/palette as a PNG.
    image = Image.frombytes("P", (SIZE, SIZE), indices)
    image.putpalette(bytes.fromhex(colors[0].decode("ascii")))
    out = io.BytesIO()
    image.convert("RGB").save(out, format="PNG")
    png = out.getvalue()
    validate_raster(png, packet)
    return png


def render(packet, root, profiles):
    """Return the actual TIC-80 CLI framebuffer as PNG, with no display or fallback."""
    cart, palette, coords = _cart(packet)
    exe = _runtime(profiles)
    with TemporaryDirectory(prefix="lp-tic80-", dir=root) as tmp:
        home = Path(tmp).resolve()
        source = home / "living-pen.tic"
        source.write_bytes(cart)
        env = dict(_environment(), HOME=str(home), XDG_CONFIG_HOME=str(home),
                   XDG_CACHE_HOME=str(home), XDG_DATA_HOME=str(home),
                   SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
        res = subprocess.run([str(exe), str(source), "--cli", "--soft", "--fs=" + str(home)],
                             cwd=home, env=env, check=True, timeout=15, capture_output=True)
    return _decode(res.stdout, palette, coords, packet), VERSION
