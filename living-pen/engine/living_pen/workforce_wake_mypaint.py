"""Run a bounded Living Pen frame through Debian's native libmypaint brush engine."""
import colorsys
from contextlib import contextmanager
import ctypes as C
import hashlib
import io
import json
import math
from pathlib import Path
import platform
import subprocess
import sys

from PIL import Image

VERSION = "1.6.0-4 (Debian amd64)"
LIB = Path("usr/lib/x86_64-linux-gnu/libmypaint-1.5.so.1")
LIB_SHA256 = "1be94875a17837269843d96fe09708aba8e23cfef5ab959ca247a8f97f6e15e0"
SIZE = 96
MAX_POINTS = 4096


def _validate_packet(packet):
    def bounded(n, lo, hi):
        return type(n) is int and lo <= n <= hi

    def rgb(c):
        return isinstance(c, list) and len(c) == 3 and all(bounded(v, 0, 255) for v in c)

    paths = packet.get("paths")
    if (packet.get("schema") != "living-pen.stroke-frame.v1" or
            (packet.get("width"), packet.get("height")) != (SIZE, SIZE) or
            not rgb(packet.get("background")) or not isinstance(paths, list) or
            not 1 <= len(paths) <= 16):
        raise ValueError("expected a fixed 96x96 nonempty Living Pen frame")
    count = 0
    for p in paths:
        coords = p.get("points")
        if (not rgb(p.get("color")) or not bounded(p.get("width_mpx"), 1000, 28000) or
                not bounded(p.get("opacity_permille"), 100, 1000) or
                not isinstance(coords, list) or not coords or len(coords) > MAX_POINTS):
            raise ValueError("invalid bounded brush geometry")
        count += len(coords)
        if count > MAX_POINTS:
            raise ValueError("too many brush points")
        for point in coords:
            if (not isinstance(point, list) or len(point) != 2 or
                    not all(bounded(x, 2000, 93000) for x in point)):
                raise ValueError("brush point outside bounded inset canvas")


def _library(profiles):
    if (profiles is None or not sys.platform.startswith("linux") or
            platform.machine() not in {"x86_64", "AMD64"}):
        raise FileNotFoundError("libmypaint Debian amd64 profile required")
    path = Path(profiles).resolve() / LIB
    if not path.is_file():
        raise FileNotFoundError("Debian libmypaint 1.6.0-4 library missing")
    if (path.stat().st_size > 200000 or
            hashlib.sha256(path.read_bytes()).hexdigest() != LIB_SHA256):
        raise ValueError("unrecognized libmypaint binary")
    return path.resolve()


