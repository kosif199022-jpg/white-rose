#!/usr/bin/env python3
"""
image-color-science.py — Living Pen teaching demo
Image processing & colour science with Pillow (pure Pillow + math).

Demonstrates:
  1. Gamma-correct blending (sRGB vs linear light)
  2. Alpha compositing done in linear space
  3. Resizing filters (NEAREST vs LANCZOS)
  4. Banding and dithering

Optional: if the `colour` package (colour-science) is installed, the same
sRGB <-> linear conversion is cross-checked against colour.models.eotf_sRGB
/ eotf_inverse_sRGB. If it is not installed, the demo still runs fully.

Run:  python3 image-color-science.py
Requires: Pillow (>= 9). No other dependency.
"""
import math
import os

from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")
os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------- sRGB EOTF
# The sRGB transfer function (piecewise, per the sRGB standard). Values are
# normalised to 0..1. This is our own implementation, written from the
# standard's definition — not copied from any library.
def srgb_to_linear(c: float) -> float:
    """sRGB-encoded value (0..1) -> linear-light value (0..1)."""
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def linear_to_srgb(c: float) -> float:
    """Linear-light value (0..1) -> sRGB-encoded value (0..1)."""
    if c <= 0.0031308:
        return c * 12.92
    return 1.055 * (c ** (1.0 / 2.4)) - 0.055


def to_255(f: float) -> int:
    return max(0, min(255, round(f * 255)))


# ---------------------------------------------------------------- 1. Blending
def blend_naive(a: int, b: int, t: float = 0.5) -> int:
    """Blend two 8-bit sRGB values directly (the common mistake)."""
    return round(a * (1 - t) + b * t)


def blend_linear(a: int, b: int, t: float = 0.5) -> int:
    """Blend in linear light, then encode back to sRGB (correct)."""
    la = srgb_to_linear(a / 255.0)
    lb = srgb_to_linear(b / 255.0)
    return to_255(linear_to_srgb(la * (1 - t) + lb * t))


print("== 1. Blending black (0) and white (255), 50/50 ==")
print(f"   naive sRGB blend : {blend_naive(0, 255)}")
print(f"   linear blend     : {blend_linear(0, 255)}")
print("   (linear is 188: the eye sees the true middle of the light,")
print("    not the middle of the stored numbers.)")
assert blend_naive(0, 255) in (127, 128)
assert 180 <= blend_linear(0, 255) <= 192

# Same idea, but with real Pillow images: a 50% grey made two ways.
naive_img = Image.new("L", (64, 64), blend_naive(0, 255))
linear_img = Image.new("L", (64, 64), blend_linear(0, 255))
naive_img.save(os.path.join(OUT, "blend_naive.png"))
linear_img.save(os.path.join(OUT, "blend_linear.png"))

# ---------------------------------------------------------------- 2. Alpha
def composite_naive(fg, alpha, bg):
    """Straight 'over' in sRGB numbers."""
    return tuple(round(f * alpha + b * (1 - alpha)) for f, b in zip(fg, bg))


def composite_linear(fg, alpha, bg):
    """Straight 'over' in linear light, then back to sRGB."""
    out = []
    for f, b in zip(fg, bg):
        lf = srgb_to_linear(f / 255.0)
        lb = srgb_to_linear(b / 255.0)
        out.append(to_255(linear_to_srgb(lf * alpha + lb * (1 - alpha))))
    return tuple(out)


fg, bg, a = (255, 0, 0), (255, 255, 255), 0.5  # red at 50% over white
print("\n== 2. Alpha compositing: red 50% over white ==")
print(f"   naive sRGB composite : {composite_naive(fg, a, bg)}")
print(f"   linear composite     : {composite_linear(fg, a, bg)}")
print("   (naive gives pink (255,128,128); linear gives (255,188,188) —")
print("    the physically correct amount of light: naive blending")
print("    underestimates the light coming through the transparent layer.)")
assert composite_naive(fg, a, bg) == (255, 128, 128)
assert composite_linear(fg, a, bg) == (255, 188, 188)

# ---------------------------------------------------------------- 3. Resize
# A tiny checkerboard: the worst case for a bad resampling filter.
board = Image.new("L", (8, 8))
px = board.load()
for y in range(8):
    for x in range(8):
        px[x, y] = 255 if (x + y) % 2 == 0 else 0

