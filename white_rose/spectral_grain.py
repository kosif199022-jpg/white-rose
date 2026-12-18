"""Paper/canvas grain with a prescribed radial power spectrum P(k) ~ k^slope, re-implemented from the
Living Pen numerical core idea (engine/living_pen/numerics.py spectral_noise). The slope is measured
back on the produced texture, so the result proves its own spectrum. Needs NumPy (optional
dependency in requirements-optional.txt); fails closed without it.
"""
import base64
import hashlib
import io

from .drawing_dynamics import integer, number


def _np():
    try:
        import numpy
    except ImportError as exc:  # pragma: no cover
        raise ValueError("visual.spectral_grain needs NumPy (requirements-optional.txt)") from exc
    return numpy


def make(n, slope, seed):
    np = _np(); rng = np.random.default_rng(seed)
    k = np.hypot(*np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n)))
    amp = np.zeros_like(k); amp[k > 0] = k[k > 0] ** (slope / 2)
    spec = amp * np.exp(2j * np.pi * rng.random((n, n)))
    img = np.real(np.fft.ifft2(spec))
    img = (img - img.mean()) / (img.std() + 1e-12)
    return img


def measured_slope(img):
    np = _np(); n = img.shape[0]
    p = np.abs(np.fft.fft2(img)) ** 2
    k = np.hypot(*np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n)))
    bins = np.linspace(2 / n, .45, 24); idx = np.digitize(k.ravel(), bins)
    xs, ys = [], []
    for b in range(1, len(bins)):
        m = idx == b
        if m.any():
            xs.append(np.log(k.ravel()[m].mean())); ys.append(np.log(p.ravel()[m].mean()))
    return float(np.polyfit(xs, ys, 1)[0])


def grain(payload):
    from PIL import Image
    np = _np()
    n = integer(payload.get("size", 256), "size", 32, 1024)
    if n & (n - 1):
        raise ValueError("size must be a power of two")
    slope = number(payload.get("slope", -2.0), "slope", -4.0, 0.0)
    seed = integer(payload.get("seed", 1), "seed", 0, 2**31 - 1)
    contrast = number(payload.get("contrast", .06), "contrast", 0, .5)
    paper = payload.get("paper_rgb", [246, 240, 226])
    if not isinstance(paper, list) or len(paper) != 3:
        raise ValueError("paper_rgb needs three components")
    paper = np.array([integer(c, "paper_rgb", 0, 255) for c in paper], float)
    img = make(n, slope, seed); got = measured_slope(img)
    rgb = np.clip(paper[None, None] * (1 + contrast * img[..., None]), 0, 255).astype("uint8")
    out = io.BytesIO(); Image.fromarray(rgb, "RGB").save(out, format="PNG"); data = out.getvalue()
    return {"size": n, "requested_slope": slope, "measured_slope": got, "slope_error": abs(got - slope),
            "png": {"sha256": hashlib.sha256(data).hexdigest(), "base64": base64.b64encode(data).decode("ascii")},
            "method": "random-phase spectrum k^(slope/2), inverse FFT, slope re-measured by log-log fit"}


HANDLERS = {"visual.spectral_grain": grain}
INFO = {"visual.spectral_grain": ("ملمس ورق/قماش بطيف قدرة محدد k^slope ويُقاس الميل على الناتج نفسه وإخراج PNG (يحتاج NumPy)",
                                  "size?, slope?, seed?, contrast?, paper_rgb?")}