def _validate_raster(image, packet):
    if image.size != (SIZE, SIZE) or image.mode != "RGB":
        raise ValueError("unexpected libmypaint raster")
    bg = tuple(packet["background"])
    rgb = image.tobytes()
    if sum(tuple(rgb[i:i+3]) != bg for i in range(0, len(rgb), 3)) < 20:
        raise ValueError("missing native libmypaint marks")
    if image.getpixel((0, 0)) != bg:
        raise ValueError("libmypaint background did not survive compositing")
    for path in packet["paths"]:
        # Predict the visible location from geometry, independently of color encoding.
        pts = path["points"]
        for px, py in pts[::max(1, len(pts) // 12)]:
            x, y = round(px / 1000), round(py / 1000)
            if not any(c != bg for c in (image.getpixel((i, j)) for i in range(x-2, x+3) for j in range(y-2, y+3))):
                raise ValueError("libmypaint missed a predicted stroke location")


def render_libmypaint(packet, root, profiles):
    """Render fixed-probe geometry using a pinned native library in a timed child."""
    _validate_packet(packet)
    path = _library(profiles)
    payload = json.dumps(packet, allow_nan=False, separators=(",", ":")).encode("ascii")
    if len(payload) > 160000:
        raise ValueError("oversized libmypaint payload")
    result = subprocess.run(
        [sys.executable, "-I", str(Path(__file__).resolve()), str(path)],
        input=payload, cwd=root, capture_output=True, check=True, timeout=30,
        env={"PATH": "/usr/bin:/bin", "LC_ALL": "C", "OMP_NUM_THREADS": "1"},
    )
    raw = result.stdout
    if not 0 < len(raw) < 80000:
        raise ValueError("unexpected libmypaint PNG length")
    with Image.open(io.BytesIO(raw)) as image:
        if image.format != "PNG":
            raise ValueError("libmypaint worker did not return PNG")
        _validate_raster(image, packet)
    return raw, VERSION


def _render_native(packet, lib):
    native = C.CDLL(str(lib))
    ptr, fl, num = C.c_void_p, C.c_float, C.c_int

    class Rect(C.Structure):
        _fields_ = [(f, num) for f in ("x", "y", "width", "height")]

    class Tile(C.Structure):
        _fields_ = [("tx", num), ("ty", num), ("readonly", num),
                    ("buffer", C.POINTER(C.c_uint16)), ("context", ptr),
                    ("thread_id", num), ("mipmap_level", num)]

    tile_size = 64  # Debian libmypaint 1.6 public ABI, a 15-bit premultiplied RGBA tile.
    tile_samples = tile_size * tile_size * 4
    one = 1 << 15

    def bind(name, output, *inputs):
        func = getattr(native, "mypaint_" + name)
        func.restype, func.argtypes = output, inputs
        return func

    make_surface = bind("fixed_tiled_surface_new", ptr, num, num)
    interface = bind("fixed_tiled_surface_interface", ptr, ptr)
    unref_surface = bind("surface_unref", None, ptr)
    begin = bind("surface_begin_atomic", None, ptr)
    end = bind("surface_end_atomic", None, ptr, C.POINTER(Rect))
    init_tile = bind("tile_request_init", None, C.POINTER(Tile), num, num, num, num)
    get_tile = bind("tiled_surface_tile_request_start", None, ptr, C.POINTER(Tile))
    put_tile = bind("tiled_surface_tile_request_end", None, ptr, C.POINTER(Tile))
    new_brush = bind("brush_new", ptr)
    unref_brush = bind("brush_unref", None, ptr)
    defaults = bind("brush_from_defaults", None, ptr)
    setting = bind("brush_setting_from_cname", num, C.c_char_p)
    set_value = bind("brush_set_base_value", None, ptr, num, fl)
    stroke_to = bind("brush_stroke_to", num, ptr, ptr, fl, fl, fl, fl, fl, C.c_double)
    start = bind("brush_new_stroke", None, ptr)

    backing = make_surface(128, 128)
    if not backing:
        raise ValueError("could not initialize libmypaint surface")
    surface = interface(backing)
    if not surface:
        raise ValueError("could not initialize libmypaint interface")
    offset = 8  # guarantee brush dabs/sampling stay within the fixed surface
    @contextmanager
    def tile(tx, ty, readonly):
        req = Tile()
        init_tile(C.byref(req), 0, tx, ty, readonly)
        # MyPaintFixedTiledSurface embeds MyPaintTiledSurface at offset zero
        # in the pinned public implementation; the read protocol is public API.
        get_tile(backing, C.byref(req))
        try:
            if not req.buffer:
                raise ValueError("missing native libmypaint tile data")
            yield req.buffer
        finally:
            put_tile(backing, C.byref(req))

    try:
        # The fixed-surface convenience initializer defaults to opaque white;
        # start transparent so the Living Pen background can be preserved.
        for ty in range(2):
            for tx in range(2):
                with tile(tx, ty, False) as pixels:
                    C.memset(pixels, 0, tile_samples * C.sizeof(C.c_uint16))
        for path in packet["paths"]:
            brush = new_brush()
            if not brush:
                raise ValueError("could not initialize libmypaint brush")
            try:
                defaults(brush)
                h, s, v = colorsys.rgb_to_hsv(*(n/255 for n in path["color"]))
                settings = {
                    b"radius_logarithmic": math.log(path["width_mpx"]/2000),
                    b"opaque": path["opacity_permille"]/1000, b"hardness": 0.85,
                    b"color_h": h, b"color_s": s, b"color_v": v,
                    b"dabs_per_basic_radius": 2.5, b"dabs_per_actual_radius": 2.5,
                }
                for key, value in settings.items():
                    key_id = setting(key)
                    if key_id < 0:
                        raise ValueError("unsupported native brush setting")
                    set_value(brush, key_id, value)

                points = [(offset+x/1000, offset+y/1000) for x, y in path["points"]]
                begin(surface)
                start(brush)
                stroke_to(brush, surface, *points[0], 0, 0, 0, 0.1)
                for x, y in points:
                    stroke_to(brush, surface, x, y, 1, 0, 0, 1/60)
                # Ensure single-point marks and final dabs are actually emitted by the brush.
                x, y = points[-1]
                stroke_to(brush, surface, x+0.35, y, 1, 0, 0, 1/60)
                stroke_to(brush, surface, x+0.35, y, 0, 0, 0, 1/60)
                dirty = Rect()
                end(surface, C.byref(dirty))
            finally:
                unref_brush(brush)
        buffers = {}
        for ty in range(2):
            for tx in range(2):
                with tile(tx, ty, True) as pixels:
                    buffers[(tx, ty)] = pixels[:tile_samples]
        bg = packet["background"]
        result = bytearray()
        for y in range(offset, offset+SIZE):
            for x in range(offset, offset+SIZE):
                pixels = buffers[(x//tile_size, y//tile_size)]
                i = 4*((y % tile_size)*tile_size+(x % tile_size))
                r, g, b, alpha = pixels[i:i+4]
                if not (0 <= max(r, g, b) <= alpha <= one):
                    raise ValueError("invalid native premultiplied RGBA")
                for src, dst in zip((r, g, b), bg):
                    result.append(round((src*255 + dst*(one-alpha))/one))
        return Image.frombytes("RGB", (SIZE, SIZE), bytes(result))
    finally:
        unref_surface(surface)


if __name__ == "__main__":
    packet = json.loads(sys.stdin.buffer.read(160001))
    _validate_packet(packet)
    _render_native(packet, Path(sys.argv[1])).save(sys.stdout.buffer, format="PNG")