nearest = board.resize((64, 64), Image.Resampling.NEAREST)
lanczos = board.resize((64, 64), Image.Resampling.LANCZOS)
nearest.save(os.path.join(OUT, "resize_nearest.png"))
lanczos.save(os.path.join(OUT, "resize_lanczos.png"))
print("\n== 3. Resizing an 8x8 checkerboard to 64x64 ==")
print("   NEAREST : hard square blocks, edges stay sharp, stair-steps appear.")
print("   LANCZOS : smooth interpolation, slight ringing at hard edges.")
print("   Rule: LANCZOS (or BICUBIC) for photos and smooth art;")
print("         NEAREST only for pixel art where blockiness is the style.")
print("   Saved: resize_nearest.png, resize_lanczos.png")

# ---------------------------------------------------------------- 4. Banding
# A smooth left-to-right gradient, then crushed to 2 bits per channel.
grad = Image.new("L", (256, 64))
gpx = grad.load()
for y in range(64):
    for x in range(256):
        gpx[x, y] = x
grad.save(os.path.join(OUT, "gradient_smooth.png"))

poster = grad.point(lambda v: (v >> 6) * 85)  # 4 levels only -> visible bands
poster.save(os.path.join(OUT, "gradient_banded.png"))

# Floyd-Steinberg dithering spreads the quantisation error so the eye
# perceives a smooth ramp again, at the cost of fine noise.
dithered = grad.convert("P", dither=Image.Dither.FLOYDSTEINBERG,
                        palette=Image.Palette.ADAPTIVE, colors=4)
dithered.convert("L").save(os.path.join(OUT, "gradient_dithered.png"))
print("\n== 4. Banding ==")
print("   8-bit smooth gradient -> crushed to 4 grey levels: hard bands.")
print("   Same 4 levels + Floyd-Steinberg dithering: looks smooth again.")
print("   Saved: gradient_smooth.png, gradient_banded.png,")
print("          gradient_dithered.png")

# ------------------------------------------------- 5. Small colour pipeline
# sRGB -> linear -> exposure x1.5 -> sRGB. Doing the exposure in linear
# light is what keeps highlights from clipping the way a naive multiply
# in sRGB would.
src = Image.new("RGB", (128, 128))
spx = src.load()
for y in range(128):
    for x in range(128):
        spx[x, y] = (x * 2, y * 2, 128)  # red/green ramps, constant blue
src.save(os.path.join(OUT, "pipeline_input.png"))

lut = [to_255(linear_to_srgb(
    min(1.0, srgb_to_linear(v / 255.0) * 1.5))) for v in range(256)]
exposed = src.point(lut * 3)  # one 256-entry LUT per band (RGB needs 768)
exposed.save(os.path.join(OUT, "pipeline_exposed_linear.png"))

naive_exposed = src.point(lambda v: min(255, round(v * 1.5)))
naive_exposed.save(os.path.join(OUT, "pipeline_exposed_naive.png"))
print("\n== 5. Colour pipeline: exposure x1.5 ==")
print("   Linear pipeline keeps the mid-tones' relationships;")
print("   naive sRGB multiply crushes the top end toward white faster.")
print("   Saved: pipeline_input.png, pipeline_exposed_linear.png,")
print("          pipeline_exposed_naive.png")

# ------------------------------------------- Optional: colour-science check
try:
    import colour
    from colour.models import eotf_sRGB, eotf_inverse_sRGB
    ref = eotf_inverse_sRGB(0.5)
    mine = srgb_to_linear(0.5)
    print("\n== Optional check against the `colour` package ==")
    print(f"   colour-science version : {colour.__version__}")
    print(f"   colour eotf_inverse_sRGB(0.5) = {ref:.6f}")
    print(f"   our srgb_to_linear(0.5)       = {mine:.6f}")
    assert abs(ref - mine) < 1e-9, "mismatch with colour-science!"
    print("   MATCH: our sRGB EOTF agrees with colour-science.")
except ImportError:
    print("\n== Optional check ==")
    print("   `colour` package not installed; skipped (pure Pillow + math")
    print("   path ran fully). Install with: pip install colour-science")

print("\nAll outputs in:", OUT)
print("OK — demo completed successfully.")
