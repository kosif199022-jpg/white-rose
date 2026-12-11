"""Layer stack with blend modes, and OpenRaster (.ora) export / import.

A layer is float32 HxWx4 straight RGBA in [0,1] (see brushes.py). `flatten` composites bottom to
top over an opaque background with the separable blend modes of the W3C compositing spec.
OpenRaster is the open layered format read by Krita, GIMP and MyPaint, so a Living Pen drawing
can be continued by hand in those programs with its layers intact.
"""
from __future__ import annotations

import io
import zipfile
from xml.sax.saxutils import quoteattr

import numpy as np
from PIL import Image


def _overlay(b, s):
    return np.where(b <= 0.5, 2 * b * s, 1 - 2 * (1 - b) * (1 - s))


BLEND = {
    "normal": lambda b, s: s,
    "multiply": lambda b, s: b * s,
    "screen": lambda b, s: b + s - b * s,
    "overlay": _overlay,
    "darken": np.minimum,
    "lighten": np.maximum,
    "add": lambda b, s: np.minimum(1.0, b + s),
    "hard_light": lambda b, s: _overlay(s, b),
    "soft_light": lambda b, s: np.where(s <= 0.5, b - (1 - 2 * s) * b * (1 - b),
                                        b + (2 * s - 1) * (np.where(b <= 0.25, ((16 * b - 12) * b + 4) * b,
                                                                    np.sqrt(b)) - b)),
    "difference": lambda b, s: np.abs(b - s),
}
_ORA = {"normal": "svg:src-over", "multiply": "svg:multiply", "screen": "svg:screen", "overlay": "svg:overlay",
        "darken": "svg:darken", "lighten": "svg:lighten", "add": "svg:plus", "hard_light": "svg:hard-light",
        "soft_light": "svg:soft-light", "difference": "svg:difference"}
_ORA_BACK = {v: k for k, v in _ORA.items()}


def flatten(layers, background=(255, 255, 255)):
    """layers: list of dict(pixels, opacity=1, blend="normal", visible=True), bottom first.
    `background`: RGB tuple or an HxWx3 uint8/float image. Returns HxWx3 uint8."""
    if not layers:
        raise ValueError("no layers")
    h, w = layers[0]["pixels"].shape[:2]
    bg = np.asarray(background)
    if bg.ndim == 1:
        out = np.empty((h, w, 3), np.float32)
        out[:] = np.asarray(background, np.float32) / 255.0
    else:
        out = bg.astype(np.float32) / (255.0 if bg.dtype == np.uint8 else 1.0)
        if out.shape != (h, w, 3):
            raise ValueError("background image size mismatch")
        out = out.copy()
    for layer in layers:
        if not layer.get("visible", True):
            continue
        px = layer["pixels"]
        if px.shape != (h, w, 4):
            raise ValueError("layer size mismatch")
        mode = layer.get("blend", "normal")
        if mode not in BLEND:
            raise ValueError(f"unknown blend {mode!r}; known: {sorted(BLEND)}")
        a = px[..., 3:4] * float(layer.get("opacity", 1.0))
        out = out * (1 - a) + BLEND[mode](out, px[..., :3]) * a
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)


def to_rgba8(pixels):
    return (np.clip(pixels, 0, 1) * 255 + 0.5).astype(np.uint8)


def _png(arr, mode):
    out = io.BytesIO()
    Image.fromarray(arr, mode).save(out, format="PNG")
    return out.getvalue()


def ora_bytes(layers, background=(255, 255, 255)):
    """OpenRaster file as bytes: stack.xml + one PNG per layer + merged image + thumbnail."""
    h, w = layers[0]["pixels"].shape[:2]
    merged = flatten(layers, background)
    bg = np.asarray(background)
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "image/openraster", zipfile.ZIP_STORED)
        rows = []
        for i, layer in reversed(list(enumerate(layers))):          # stack.xml lists the top layer first
            src = f"data/layer{i:03d}.png"
            z.writestr(src, _png(to_rgba8(layer["pixels"]), "RGBA"))
            rows.append('  <layer name=%s src="%s" x="0" y="0" opacity="%.4f" visibility="%s" composite-op="%s"/>' % (
                quoteattr(str(layer.get("name", f"layer {i}"))), src, float(layer.get("opacity", 1.0)),
                "visible" if layer.get("visible", True) else "hidden", _ORA[layer.get("blend", "normal")]))
        base = np.empty((h, w, 3), np.uint8)
        base[:] = bg if bg.ndim == 1 else (bg if bg.dtype == np.uint8 else (bg * 255).astype(np.uint8))
        z.writestr("data/background.png", _png(base, "RGB"))
        rows.append('  <layer name="background" src="data/background.png" x="0" y="0" opacity="1.0000" '
                    'visibility="visible" composite-op="svg:src-over"/>')
        z.writestr("stack.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<image version="0.0.3" w="%d" h="%d">\n'
                   ' <stack>\n%s\n </stack>\n</image>\n' % (w, h, "\n".join(rows)))
        z.writestr("mergedimage.png", _png(merged, "RGB"))
        thumb = Image.fromarray(merged)
        thumb.thumbnail((256, 256))
        t = io.BytesIO()
        thumb.save(t, format="PNG")
        z.writestr("Thumbnails/thumbnail.png", t.getvalue())
    return out.getvalue()


def ora_read(data, max_pixels=16_777_216, max_layers=64):
    """Read an OpenRaster file (bytes) -> (width, height, layers bottom-first). Bounded: flat stacks,
    layer PNGs only from inside the archive, no DTD."""
    import xml.etree.ElementTree as ET
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        xml = z.read("stack.xml")
        if len(xml) > 1_000_000 or b"<!DOCTYPE" in xml or b"<!ENTITY" in xml:
            raise ValueError("unsupported stack.xml")
        root = ET.fromstring(xml)
        w, h = int(root.get("w")), int(root.get("h"))
        if not (1 <= w <= 8192 and 1 <= h <= 8192) or w * h > max_pixels:
            raise ValueError("ORA canvas too large")
        names = set(z.namelist())
        layers = []
        for el in root.iter("layer"):
            if len(layers) >= max_layers:
                raise ValueError("too many layers")
            src = el.get("src", "")
            if src not in names or z.getinfo(src).file_size > 64_000_000:
                raise ValueError("bad layer source")
            img = Image.open(io.BytesIO(z.read(src)))
            if img.width * img.height > max_pixels:
                raise ValueError("layer too large")
            px = np.zeros((h, w, 4), np.float32)
            x, y = int(el.get("x", 0)), int(el.get("y", 0))
            tile = np.asarray(img.convert("RGBA"), np.float32) / 255.0
            x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + img.width, w), min(y + img.height, h)
            if x1 > x0 and y1 > y0:
                px[y0:y1, x0:x1] = tile[y0 - y:y1 - y, x0 - x:x1 - x]
            layers.append(dict(name=el.get("name", ""), pixels=px, opacity=float(el.get("opacity", 1.0)),
                               visible=el.get("visibility", "visible") != "hidden",
                               blend=_ORA_BACK.get(el.get("composite-op", "svg:src-over"), "normal")))
    return w, h, layers[::-1]
