"""Film-style image recipes for the Living Pen engine.

Re-implements the *ideas* of four Lemo-Opuscar styles
(``teach/repos/lemo-opuscar.md`` — lemomo-ai/lemo-opuscar; code MIT,
docs CC BY-NC 4.0) as pure Pillow/NumPy image transforms, written from
scratch. No code or pixels are copied from the source repository; every
parameter below is our own choice.

Styles:
- ``ink_wash``    — Chinese Ink Wash: five ink tones on rice paper,
                    one vermilion seal.
- ``watercolor``  — Watercolor Brush: translucent washes, quantised
                    bands, paper as the white.
- ``chalkboard``  — Chalkboard: white chalk on deep green slate.
- ``ukiyoe``      — Ukiyo-e: flat pigment blocks, misregistration,
                    bokashi sky, paper as the white.
- ``riso-print``  — Risograph press: two inks, per-ink halftone
                    screens at their own angles, multiply overprint,
                    2 px misregistration, warm-cream paper — no pure
                    black anywhere (riso-windowseat measured spec).

Each function takes a PIL RGB image and returns a new PIL RGB image;
``apply_style(name, img)`` dispatches by name. Deterministic: pass a
``seed`` for the grain.

The module also carries the GUIDANCE-SPEC format (lumreels model, MIT
— model only, no code copied): a film style written as a 12-section
text spec (frontmatter + one line + fits + slots + visual style +
layout + timeline + motion rules + build notes + sound + long-content
plan + don'ts + self-check). ``build_guidance_spec`` validates a spec
dict, ``guidance_spec_check`` returns the verdicts without raising,
``guidance_spec_text`` renders it as GUIDANCE-SPEC.md markdown.

Run:  PYTHONPATH=engine python3 engine/film_styles.py
Output: engine/film_style_demo_*.png (one per style) + a report line.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

PAPER_WARM = (242, 236, 222)
VERMILION = (176, 46, 34)
INK_WARM = (19, 17, 16)
SLATE_GREEN = (28, 58, 46)

# Five ink tones (lesson rule 3): opacities over paper.
INK_TONES = (0.16, 0.34, 0.60, 0.82, 0.96)


def _paper_texture(size, base=PAPER_WARM, seed=7, strength=1.0):
    """Procedural paper: warm base + mottling + fibres + grain + vignette."""
    rng = np.random.default_rng(seed)
    w, h = size
    paper = np.zeros((h, w, 3), dtype=np.float64)
    paper[:] = base
    yy, xx = np.mgrid[0:h, 0:w]
    mott = np.zeros((h, w), dtype=np.float64)
    for _ in range(12):
        cx, cy = rng.uniform(0, w), rng.uniform(0, h)
        r = rng.uniform(40, 140)
        mott += np.exp(-(((xx - cx) / r) ** 2 + ((yy - cy) / r) ** 2)) \
            * rng.uniform(-0.05, 0.05)
    grain = rng.normal(0, 0.010, (h, w))
    paper += (mott + grain)[..., None] * 255.0 * strength
    vig = 1.0 - 0.08 * (((xx - w / 2) / (w / 2)) ** 2 +
                        ((yy - h / 2) / (h / 2)) ** 2) / 2
    paper *= vig[..., None]
    return np.clip(paper, 0, 255).astype(np.uint8)


def _quantize_to_tones(grey, tones=INK_TONES):
    """Map a 0..1 grey array onto the nearest of the five ink tones."""
    out = np.zeros_like(grey)
    edges = np.linspace(0, 1, len(tones) + 1)
    for i, t in enumerate(tones):
        out[(grey >= edges[i]) & (grey < edges[i + 1])] = t
    out[grey >= edges[-1]] = tones[-1]
    return out


def ink_wash(img, seed=7, seal=True):
    """Chinese Ink Wash: grey -> five ink tones, multiplied onto rice
    paper; one vermilion seal in the corner. Paper stays the white."""
    img = img.convert("RGB")
    grey = np.asarray(img.convert("L"), dtype=np.float64) / 255.0
    tones = _quantize_to_tones(grey)
    paper = _paper_texture(img.size, seed=seed).astype(np.float64)
    out = paper * (1 - tones[..., None]) + np.array(INK_WARM) * tones[..., None]
    out = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    if seal:
        d = ImageDraw.Draw(out)
        s = max(8, img.size[0] // 24)
        x0, y0 = img.size[0] - s - 20, 20
        d.rectangle([x0, y0, x0 + s, y0 + s], fill=VERMILION)
        d.rectangle([x0 + s // 4, y0 + s // 4, x0 + 3 * s // 4, y0 + 3 * s // 4],
                    outline=PAPER_WARM, width=2)
    return out


def watercolor(img, seed=7, bands=5):
    """Watercolor Brush: translucent washes in quantised bands over warm
    paper; edges darken where passes disagree (small blur - large blur);
    paper is the white — nothing is painted pure white."""
    img = img.convert("RGB")
    arr = np.asarray(img, dtype=np.float64)
    # quantise each channel into `bands` levels: paint, not software ramp
    q = np.floor(arr / 255.0 * bands) / bands
    q = q * 255.0
    # pooled edge: where the blurred image differs from the sharp one,
    # darken slightly (the watercolour edge)
    pil = Image.fromarray(q.astype(np.uint8))
    small = np.asarray(pil.filter(ImageFilter.GaussianBlur(1)), dtype=np.float64)
    large = np.asarray(pil.filter(ImageFilter.GaussianBlur(6)), dtype=np.float64)
    edge = np.clip((small - large) * 0.8, 0, 60)
    q = np.clip(q - edge, 0, 255)
    # translucent: blend the wash back toward paper (paper shows through)
    paper = _paper_texture(img.size, seed=seed).astype(np.float64)
    out = paper * 0.25 + q * 0.75
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def chalkboard(img, seed=7):
    """Chalkboard: the picture becomes white chalk on deep green slate;
    dark areas stay slate, bright areas become chalk, with slate grain."""
    img = img.convert("RGB")
    grey = np.asarray(img.convert("L"), dtype=np.float64) / 255.0
    # chalk is the *light* of the picture, on slate, not a negative
    chalk = np.clip(grey ** 0.8, 0, 1)
    rng = np.random.default_rng(seed)
    w, h = img.size
    grain = rng.normal(0, 0.02, (h, w))
    slate = np.array(SLATE_GREEN, dtype=np.float64)
    white = np.array((245, 245, 238), dtype=np.float64)
    out = slate * (1 - chalk[..., None]) + white * chalk[..., None]
    out += grain[..., None] * 255.0
    # a faint wooden frame, like the classroom board
    pil = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(pil)
    d.rectangle([0, 0, w - 1, h - 1], outline=(96, 62, 32), width=8)
    return pil


def ukiyoe(img, seed=7, hues=6, misregister=2):
    """Ukiyo-e: flat pigment blocks (posterised to a few hues), each block
    shifted 1.5–2.5 px out of register with the key line; a bokashi
    gradient in the sky; paper is the white."""
    img = img.convert("RGB")
    arr = np.asarray(img, dtype=np.float64)
    # flat blocks: posterise to `hues` levels per channel
    q = np.floor(arr / 255.0 * hues) / hues * 255.0
    q = np.clip(q, 0, 255).astype(np.uint8)
    # misregistration: shift the colour blocks slightly vs the key line
    shifted = Image.fromarray(q)
    shifted = shifted.transform(img.size, Image.AFFINE,
                                (1, 0, misregister, 0, 1, -misregister))
    out = np.asarray(shifted, dtype=np.float64)
    # bokashi: per-pixel vertical gradient in the top third, wandering edge
    rng = np.random.default_rng(seed)
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w]
    wander = 20 * np.sin(xx / 90.0 + rng.uniform(0, 6)) + \
        12 * np.sin(xx / 31.0)
    top = np.clip((yy - (h * 0.05 + wander)) / (h * 0.28), 0, 1)
    indigo = np.array((38, 68, 110), dtype=np.float64)
    out[:h // 3] = out[:h // 3] * (1 - top[:h // 3, ..., None] * 0.55) + \
        indigo * (top[:h // 3, ..., None] * 0.55)
    # key line: dark edges over everything (FIND_EDGES, thin)
    edges = np.asarray(img.convert("L").filter(ImageFilter.FIND_EDGES),
                       dtype=np.float64) / 255.0
    edges = np.clip(edges * 2.2, 0, 1)
    out = out * (1 - edges[..., None] * 0.85) + \
        np.array((20, 18, 16)) * (edges[..., None] * 0.85)
    # paper showing through: lift the lightest areas toward paper
    light = np.mean(out, axis=2, keepdims=True) > 225
    out = np.where(light, np.array(PAPER_WARM), out)
    pil = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    # the print's double border
    d = ImageDraw.Draw(pil)
    d.rectangle([6, 6, w - 7, h - 7], outline=(20, 18, 16), width=3)
    d.rectangle([14, 14, w - 15, h - 15], outline=(20, 18, 16), width=1)
    return pil


# Risograph press (sevenevesai/riso-windowseat, MIT — model + measured
# numbers only, no code copied). Measured spec from the source's
# quality-bar (Kevin Ngo recreation, 1080x1080, 30 fps): halftone pitch
# ~4-5 px at 1080, each ink keeps its own screen angle, darks are
# overprints (no #000 anywhere), misregistration crescents ~2-3 px,
# starvation/mottling load-bearing (perfect solids look laser-printed),
# paper warm cream, texture static across the film — it varies in t,
# never in frame count.
RISO_HALFTONE_PX = 4.5        # at 1080 px wide; scales with image width
RISO_MISREGISTER_PX = 2       # crescents 2-3 px (matches DRAWN_STYLES)
RISO_INKS = {
    # Screen angles are the Pen's own standard riso choices (15/75/45/
    # 105 deg): the source states each ink keeps its own angle without
    # publishing degrees. "riso-black" is the real riso black ink
    # (35, 31, 32) — never pure #000, per the no-black rule.
    "fluorescent-pink": {"rgb": (255, 72, 176), "angle_deg": 15.0},
    "teal": {"rgb": (0, 120, 140), "angle_deg": 75.0},
    "blue": {"rgb": (0, 90, 170), "angle_deg": 45.0},
    "riso-black": {"rgb": (35, 31, 32), "angle_deg": 105.0},
}


def riso_plan(inks=("fluorescent-pink", "teal"), size=(1080, 1080),
              misregister_px=RISO_MISREGISTER_PX,
              halftone_px=RISO_HALFTONE_PX, t=0.0, seed=None):
    """A validated riso press plan. Raises KeyError for an unknown ink,
    ValueError for a bad size / misregistration / halftone pitch / t.

    The halftone pitch scales with width (4.5 px at 1080 wide); the
    paper seed derives from *t* when *seed* is None, so the same *t*
    always renders the same texture and the texture never depends on
    a frame counter."""
    for ink in inks:
        if ink not in RISO_INKS:
            raise KeyError("unknown riso ink %r; known: %s"
                           % (ink, ", ".join(sorted(RISO_INKS))))
    if len(inks) < 1 or len(inks) > 2:
        raise ValueError("riso needs 1-2 inks, got %d" % len(inks))
    if len(size) != 2 or min(size) <= 0:
        raise ValueError("bad riso size %r" % (size,))
    if not 0 <= misregister_px <= 4:
        raise ValueError("misregister_px %r outside 0..4" % (misregister_px,))
    if not 2.0 <= halftone_px <= 8.0:
        raise ValueError("halftone_px %r outside 2..8" % (halftone_px,))
    if t < 0:
        raise ValueError("t %r must be >= 0" % (t,))
    return {
        "inks": tuple(inks),
        "size": (int(size[0]), int(size[1])),
        "misregister_px": misregister_px,
        # pitch scales with width: 4.5 px at 1080 wide.
        "pitch_px": float(halftone_px) * size[0] / 1080.0,
        "angles_deg": tuple(RISO_INKS[i]["angle_deg"] for i in inks),
        "paper": PAPER_WARM,
        "seed": 7 + int(round(t * 1000)) if seed is None else int(seed),
        "t": float(t),
    }


def _riso_screen(w, h, pitch, angle_deg, dx=0.0, dy=0.0):
    """A rotated dot screen in [0, 1]: 0.5 + (cos u + cos v) / 4 over
    coordinates rotated by *angle_deg*, offset by (*dx*, *dy*) for
    misregistration. A dot prints where the ink density exceeds it."""
    theta = math.radians(angle_deg)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    u = (xx + dx) * math.cos(theta) + (yy + dy) * math.sin(theta)
    v = -(xx + dx) * math.sin(theta) + (yy + dy) * math.cos(theta)
    return 0.5 + 0.25 * (np.cos(2 * math.pi * u / pitch)
                         + np.cos(2 * math.pi * v / pitch))


def riso_render(img, plan=None, t=0.0):
    """Render *img* as a two-ink risograph print (PIL RGB, same size).

    Plate 1 (first ink) carries the shadows, plate 2 the midtones;
    highlights stay paper. Each plate is halftoned through its own
    rotated dot screen; plate 2 is printed *misregister_px* out of
    register; inks composite by multiply overprint, so the darkest
    colour is paper x ink1 x ink2 — never pure black. Deterministic
    in *t*: the same plan + t renders byte-identical pixels."""
    img = img.convert("RGB")
    plan = plan or riso_plan(size=img.size, t=t)
    if plan["size"] != img.size:
        raise ValueError("riso plan size %r != image size %r"
                         % (plan["size"], img.size))
    w, h = img.size
    lum = np.asarray(img.convert("L"), dtype=np.float64) / 255.0
    # tone split: shadows -> ink 1, midtones -> ink 2, highlights paper.
    densities = [np.clip((0.66 - lum) / 0.66, 0, 1),
                 np.clip(1 - np.abs(lum - 0.42) / 0.42, 0, 1)]
    paper = np.asarray(_paper_texture((w, h), seed=plan["seed"]),
                       dtype=np.float64)
    out = paper
    for i, ink in enumerate(plan["inks"]):
        rgb = np.array(RISO_INKS[ink]["rgb"], dtype=np.float64)
        dx = plan["misregister_px"] if i else 0.0
        dy = plan["misregister_px"] if i else 0.0
        screen = _riso_screen(w, h, plan["pitch_px"],
                              plan["angles_deg"][i], dx, dy)
        dots = screen < densities[i]
        # multiply overprint: ink only where a dot prints.
        out = np.where(dots[..., None], out * rgb / 255.0, out)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def riso_print(img, seed=7):
    """STYLES-compatible riso recipe: the default two-ink press
    (fluorescent pink + teal) with *seed* for the paper texture."""
    return riso_render(img, riso_plan(size=img.convert("RGB").size,
                                      seed=seed))


def riso_check(img):
    """Check a rendered riso print against the press rules. Returns
    ``{"black_pixels", "darkest", "paper_fraction", "ok"}`` — ok means
    no pure-black pixel and paper still shows through (highlights).
    ``darkest`` is the smallest per-pixel channel sum (0..765): a
    single ink channel may be 0 (teal has no red), but no printed
    pixel is ever (0, 0, 0)."""
    arr = np.asarray(img.convert("RGB"))
    black = int(np.all(arr == 0, axis=2).sum())
    darkest = int(arr.astype(int).sum(axis=2).min())
    near_paper = np.all(np.abs(arr.astype(int)
                               - np.array(PAPER_WARM)) <= 25, axis=2)
    paper_fraction = float(near_paper.mean())
    return {"black_pixels": black, "darkest": darkest,
            "paper_fraction": round(paper_fraction, 4),
            "ok": black == 0 and paper_fraction > 0.02}


STYLES = {
    "ink_wash": ink_wash,
    "watercolor": watercolor,
    "chalkboard": chalkboard,
    "ukiyoe": ukiyoe,
    "riso-print": riso_print,
}


# ---------------------------------------------------------------------------
# Taxonomy, backdrops, looks, theme frames, plugin registry.
#
# Modelled on the video-talkcraft study (108 motion-recipe cards with a
# two-filter taxonomy — input type first, then sentence semantics from
# a 26-word closed vocabulary; card fidelity >= 0.55; 12 frame-driven
# backdrops; eight theme frames for single-video shots) and the
# promo-film-looks study (glass + aurum looks). The Pen's own numbers
# and parameter sets below; no code or card is copied from the studied
# repositories. The 26-word vocabulary is shared with pen_director.py
# (same list, pinned equal by test_pen_director_v2.py).
# ---------------------------------------------------------------------------

# Input types of the 108-card taxonomy (first filter).
CARD_INPUT_TYPES = ("V", "图", "截图", "文", "界", "场")
# 26-word closed semantic vocabulary (second filter / annotation).
SEMANTIC_VOCABULARY = (
    "hook", "paradox", "self-intro", "call-to-action", "data", "proof",
    "number", "quote", "setting", "escalation", "snap", "explanation",
    "consequence", "callback", "twist", "question", "promise",
    "warning", "story", "mechanism", "payoff", "contrast", "reveal",
    "tension", "resolution", "invitation",
)
# The taxonomy holds 108 cards in total (the studied count).
TAXONOMY_CARD_COUNT = 108
# Card-fidelity floor: a used card must match its template by >= 0.55
# (0.55 leaves room for skinning; rewriting the motion drops below).
CARD_FIDELITY_MIN = 0.55


def taxonomy_index(cards=None):
    """The 108-card taxonomy index: input-type x semantics.

    ``cards`` is a list of ``{"slug", "input_type", "semantics",
    "energy"}`` dicts (the Pen's own registered cards). Returns the
    two-filter index ``{"input_types", "semantics", "capacity",
    "registered", "index"}`` where ``index[input_type][semantic]`` is
    the list of card slugs matching both filters. Capacity is always
    108; ``registered`` is how many cards the Pen actually holds.
    """
    index = {t: {s: [] for s in SEMANTIC_VOCABULARY}
             for t in CARD_INPUT_TYPES}
    registered = 0
    for card in (cards or []):
        itype = card.get("input_type")
        if itype not in CARD_INPUT_TYPES:
            raise ValueError("unknown card input type %r" % (itype,))
        for sem in card.get("semantics") or []:
            if sem not in SEMANTIC_VOCABULARY:
                raise ValueError("semantic %r is not in the 26-word "
                                 "closed vocabulary" % (sem,))
            index[itype][sem].append(str(card["slug"]))
        registered += 1
    return {"input_types": list(CARD_INPUT_TYPES),
            "semantics": list(SEMANTIC_VOCABULARY),
            "capacity": TAXONOMY_CARD_COUNT,
            "registered": registered,
            "index": index}


def taxonomy_lookup(index, input_type, semantic):
    """Card slugs for one (input type, semantic) pair of the index."""
    if input_type not in CARD_INPUT_TYPES:
        raise ValueError("unknown input type %r" % (input_type,))
    if semantic not in SEMANTIC_VOCABULARY:
        raise ValueError("semantic %r is not in the closed vocabulary"
                         % (semantic,))
    return list(index["index"][input_type][semantic])


def card_fidelity_ok(similarity):
    """Card-fidelity rule: similarity to the real card >= 0.55 passes."""
    return float(similarity) >= CARD_FIDELITY_MIN


# 12 frame-driven backdrops (6 light + 6 dark), zero random: every
# backdrop is a pure function of (name, t). Each entry: mode, base
# colour, accent colour, flow kind and flow speed (cycles per second).
BACKDROPS = {
    "pastel-mesh-flow": {"mode": "light", "base": (242, 236, 222),
                         "accent": (196, 148, 120), "flow": "mesh",
                         "speed": 0.05},
    "paper-grain": {"mode": "light", "base": (246, 244, 238),
                    "accent": (210, 200, 180), "flow": "grain",
                    "speed": 0.0},
    "dawn-wash": {"mode": "light", "base": (250, 228, 205),
                  "accent": (240, 160, 110), "flow": "gradient",
                  "speed": 0.03},
    "chalk-mist": {"mode": "light", "base": (232, 236, 230),
                   "accent": (170, 190, 175), "flow": "mesh",
                   "speed": 0.04},
    "linen-light": {"mode": "light", "base": (240, 238, 232),
                    "accent": (200, 195, 180), "flow": "grain",
                    "speed": 0.0},
    "sky-gradient": {"mode": "light", "base": (200, 220, 240),
                     "accent": (135, 180, 210), "flow": "gradient",
                     "speed": 0.02},
    "mesh-flow-dark": {"mode": "dark", "base": (18, 20, 28),
                       "accent": (90, 110, 160), "flow": "mesh",
                       "speed": 0.05},
    "night-slate": {"mode": "dark", "base": (28, 32, 40),
                    "accent": (70, 90, 110), "flow": "gradient",
                    "speed": 0.02},
    "charcoal-smoke": {"mode": "dark", "base": (24, 24, 26),
                       "accent": (90, 85, 80), "flow": "mesh",
                       "speed": 0.04},
    "deep-indigo": {"mode": "dark", "base": (20, 12, 63),
                    "accent": (60, 50, 120), "flow": "gradient",
                    "speed": 0.03},
    "ember-dark": {"mode": "dark", "base": (32, 18, 14),
                   "accent": (160, 70, 40), "flow": "mesh",
                   "speed": 0.05},
    "midnight-blue": {"mode": "dark", "base": (12, 16, 40),
                      "accent": (50, 80, 140), "flow": "gradient",
                      "speed": 0.02},
}


def backdrop_params(name):
    """A copy of one backdrop's parameter dict (KeyError if unknown)."""
    if name not in BACKDROPS:
        raise KeyError("unknown backdrop %r; known: %s"
                       % (name, ", ".join(sorted(BACKDROPS))))
    return dict(BACKDROPS[name])


def render_backdrop(name, t=0.0, size=(1080, 1920)):
    """Render a frame-driven backdrop as a PIL RGB image.

    Deterministic: the same (name, t) always gives the same pixels
    (no random); ``t`` drives the flow (mesh/gradient phase). Grain
    backdrops are static in time (speed 0).
    """
    params = backdrop_params(name)
    w, h = int(size[0]), int(size[1])
    base = np.array(params["base"], dtype=np.float64)
    accent = np.array(params["accent"], dtype=np.float64)
    yy, xx = np.mgrid[0:h, 0:w]
    nx = xx / max(w - 1, 1)
    ny = yy / max(h - 1, 1)
    flow = params["flow"]
    speed = params["speed"]
    if flow == "gradient":
        # Vertical gradient base -> accent, slowly breathing with t.
        mix = ny * (0.5 + 0.5 * math.sin(2 * math.pi * speed * t))
        field = mix[..., None]
    elif flow == "mesh":
        # Two drifting sine meshes blended into the accent.
        m1 = 0.5 + 0.5 * np.sin(2 * math.pi * (nx * 2 + speed * t)
                                + 3 * ny)
        m2 = 0.5 + 0.5 * np.sin(2 * math.pi * (ny * 3 - speed * t)
                                + 2 * nx)
        field = (0.5 * m1 + 0.5 * m2)[..., None] * 0.45
    else:  # grain: static mottling from a fixed seed
        rng = np.random.default_rng(7)
        field = rng.normal(0, 0.02, (h, w))[..., None]
    out = base * (1 - np.clip(field, 0, 1)) + accent * np.clip(field, 0, 1)
    if flow == "grain":
        out = base + field * 255.0 * 0.5
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


# Day / golden-hour look presets, with numbers.
DAY_PRESET = {"sun_elevation_deg": 55.0, "colour_temp_k": 5600,
              "key_intensity": 1.0, "sky": (135, 180, 210),
              "shadow_lift": 0.12, "warmth": 0.0}
GOLDEN_PRESET = {"sun_elevation_deg": 8.0, "colour_temp_k": 3200,
                 "key_intensity": 0.85, "sky": (250, 190, 120),
                 "shadow_lift": 0.05, "warmth": 0.35}
LOOK_PRESETS = {"day": DAY_PRESET, "golden": GOLDEN_PRESET}


def look_preset(name):
    """A copy of a day/golden look preset (KeyError if unknown)."""
    if name not in LOOK_PRESETS:
        raise KeyError("unknown look preset %r; known: %s"
                       % (name, ", ".join(sorted(LOOK_PRESETS))))
    return dict(LOOK_PRESETS[name])


# C / B / gilt look specs (promo-film-looks family: glass + aurum).
# C = clean glass, B = bold contrast, gilt = gold/aurum.
LOOK_SPECS = {
    "C": {"name": "clean-glass", "contrast": 1.05, "saturation": 0.95,
          "warmth": 0.0, "vignette": 0.10, "grain": 0.0,
          "highlight": (255, 255, 255)},
    "B": {"name": "bold-contrast", "contrast": 1.25, "saturation": 1.10,
          "warmth": 0.05, "vignette": 0.25, "grain": 0.02,
          "highlight": (240, 240, 235)},
    "gilt": {"name": "aurum-gold", "contrast": 1.10, "saturation": 1.05,
             "warmth": 0.30, "vignette": 0.15, "grain": 0.01,
             "highlight": (255, 215, 130)},
}


def look_spec(name):
    """A copy of one C/B/gilt look spec (KeyError if unknown)."""
    if name not in LOOK_SPECS:
        raise KeyError("unknown look spec %r; known: %s"
                       % (name, ", ".join(sorted(LOOK_SPECS))))
    return dict(LOOK_SPECS[name])


# Eight theme frames for single-video shots (one style per film; no
# bare video, no fake player). Each: border, radius, matte colour,
# caption strip.
THEME_FRAMES = {
    "retro-browser": {"border_px": 10, "radius": 12,
                      "matte": (230, 230, 225), "caption": True,
                      "chrome": "browser-bar"},
    "magazine": {"border_px": 24, "radius": 0,
                 "matte": (250, 248, 242), "caption": True,
                 "chrome": "masthead-rule"},
    "35mm-film": {"border_px": 16, "radius": 4,
                  "matte": (20, 20, 22), "caption": False,
                  "chrome": "sprocket-holes"},
    "polaroid": {"border_px": 28, "radius": 2,
                 "matte": (250, 250, 246), "caption": True,
                 "chrome": "thick-bottom"},
    "blueprint": {"border_px": 8, "radius": 0,
                  "matte": (30, 70, 130), "caption": True,
                  "chrome": "grid-lines"},
    "notebook": {"border_px": 14, "radius": 6,
                 "matte": (245, 240, 220), "caption": False,
                 "chrome": "spiral-binding"},
    "postage": {"border_px": 18, "radius": 0,
                "matte": (240, 235, 220), "caption": False,
                "chrome": "perforation"},
    "double-hairline": {"border_px": 6, "radius": 0,
                        "matte": (250, 250, 250), "caption": False,
                        "chrome": "double-rule"},
}


def theme_frame(name):
    """A copy of one theme-frame spec (KeyError if unknown)."""
    if name not in THEME_FRAMES:
        raise KeyError("unknown theme frame %r; known: %s"
                       % (name, ", ".join(sorted(THEME_FRAMES))))
    return dict(THEME_FRAMES[name])


def frame_image(img, style_name):
    """Wrap *img* in a theme frame: matte border + caption strip.

    Returns a new PIL RGB image, larger than the input by twice the
    border (plus a caption strip for styles that have one). The
    picture itself is untouched — only the frame is added.
    """
    spec = theme_frame(style_name)
    img = img.convert("RGB")
    w, h = img.size
    b = spec["border_px"]
    caption_h = 64 if spec["caption"] else 0
    if spec["chrome"] == "thick-bottom":
        caption_h = 96
    out = Image.new("RGB", (w + 2 * b, h + 2 * b + caption_h),
                    spec["matte"])
    out.paste(img, (b, b))
    d = ImageDraw.Draw(out)
    if spec["chrome"] == "double-rule":
        d.rectangle([2, 2, w + 2 * b - 3, h + 2 * b + caption_h - 3],
                    outline=(30, 30, 30), width=1)
        d.rectangle([b - 3, b - 3, w + b + 2, h + b + 2],
                    outline=(30, 30, 30), width=1)
    return out


# Seven drawn styles as parameter sets (not image recipes): the
# mark-making numbers a renderer uses for each style.
DRAWN_STYLES = {
    "cut-paper": {"edge": "torn", "layers": 5, "shadow_px": 6,
                  "palette": "flat", "texture": "paper"},
    "crosshatch": {"line_spacing_px": 4, "angles_deg": (0, 45, 90, 135),
                   "ink": (25, 25, 30), "layers": 3},
    "riso": {"misregister_px": 2, "ink": "fluorescent",
             "grain": 0.08, "layers": 2, "palette": "two-colour",
             # measured riso-windowseat spec (see riso_plan): halftone
             # 4.5 px at 1080 wide, per-ink screen angles, warm-cream
             # paper, darks are overprints — never pure black.
             "halftone_px": 4.5, "screen_angles_deg": (15.0, 75.0),
             "paper": "warm-cream", "no_pure_black": True},
    "sketchbook": {"line_wobble_px": 1.5, "paper": "cream",
                   "pencil_grey": (90, 90, 95), "eraser_marks": True},
    "math": {"grid": True, "axis": True, "line": "precise",
             "ink": (20, 40, 90), "labels": "typeset"},
    "pixel": {"pixel_size": 8, "palette": "limited-16",
              "dither": True, "outline": "none"},
    "isometric": {"angle_deg": 30.0, "depth": True, "grid": "iso",
                  "palette": "flat", "shadow_px": 4},
}


def drawn_style_params(name):
    """A copy of one drawn style's parameter set (KeyError if unknown)."""
    if name not in DRAWN_STYLES:
        raise KeyError("unknown drawn style %r; known: %s"
                       % (name, ", ".join(sorted(DRAWN_STYLES))))
    return dict(DRAWN_STYLES[name])


# Style-as-plugin registry: name -> {"kind", "params", "apply"}.
# "image" styles carry a callable (the four recipes above); "parameter"
# and "backdrop" styles carry params only and are rendered by the
# caller's own code. Registering never overwrites an existing style.
STYLE_REGISTRY = {}


def register_style(name, kind, params=None, apply=None):
    """Register a style plugin. Raises ValueError on a duplicate name
    or an unknown kind (``image`` / ``parameter`` / ``backdrop``)."""
    if name in STYLE_REGISTRY:
        raise ValueError("style %r is already registered" % (name,))
    if kind not in ("image", "parameter", "backdrop"):
        raise ValueError("unknown style kind %r" % (kind,))
    STYLE_REGISTRY[name] = {"kind": kind, "params": dict(params or {}),
                            "apply": apply}
    return dict(STYLE_REGISTRY[name])


def get_registered_style(name):
    """A registered style entry (KeyError if unknown)."""
    if name not in STYLE_REGISTRY:
        raise KeyError("style %r is not registered; known: %s"
                       % (name, ", ".join(sorted(STYLE_REGISTRY))))
    return STYLE_REGISTRY[name]


def list_registered_styles(kind=None):
    """Registered style names, optionally filtered by kind."""
    names = [n for n, e in STYLE_REGISTRY.items()
             if kind is None or e["kind"] == kind]
    return sorted(names)


def apply_registered_style(name, img, **kw):
    """Apply a registered ``image`` style to *img*.

    Raises ValueError for a parameter/backdrop style (those have no
    pixel recipe — use their ``params`` instead).
    """
    entry = get_registered_style(name)
    if entry["kind"] != "image" or entry["apply"] is None:
        raise ValueError("style %r is a %s style with no pixel recipe"
                         % (name, entry["kind"]))
    return entry["apply"](img, **kw)


# Seed the registry with the Pen's own styles (image recipes, the
# seven drawn parameter styles, and the twelve backdrops).
for _name, _fn in STYLES.items():
    register_style(_name, "image", {}, _fn)
for _name, _params in DRAWN_STYLES.items():
    register_style(_name, "parameter", _params)
for _name, _params in BACKDROPS.items():
    register_style("backdrop:" + _name, "backdrop", _params)


def apply_style(name, img, **kw):
    """Apply a named film style. Raises ValueError for unknown names."""
    if name not in STYLES:
        raise ValueError("unknown style %r; known: %s"
                         % (name, ", ".join(sorted(STYLES))))
    return STYLES[name](img, **kw)


# ---------------------------------------------------------------------------
# 39-STYLE CROSSWALK (animation-styles model, MIT — model + style
# names only, no code copied). The studied repo redraws one 5-second
# film in 39 code-drawn styles across 10 families; this table maps
# every one of those 39 onto what the Pen can actually render today:
#   covered — the Pen renders the style (an image recipe, a drawn
#             parameter set, a module, or a planner in this file or
#             film_pipeline.py);
#   partial — a related Pen renderer covers the technique in part
#             (a frame, a parameter set, or a rule), not the whole
#             look;
#   new     — nothing in the Pen renders it. A name in a prompt list,
#             a lesson word, or an atlas-index entry is NOT coverage:
#             style_atlas_index.py indexes names only, by its own
#             docstring, and prompts_v28.py holds prompt text, not
#             renderers.
# Counts: 9 covered / 11 partial / 19 new (39 total), each grounded
# by a grep over the engine at build time (2026-12-09). A film picks
# its styles from this catalogue; a new style ships only with a
# written recipe note (how the Pen will draw it), and the one primary
# style must be declared.
# ---------------------------------------------------------------------------

ANIMATION_STYLE_FAMILIES = (
    "drawn on a board", "hand-drawn and painted", "cartoon",
    "paper and puppets", "print and craft", "graphic and explainer",
    "3D look", "cinema eras", "screens and science", "abstract",
)

# slug -> {"family", "name", "status", "pen_source", "note"}.
# pen_source names the Pen code that renders the style (or the
# nearest related code for a partial/new style); None means nothing
# in the Pen touches the style at all.
ANIMATION_STYLES_39 = {
    "whiteboard": {"family": "drawn on a board", "name": "Whiteboard",
                   "status": "covered", "pen_source": "whiteboard_doodle.py",
                   "note": "draw-script module: one drawable idea per scene"},
    "chalkboard": {"family": "drawn on a board", "name": "Chalkboard",
                   "status": "covered",
                   "pen_source": "film_styles.STYLES['chalkboard']",
                   "note": "image recipe in this module"},
    "notepad-doodle": {"family": "drawn on a board",
                       "name": "Notepad doodle", "status": "partial",
                       "pen_source": "film_styles.THEME_FRAMES['notebook']"
                       " + DRAWN_STYLES['sketchbook']",
                       "note": "notebook frame + sketchbook params; "
                               "no notepad-doodle draw recipe"},
    "blueprint": {"family": "drawn on a board", "name": "Blueprint",
                  "status": "partial",
                  "pen_source": "film_styles.THEME_FRAMES['blueprint']",
                  "note": "frame only; no blueprint draw recipe"},
    "pencil-sketch": {"family": "hand-drawn and painted",
                      "name": "Pencil sketch", "status": "covered",
                      "pen_source": "film_pipeline._HANDDRAW_STYLES['pencil']",
                      "note": "hand-draw params + renderer "
                              "(handdraw_narration_plan)"},
    "urban-sketch": {"family": "hand-drawn and painted",
                     "name": "Urban sketch", "status": "partial",
                     "pen_source": "film_pipeline._HANDDRAW_STYLES "
                     "pencil/ink_sketch",
                     "note": "pencil + ink-sketch params render the "
                             "sketch; no dedicated urban recipe"},
    "crayon-book": {"family": "hand-drawn and painted",
                    "name": "Crayon book", "status": "covered",
                    "pen_source": "film_pipeline._HANDDRAW_STYLES['crayon']",
                    "note": "hand-draw params + renderer"},
    "watercolour": {"family": "hand-drawn and painted",
                    "name": "Watercolour", "status": "covered",
                    "pen_source": "film_styles.STYLES['watercolor']",
                    "note": "image recipe in this module"},
    "one-line": {"family": "hand-drawn and painted", "name": "One line",
                 "status": "new", "pen_source": None,
                 "note": "no one-line drawing renderer (the 'one_line' "
                         "hits are guidance-spec text fields)"},
    "cel-line-boil": {"family": "hand-drawn and painted",
                      "name": "Cel line boil", "status": "partial",
                      "pen_source": "film_pipeline crosshatch branch",
                      "note": "the ink line boils on 2s in the "
                              "crosshatch renderer; no dedicated "
                              "cel-boil style"},
    "flat-vector": {"family": "cartoon", "name": "Flat vector",
                    "status": "partial",
                    "pen_source": "DRAWN_STYLES cut-paper/isometric flat "
                    "palettes + prompts_v28 flat-vector prompt entry",
                    "note": "flat colour exists as a palette; "
                            "no flat-vector renderer"},
    "80s-cel-anime": {"family": "cartoon", "name": "80s cel anime",
                      "status": "new", "pen_source": None,
                      "note": "nothing in the Pen"},
    "stick-figure": {"family": "cartoon", "name": "Stick figure",
                     "status": "covered",
                     "pen_source": "whiteboard_doodle.py 'stick' drawable",
                     "note": "drawable kind in the whiteboard module"},
    "cut-out-collage": {"family": "paper and puppets",
                        "name": "Cut-out collage", "status": "partial",
                        "pen_source": "DRAWN_STYLES['cut-paper']",
                        "note": "torn-edge + layers params; collage "
                                "assembly is not a recipe"},
    "red-papercut": {"family": "paper and puppets",
                     "name": "Red papercut", "status": "new",
                     "pen_source": None,
                     "note": "nearest: DRAWN_STYLES['cut-paper'] — a "
                             "different craft (folded cut vs torn collage)"},
    "paper-pop-up": {"family": "paper and puppets",
                     "name": "Paper pop-up", "status": "new",
                     "pen_source": None, "note": "nothing in the Pen"},
    "shadow-puppet": {"family": "paper and puppets",
                      "name": "Shadow puppet", "status": "new",
                      "pen_source": None,
                      "note": "style_atlas_index entry 3 is index-only, "
                              "not a renderer"},
    "woodcut": {"family": "print and craft", "name": "Woodcut",
                "status": "partial",
                "pen_source": "living_pen/creative_recipes.py 'woodcut'",
                "note": "recipe tuple (parchment/toon palette); "
                        "no dedicated woodcut renderer"},
    "engraving": {"family": "print and craft", "name": "Engraving",
                  "status": "new", "pen_source": None,
                  "note": "only the word in a Blender scene label"},
    "silkscreen-poster": {"family": "print and craft",
                          "name": "Silkscreen poster", "status": "partial",
                          "pen_source": "film_styles riso print params",
                          "note": "riso two-colour print covers the print "
                                  "half; atlas entry 80 is index-only"},
    "ukiyo-e": {"family": "print and craft", "name": "Ukiyo-e",
                "status": "covered",
                "pen_source": "film_styles.STYLES['ukiyoe']",
                "note": "image recipe in this module"},
    "art-deco": {"family": "print and craft", "name": "Art deco",
                 "status": "new", "pen_source": None,
                 "note": "only a style word in pen_director.py + atlas "
                         "entry 51 (index-only)"},
    "stained-glass": {"family": "print and craft",
                      "name": "Stained glass", "status": "new",
                      "pen_source": None,
                      "note": "atlas 'Cathedral Glass' entry 25 is "
                              "index-only"},
    "memphis-diorama": {"family": "graphic and explainer",
                        "name": "Memphis diorama", "status": "new",
                        "pen_source": None,
                        "note": "atlas entry 67 index-only"},
    "sticker-explainer": {"family": "graphic and explainer",
                           "name": "Sticker explainer", "status": "new",
                           "pen_source": None, "note": "nothing in the Pen"},
    "math-diagram": {"family": "graphic and explainer",
                     "name": "Math diagram", "status": "covered",
                     "pen_source": "DRAWN_STYLES['math'] + film_pipeline "
                     "math branch",
                     "note": "grid/axis/precise-line params + renderer"},
    "low-poly-island": {"family": "3D look", "name": "Low-poly island",
                        "status": "new", "pen_source": None,
                        "note": "atlas entry 40 index-only + a low-poly "
                                "prompt entry in prompts_v28 (no renderer)"},
    "brick-toy": {"family": "3D look", "name": "Brick toy",
                  "status": "new", "pen_source": None,
                  "note": "nothing in the Pen"},
    "glass-product": {"family": "3D look", "name": "Glass product",
                      "status": "partial",
                      "pen_source": "LOOK_SPECS['C'] clean-glass",
                      "note": "a colour grade only; no glass renderer"},
    "claymation": {"family": "3D look", "name": "Claymation",
                   "status": "new", "pen_source": None,
                   "note": "atlas entry 18 index-only"},
    "lidar-survey": {"family": "3D look", "name": "Lidar survey",
                     "status": "new", "pen_source": None,
                     "note": "nothing in the Pen"},
    "silent-film": {"family": "cinema eras", "name": "Silent film",
                    "status": "partial",
                    "pen_source": "film_pipeline.newsreel_plan + "
                    "THEME_FRAMES['35mm-film']",
                    "note": "newsreel planner + 35mm frame; no "
                            "silent-film treatment"},
    "newsreel": {"family": "cinema eras", "name": "Newsreel",
                 "status": "covered",
                 "pen_source": "film_pipeline.newsreel_plan",
                 "note": "old-newsreel piece planner"},
    "pixel-art-rpg": {"family": "screens and science",
                      "name": "Pixel art RPG", "status": "partial",
                      "pen_source": "DRAWN_STYLES['pixel'] + film_pipeline "
                      "pixel branch",
                      "note": "pixel params + renderer; no RPG "
                              "game-screen treatment"},
    "microscope": {"family": "screens and science", "name": "Microscope",
                   "status": "new", "pen_source": None,
                   "note": "nothing in the Pen"},
    "hologram-hud": {"family": "screens and science",
                     "name": "Hologram HUD", "status": "new",
                     "pen_source": None,
                     "note": "'hologram' is only a priced element kind "
                             "in demo_film_check, not a look"},
    "circuit-board": {"family": "screens and science",
                      "name": "Circuit board", "status": "new",
                      "pen_source": None, "note": "nothing in the Pen"},
    "liquid-motion": {"family": "abstract", "name": "Liquid motion",
                      "status": "new", "pen_source": None,
                      "note": "nothing in the Pen"},
    "generative-abstract": {"family": "abstract",
                            "name": "Generative abstract",
                            "status": "new", "pen_source": None,
                            "note": "nothing in the Pen"},
}
ANIMATION_STYLE_SLUGS = tuple(ANIMATION_STYLES_39)
ANIMATION_STYLE_COUNT = 39


def style_crosswalk_coverage():
    """Catalogue totals + per-family breakdown, derived from the table.

    Returns ``{"total", "covered", "partial", "new", "by_family"}``
    where ``by_family[family]`` is ``{"covered", "partial", "new",
    "styles"}``. The counts are computed from
    ``ANIMATION_STYLES_39`` every call, never stored.
    """
    by_family = {}
    for family in ANIMATION_STYLE_FAMILIES:
        by_family[family] = {"covered": 0, "partial": 0, "new": 0,
                             "styles": []}
    totals = {"covered": 0, "partial": 0, "new": 0}
    for slug, entry in ANIMATION_STYLES_39.items():
        status = entry["status"]
        totals[status] += 1
        by_family[entry["family"]][status] += 1
        by_family[entry["family"]]["styles"].append(slug)
    return {"total": len(ANIMATION_STYLES_39),
            "covered": totals["covered"], "partial": totals["partial"],
            "new": totals["new"], "by_family": by_family}


def _style_crosswalk_normalise(styles, primary, recipes):
    if isinstance(styles, str) or not isinstance(styles, (list, tuple)):
        raise ValueError("styles must be a list of style slugs")
    rows = []
    for slug in styles:
        if not isinstance(slug, str) or not slug.strip():
            raise ValueError(
                "every style must be a non-empty slug string")
        rows.append(slug.strip())
    if primary is not None and (not isinstance(primary, str)
                                or not primary.strip()):
        raise ValueError("primary must be a style slug or None")
    primary = primary.strip() if isinstance(primary, str) else None
    if recipes is None:
        recipes = {}
    if not isinstance(recipes, dict):
        raise ValueError("recipes must be a dict slug -> recipe note")
    clean = {}
    for key, value in recipes.items():
        if not isinstance(key, str) or not isinstance(value, str):
            raise ValueError(
                "recipes must map slug strings to note strings")
        clean[key.strip()] = value
    return rows, primary, clean


def _style_crosswalk_findings(styles, primary, recipes):
    findings = []

    def add(severity, code, message, hint=""):
        findings.append({"severity": severity, "code": code,
                         "message": message, "hint": hint})

    if not styles:
        add("error", "style-crosswalk-empty",
            "no styles: pick at least one of the 39",
            "pick the film's primary style from ANIMATION_STYLES_39")
        return findings
    for slug in styles:
        if slug not in ANIMATION_STYLES_39:
            add("error", "style-crosswalk-unknown-style",
                "unknown style %r" % slug,
                "rename it to one of the 39 catalogue slugs or drop it")
    seen = set()
    for slug in styles:
        if slug in seen:
            add("error", "style-crosswalk-duplicate-style",
                "style %r is listed %d times"
                % (slug, styles.count(slug)),
                "list each style once")
        seen.add(slug)
    if primary is None:
        add("error", "style-crosswalk-no-primary",
            "no primary style declared",
            "name the film's one primary style")
    elif primary not in styles:
        add("error", "style-crosswalk-primary-not-listed",
            "primary style %r is not in the film's styles" % primary,
            "add the primary to styles or pick a listed one")
    for slug in dict.fromkeys(styles):
        entry = ANIMATION_STYLES_39.get(slug)
        if entry is None:
            continue
        if entry["status"] == "new" \
                and not (recipes.get(slug) or "").strip():
            add("error", "style-crosswalk-new-no-recipe",
                "new style %r has no recipe" % slug,
                "write one line saying how the Pen will draw %r, "
                "or drop it" % slug)
    if primary in ANIMATION_STYLES_39:
        status = ANIMATION_STYLES_39[primary]["status"]
        if status == "partial":
            add("warning", "style-crosswalk-primary-partial",
                "primary style %r is partial" % primary,
                "the Pen renders only part of this look; finish the "
                "renderer or pick a covered primary")
        elif status == "new":
            add("warning", "style-crosswalk-primary-new",
                "primary style %r is new" % primary,
                "the Pen has no renderer for it yet; the recipe note "
                "is a promise, not a renderer — build it before "
                "the shoot")
    return findings


def style_crosswalk_plan(styles, primary=None, recipes=None):
    """Plan a film's styles on the 39-style crosswalk.

    ``styles`` is the film's list of catalogue slugs (at least one);
    ``primary`` is the one primary style (must be listed);
    ``recipes`` maps each *new* style the film uses to a one-line
    recipe note saying how the Pen will draw it. The plan derives
    the findings: every style is one of the 39, each appears once,
    the primary is declared and listed, every new style carries a
    recipe note, and a partial or new primary is flagged as a
    warning. Errors block shipping.
    """
    rows, primary, clean = _style_crosswalk_normalise(
        styles, primary, recipes)
    findings = _style_crosswalk_findings(rows, primary, clean)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    return {"kind": "style_crosswalk", "styles": rows,
            "primary": primary, "recipes": clean,
            "findings": findings, "errors": errors,
            "warnings": warnings, "ok": errors == 0}


def style_crosswalk_check(plan):
    """Validate a :func:`style_crosswalk_plan` dict; findings are
    re-derived from the stored styles, primary and recipes, never
    trusted from the plan's own findings list."""
    if not isinstance(plan, dict) \
            or plan.get("kind") != "style_crosswalk":
        raise ValueError("not a style_crosswalk_plan dict")
    rows, primary, clean = _style_crosswalk_normalise(
        plan.get("styles", ()), plan.get("primary"),
        plan.get("recipes"))
    findings = _style_crosswalk_findings(rows, primary, clean)
    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    chosen = {"covered": [], "partial": [], "new": []}
    for slug in dict.fromkeys(rows):
        entry = ANIMATION_STYLES_39.get(slug)
        if entry is not None:
            chosen[entry["status"]].append(slug)
    return {"ok": errors == 0, "errors": errors, "warnings": warnings,
            "findings": findings, "styles": rows, "primary": primary,
            "coverage": style_crosswalk_coverage(), "chosen": chosen}


def style_crosswalk_report(plan):
    """Check result + per-code counts for one crosswalk plan."""
    result = style_crosswalk_check(plan)
    by_code = {}
    for f in result["findings"]:
        by_code[f["code"]] = by_code.get(f["code"], 0) + 1
    result["by_code"] = by_code
    result["text"] = style_crosswalk_text(plan)
    return result


def style_crosswalk_text(plan):
    """One-line summary + one line per finding."""
    result = style_crosswalk_check(plan)
    coverage = result["coverage"]
    lines = ["style crosswalk: %d style(s) — %d covered, %d partial, "
             "%d new (catalogue %d covered / %d partial / %d new "
             "of 39), %d error(s), %d warning(s) — %s"
             % (len(result["styles"]),
                len(result["chosen"]["covered"]),
                len(result["chosen"]["partial"]),
                len(result["chosen"]["new"]),
                coverage["covered"], coverage["partial"],
                coverage["new"], result["errors"], result["warnings"],
                "SHIPS" if result["ok"] else "BLOCKED")]
    for f in result["findings"]:
        lines.append("[%s] %s" % (f["code"], f["message"]))
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# GUIDANCE-SPEC: a style as a 12-section text spec (lumreels model, MIT —
# model only, no code copied). A spec is a plain dict: frontmatter + the
# 12 sections below. `build_guidance_spec` validates it (never guesses:
# a missing or out-of-range field raises ValueError naming the
# section); `guidance_spec_check` returns the same verdicts without
# raising; `guidance_spec_text` renders it as GUIDANCE-SPEC.md
# markdown; `guidance_spec_report` is the one-call verdict + render.
# ---------------------------------------------------------------------------

GUIDANCE_SPEC_CATEGORIES = ("faceless", "ads", "multi-style")
GUIDANCE_SPEC_TECHNIQUES = ("svg", "dom", "canvas2d", "webgl-shader",
                            "three")
GUIDANCE_SPEC_SECTIONS = (
    "One line",
    "Fits which content",
    "Content slots",
    "Visual style",
    "Layout",
    "Timeline",
    "Motion rules",
    "How to build in code",
    "Sound",
    "When content runs longer than 8 s",
    "Don'ts",
    "Self-check",
)
# Words the format forbids in descriptive prose: every rule must be
# checkable on a frame ("title 2 lines, line 2 has 1 gold phrase"),
# never a vague adjective.
GUIDANCE_SPEC_VAGUE_WORDS = ("beautiful", "modern", "nice", "amazing",
                             "stunning", "gorgeous")
GUIDANCE_SPEC_LINE_MIN = 80
GUIDANCE_SPEC_LINE_MAX = 160


def _gs_number(value):
    """True for a real number (bools are not numbers here)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _gs_str_list(value):
    """True for a list of non-empty strings."""
    return (isinstance(value, list) and
            all(isinstance(v, str) and v.strip() for v in value))


def _gs_vague_word(text):
    """The first forbidden vague word in *text*, or None."""
    for word in GUIDANCE_SPEC_VAGUE_WORDS:
        if re.search(r"\b%s\b" % re.escape(word), text, re.IGNORECASE):
            return word
    return None


def _gs_check_vague(errors, where, text):
    word = _gs_vague_word(text)
    if word is not None:
        errors.append("%s uses vague word %r — say what is seen with "
                      "measurements instead" % (where, word))


def guidance_spec_check(spec):
    """Validate a guidance-spec dict without raising.

    Returns {"ok", "errors", "warnings", "line_count", "sections",
    "hook_s", "climax_s", "end_frame_s", "duration_s"}. Hard rules
    come from the studied format: 12 sections present, frontmatter
    enums/ranges, fits 3–5 / doesn't-fit 1–2, slots with required flag
    + limits + neutral example, palette hexes, layout zones inside the
    frame, timeline from 0.0 covering the duration with a hook in 0–1 s
    a climax and an end frame, a new element at least every
    ``new_element_every_s``, don'ts 3–6, self-check 5–8 yes/no
    questions, no vague adjectives. The 80–160 rendered-line rule is
    a warning, not an error.
    """
    errors = []
    warnings = []
    hook_s = climax_s = end_frame_s = None
    duration_s = None
    if not isinstance(spec, dict):
        return {"ok": False, "errors": ["guidance spec must be a dict"],
                "warnings": [], "line_count": None, "sections": 0,
                "hook_s": None, "climax_s": None, "end_frame_s": None,
                "duration_s": None}
    for key in ("frontmatter", "one_line", "fits", "doesnt_fit", "slots",
                "visual", "layout", "timeline", "motion", "build",
                "sound", "long_content", "donts", "self_check"):
        if key not in spec:
            errors.append("missing section %r" % key)

    fm = spec.get("frontmatter")
    if isinstance(fm, dict):
        if not (isinstance(fm.get("id"), str) and
                re.match(r"^[a-z0-9][a-z0-9-]*$", fm["id"] or "")):
            errors.append("frontmatter.id must be a non-empty slug "
                          "(lowercase letters, digits, dashes)")
        if not (isinstance(fm.get("title"), str) and fm["title"].strip()):
            errors.append("frontmatter.title must be a non-empty string")
        if fm.get("category") not in GUIDANCE_SPEC_CATEGORIES:
            errors.append("frontmatter.category must be one of %s"
                          % (", ".join(GUIDANCE_SPEC_CATEGORIES),))
        if not (isinstance(fm.get("genre"), str) and fm["genre"].strip()):
            errors.append("frontmatter.genre must be a non-empty string")
        if fm.get("technique") not in GUIDANCE_SPEC_TECHNIQUES:
            errors.append("frontmatter.technique must be one of %s"
                          % (", ".join(GUIDANCE_SPEC_TECHNIQUES),))
        diff = fm.get("difficulty")
        if type(diff) is not int or not 1 <= diff <= 5:
            errors.append("frontmatter.difficulty must be an integer "
                          "1–5")
        aspect = fm.get("aspect")
        if not (isinstance(aspect, str) and
                re.match(r"^([1-9][0-9]*):([1-9][0-9]*)$",
                         aspect or "")):
            errors.append("frontmatter.aspect must be 'W:H' with "
                          "positive integers (e.g. '9:16')")
        duration_s = fm.get("duration_s")
        if not _gs_number(duration_s) or duration_s <= 0:
            errors.append("frontmatter.duration_s must be a number > 0")
            duration_s = None
        if not isinstance(fm.get("narration"), bool):
            errors.append("frontmatter.narration must be true/false")
    elif "frontmatter" in spec:
        errors.append("frontmatter must be a dict")

    one_line = spec.get("one_line")
    if not (isinstance(one_line, str) and one_line.strip()):
        errors.append("section 1 (one line) must be a non-empty string")
    elif one_line is not None:
        _gs_check_vague(errors, "section 1 (one line)", one_line)

    for key, lo, hi, label in (("fits", 3, 5, "section 2 (fits)"),
                               ("doesnt_fit", 1, 2,
                                "section 2 (doesn't fit)")):
        value = spec.get(key)
        if not _gs_str_list(value):
            errors.append("%s must be a list of non-empty strings"
                          % label)
        elif not lo <= len(value) <= hi:
            errors.append("%s must have %d–%d entries, got %d"
                          % (label, lo, hi, len(value)))

    slots = spec.get("slots")
    if not isinstance(slots, list) or not slots:
        errors.append("section 3 (slots) must be a non-empty list")
    else:
        for i, slot in enumerate(slots):
            where = "section 3 slot %d" % i
            if not isinstance(slot, dict):
                errors.append("%s must be a dict" % where)
                continue
            for field in ("name", "limits", "type", "example"):
                if not (isinstance(slot.get(field), str) and
                        slot[field].strip()):
                    errors.append("%s needs a non-empty %r"
                                  % (where, field))
            if not isinstance(slot.get("required"), bool):
                errors.append("%s needs required true/false" % where)

    visual = spec.get("visual")
    if isinstance(visual, dict):
        palette = visual.get("palette")
        if not isinstance(palette, list) or len(palette) < 2:
            errors.append("section 4 (visual) palette needs at least "
                          "2 entries")
        else:
            for i, ink in enumerate(palette):
                where = "section 4 palette %d" % i
                if not isinstance(ink, dict):
                    errors.append("%s must be a dict" % where)
                    continue
                if not (isinstance(ink.get("hex"), str) and
                        re.match(r"^#[0-9A-Fa-f]{6}$",
                                 ink["hex"] or "")):
                    errors.append("%s needs a #RRGGBB hex" % where)
                if not (isinstance(ink.get("role"), str) and
                        ink["role"].strip()):
                    errors.append("%s needs a non-empty role" % where)
        if not (isinstance(visual.get("font"), str) and
                visual["font"].strip()):
            errors.append("section 4 (visual) font must be a "
                          "non-empty string")
        for field in ("texture", "line", "light", "depth"):
            value = visual.get(field)
            if not (isinstance(value, str) and value.strip()):
                errors.append("section 4 (visual) %s must be a "
                              "non-empty string" % field)
            elif value is not None:
                _gs_check_vague(errors, "section 4 (visual) %s" % field,
                                value)
        grain = visual.get("grain")
        if not _gs_number(grain) or not 0 <= grain <= 1:
            errors.append("section 4 (visual) grain must be a number "
                          "0–1")
    elif "visual" in spec:
        errors.append("visual must be a dict")

    layout = spec.get("layout")
    if isinstance(layout, dict):
        zones = layout.get("zones")
        if not isinstance(zones, list) or not zones:
            errors.append("section 5 (layout) zones must be a "
                          "non-empty list")
        else:
            for i, zone in enumerate(zones):
                where = "section 5 zone %d" % i
                if not isinstance(zone, dict):
                    errors.append("%s must be a dict" % where)
                    continue
                if not (isinstance(zone.get("name"), str) and
                        zone["name"].strip()):
                    errors.append("%s needs a non-empty name" % where)
                nums = {k: zone.get(k) for k in
                        ("x_pct", "y_pct", "w_pct", "h_pct")}
                if not all(_gs_number(v) for v in nums.values()):
                    errors.append("%s needs numeric x/y/w/h "
                                  "percentages" % where)
                    continue
                if not (0 <= nums["x_pct"] and 0 <= nums["y_pct"] and
                        nums["w_pct"] > 0 and nums["h_pct"] > 0):
                    errors.append("%s needs x/y >= 0 and w/h > 0"
                                  % where)
                elif (nums["x_pct"] + nums["w_pct"] > 100 or
                        nums["y_pct"] + nums["h_pct"] > 100):
                    errors.append("%s leaves the 100%% x 100%% frame"
                                  % where)
        margins = layout.get("safe_margins")
        if not isinstance(margins, dict):
            errors.append("section 5 (layout) safe_margins must be a "
                          "dict")
        else:
            vals = {}
            for side in ("top", "bottom", "left", "right"):
                value = margins.get(side)
                if not _gs_number(value) or not 0 <= value <= 50:
                    errors.append("section 5 safe_margins.%s must be "
                                  "a number 0–50" % side)
                else:
                    vals[side] = value
            if len(vals) == 4:
                if vals["top"] + vals["bottom"] >= 100:
                    errors.append("section 5 safe margins top+bottom "
                                  "must be < 100")
                if vals["left"] + vals["right"] >= 100:
                    errors.append("section 5 safe margins left+right "
                                  "must be < 100")
    elif "layout" in spec:
        errors.append("layout must be a dict")

    motion = spec.get("motion")
    every_s = None
    if isinstance(motion, dict):
        every_s = motion.get("new_element_every_s")
        if not _gs_number(every_s) or every_s <= 0:
            errors.append("section 7 (motion) new_element_every_s "
                          "must be a number > 0")
            every_s = None
        for field in ("signature_easing", "background_motion", "camera",
                      "never_stands_still"):
            value = motion.get(field)
            if not (isinstance(value, str) and value.strip()):
                errors.append("section 7 (motion) %s must be a "
                              "non-empty string" % field)
            elif value is not None:
                _gs_check_vague(errors, "section 7 (motion) %s" % field,
                                value)
    elif "motion" in spec:
        errors.append("motion must be a dict")

    timeline = spec.get("timeline")
    if not isinstance(timeline, list) or not timeline:
        errors.append("section 6 (timeline) must be a non-empty list")
    else:
        seconds = []
        for i, row in enumerate(timeline):
            where = "section 6 row %d" % i
            if not isinstance(row, dict):
                errors.append("%s must be a dict" % where)
                continue
            second = row.get("second")
            if not _gs_number(second) or second < 0:
                errors.append("%s needs second >= 0" % where)
                continue
            seconds.append(second)
            for field in ("what", "element_in", "element_out", "easing"):
                if not (isinstance(row.get(field), str) and
                        row[field].strip()):
                    errors.append("%s needs a non-empty %r"
                                  % (where, field))
            length = row.get("length_s")
            if not _gs_number(length) or length <= 0:
                errors.append("%s needs length_s > 0" % where)
            for flag in ("hook", "climax", "end_frame"):
                if flag in row and not isinstance(row[flag], bool):
                    errors.append("%s flag %r must be true/false"
                                  % (where, flag))
            if row.get("hook") is True and second <= 1.0:
                hook_s = second
            if row.get("climax") is True and climax_s is None:
                climax_s = second
            if row.get("end_frame") is True and end_frame_s is None:
                end_frame_s = second
        if seconds:
            if seconds != sorted(seconds):
                errors.append("section 6 rows must be in ascending "
                              "second order")
            if seconds[0] != 0.0:
                errors.append("section 6 must start at 0.0 s")
            if hook_s is None:
                errors.append("section 6 needs a hook row in 0–1 s")
            if climax_s is None:
                errors.append("section 6 needs a climax row")
            if end_frame_s is None:
                errors.append("section 6 needs an end-frame row")
            else:
                last = timeline[-1]
                if not (isinstance(last, dict) and
                        last.get("end_frame") is True):
                    errors.append("section 6 end-frame row must be "
                                  "the last row")
            if duration_s is not None:
                last = timeline[-1]
                if (isinstance(last, dict) and
                        _gs_number(last.get("second")) and
                        _gs_number(last.get("length_s")) and
                        last["second"] + last["length_s"] <
                        duration_s - 1e-9):
                    errors.append("section 6 ends at %.2f s but the "
                                  "spec lasts %.2f s"
                                  % (last["second"] + last["length_s"],
                                     duration_s))
            if every_s is not None and len(seconds) > 1:
                for a, b in zip(seconds, seconds[1:]):
                    if b - a > every_s + 1e-9:
                        errors.append("section 6 gap %.2f s between "
                                      "%.2f s and %.2f s exceeds "
                                      "new_element_every_s %.2f s"
                                      % (b - a, a, b, every_s))
                        break

    build = spec.get("build")
    if isinstance(build, dict):
        parts = build.get("parts")
        if not isinstance(parts, dict) or not parts:
            errors.append("section 8 (build) parts must be a non-empty "
                          "dict")
        else:
            for part, technique in parts.items():
                if not (isinstance(part, str) and part.strip()):
                    errors.append("section 8 (build) part names must "
                                  "be non-empty strings")
                if technique not in GUIDANCE_SPEC_TECHNIQUES:
                    errors.append("section 8 part %r technique must "
                                  "be one of %s"
                                  % (part, ", ".join(
                                      GUIDANCE_SPEC_TECHNIQUES)))
        for key in ("procedural", "formulas"):
            if not _gs_str_list(build.get(key)):
                errors.append("section 8 (build) %s must be a "
                              "non-empty list of strings" % key)
    elif "build" in spec:
        errors.append("build must be a dict")

    sound = spec.get("sound")
    if isinstance(sound, dict):
        for field in ("music", "voice"):
            if not (isinstance(sound.get(field), str) and
                    sound[field].strip()):
                errors.append("section 9 (sound) %s must be a "
                              "non-empty string" % field)
        if not isinstance(sound.get("sfx"), list) or not all(
                isinstance(v, str) for v in sound["sfx"]):
            errors.append("section 9 (sound) sfx must be a list of "
                          "strings")
    elif "sound" in spec:
        errors.append("sound must be a dict")

    long_content = spec.get("long_content")
    if isinstance(long_content, dict):
        for key in ("repeat_scenes", "stays", "transitions"):
            if not isinstance(long_content.get(key), list) or not all(
                    isinstance(v, str) and v.strip()
                    for v in long_content[key]):
                errors.append("section 10 (long content) %s must be a "
                              "list of non-empty strings" % key)
        if (duration_s is not None and duration_s > 8 and
                not long_content.get("repeat_scenes")):
            errors.append("section 10 needs repeat_scenes when the "
                          "spec runs longer than 8 s")
    elif "long_content" in spec:
        errors.append("long_content must be a dict")

    donts = spec.get("donts")
    if not _gs_str_list(donts):
        errors.append("section 11 (don'ts) must be a list of non-empty "
                      "strings")
    elif not 3 <= len(donts) <= 6:
        errors.append("section 11 (don'ts) must have 3–6 entries, got "
                      "%d" % len(donts))
    else:
        for item in donts:
            _gs_check_vague(errors, "section 11 (don'ts)", item)

    self_check = spec.get("self_check")
    if not _gs_str_list(self_check):
        errors.append("section 12 (self-check) must be a list of "
                      "non-empty strings")
    elif not 5 <= len(self_check) <= 8:
        errors.append("section 12 (self-check) must have 5–8 entries, "
                      "got %d" % len(self_check))
    else:
        for item in self_check:
            if not item.rstrip().endswith("?"):
                errors.append("section 12 (self-check) %r is not a "
                              "yes/no question (must end with '?')"
                              % item)
            _gs_check_vague(errors, "section 12 (self-check)", item)

    line_count = None
    if not errors:
        line_count = len(_render_guidance_spec_text(spec).splitlines())
        if not GUIDANCE_SPEC_LINE_MIN <= line_count <= \
                GUIDANCE_SPEC_LINE_MAX:
            warnings.append("rendered spec is %d lines (format: "
                            "%d–%d)" % (line_count,
                                        GUIDANCE_SPEC_LINE_MIN,
                                        GUIDANCE_SPEC_LINE_MAX))
    return {"ok": not errors, "errors": errors, "warnings": warnings,
            "line_count": line_count, "sections": len(
                GUIDANCE_SPEC_SECTIONS),
            "hook_s": hook_s, "climax_s": climax_s,
            "end_frame_s": end_frame_s, "duration_s": duration_s}


def build_guidance_spec(spec):
    """Validate a guidance-spec dict and return a copy of it.

    Raises ValueError naming the first violation — nothing is guessed
    or defaulted: every required field must be present and in range.
    """
    check = guidance_spec_check(spec)
    if not check["ok"]:
        raise ValueError("invalid guidance spec: " +
                         "; ".join(check["errors"]))
    return copy.deepcopy(spec)


def _render_guidance_spec_text(spec):
    """Render a validated spec as GUIDANCE-SPEC.md markdown."""
    fm = spec["frontmatter"]
    lines = ["---",
             "id: %s" % fm["id"],
             "title: %s" % fm["title"],
             "category: %s" % fm["category"],
             "genre: %s" % fm["genre"],
             "technique: %s" % fm["technique"],
             "difficulty: %d" % fm["difficulty"],
             "aspect: %s" % fm["aspect"],
             "duration_s: %s" % fm["duration_s"],
             "narration: %s" % ("true" if fm["narration"] else "false"),
             "---", "",
             "# %s" % fm["title"], "",
             "## 1. One line",
             spec["one_line"], "",
             "## 2. Fits which content",
             "Fits:"]
    lines += ["- %s" % item for item in spec["fits"]]
    lines.append("Does not fit:")
    lines += ["- %s" % item for item in spec["doesnt_fit"]]
    lines += ["",
              "## 3. Content slots",
              "| name | required | limits | type | example |",
              "| --- | --- | --- | --- | --- |"]
    for slot in spec["slots"]:
        lines.append("| %s | %s | %s | %s | %s |"
                     % (slot["name"],
                        "yes" if slot["required"] else "no",
                        slot["limits"], slot["type"], slot["example"]))
    visual = spec["visual"]
    lines += ["",
              "## 4. Visual style",
              "Palette:"]
    lines += ["- `%s` — %s" % (ink["hex"], ink["role"])
              for ink in visual["palette"]]
    lines += ["Font: %s" % visual["font"],
              "Texture: %s" % visual["texture"],
              "Line: %s" % visual["line"],
              "Light: %s" % visual["light"],
              "Grain: %s" % visual["grain"],
              "Depth: %s" % visual["depth"], "",
              "## 5. Layout",
              "| zone | x% | y% | w% | h% |",
              "| --- | --- | --- | --- | --- |"]
    for zone in spec["layout"]["zones"]:
        lines.append("| %s | %s | %s | %s | %s |"
                     % (zone["name"], zone["x_pct"], zone["y_pct"],
                        zone["w_pct"], zone["h_pct"]))
    margins = spec["layout"]["safe_margins"]
    lines.append("Safe margins: top %s%%, bottom %s%%, left %s%%, "
                 "right %s%%" % (margins["top"], margins["bottom"],
                                 margins["left"], margins["right"]))
    lines += ["",
              "## 6. Timeline",
              "| second | what happens | element in | element out | "
              "easing | length_s | flags |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    for row in spec["timeline"]:
        flags = ", ".join(flag for flag in ("hook", "climax",
                                            "end_frame")
                          if row.get(flag))
        lines.append("| %s | %s | %s | %s | %s | %s | %s |"
                     % (row["second"], row["what"], row["element_in"],
                        row["element_out"], row["easing"],
                        row["length_s"], flags or "—"))
    motion = spec["motion"]
    lines += ["",
              "## 7. Motion rules",
              "- A new element arrives at least every %s s."
              % motion["new_element_every_s"],
              "- Signature easing: %s." % motion["signature_easing"],
              "- Background motion: %s." % motion["background_motion"],
              "- Camera: %s." % motion["camera"],
              "- Never stands still: %s."
              % motion["never_stands_still"], "",
              "## 8. How to build in code",
              "Parts:"]
    lines += ["- %s: %s" % (part, technique)
              for part, technique in spec["build"]["parts"].items()]
    lines.append("Procedural texture tricks:")
    lines += ["- %s" % item for item in spec["build"]["procedural"]]
    lines.append("Formulas:")
    lines += ["- %s" % item for item in spec["build"]["formulas"]]
    sound = spec["sound"]
    lines += ["",
              "## 9. Sound",
              "Music: %s" % sound["music"],
              "SFX:"]
    lines += ["- %s" % item for item in sound["sfx"]]
    lines += ["Voice: %s" % sound["voice"], "",
              "## 10. When content runs longer than 8 s"]

    def _list_or_none(label, items):
        lines.append("%s:" % label)
        if items:
            lines.extend("- %s" % item for item in items)
        else:
            lines.append("- (none — not needed at %s s)"
                         % fm["duration_s"])

    _list_or_none("Repeat scenes",
                  spec["long_content"]["repeat_scenes"])
    _list_or_none("Stays", spec["long_content"]["stays"])
    _list_or_none("Transitions", spec["long_content"]["transitions"])
    lines += ["",
              "## 11. Don'ts"]
    lines += ["- %s" % item for item in spec["donts"]]
    lines += ["",
              "## 12. Self-check"]
    lines += ["%d. %s" % (i + 1, item)
              for i, item in enumerate(spec["self_check"])]
    return "\n".join(lines) + "\n"


def guidance_spec_text(spec):
    """Render a guidance spec as GUIDANCE-SPEC.md markdown.

    Raises ValueError on an invalid spec (see
    ``build_guidance_spec``). Deterministic: the same spec renders
    the same text.
    """
    return _render_guidance_spec_text(build_guidance_spec(spec))


def guidance_spec_report(spec):
    """One-call verdict + render: {"ok", "errors", "warnings",
    "line_count", "sections", "hook_s", "climax_s", "end_frame_s",
    "duration_s", "markdown"}. ``markdown`` is None when the spec is
    invalid."""
    check = guidance_spec_check(spec)
    report = dict(check)
    report["markdown"] = (_render_guidance_spec_text(spec)
                          if check["ok"] else None)
    return report


def demo_guidance_spec():
    """The demo spec: a gold-Amiri title-card style for lyric/dua
    reels (9:16, 8 s, DOM) — the Pen's own production look, written
    as a guidance spec."""
    return {
        "frontmatter": {
            "id": "gold-amiri-title",
            "title": "Gold Amiri Title",
            "category": "faceless",
            "genre": "lyric-video",
            "technique": "dom",
            "difficulty": 2,
            "aspect": "9:16",
            "duration_s": 8.0,
            "narration": False,
        },
        "one_line": "Gold Amiri title card: one gold keyword blooms "
                    "inside a cream title over 8 seconds.",
        "fits": ["dua reels with one short line",
                 "lyric videos with a single keyword per line",
                 "title cards over a plain paper background"],
        "doesnt_fit": ["talking-head footage with a moving face"],
        "slots": [
            {"name": "title", "required": True,
             "limits": "≤ 2 lines, ≤ 24 chars/line", "type": "text",
             "example": "يا رب"},
            {"name": "subtitle", "required": False,
             "limits": "≤ 40 chars", "type": "text",
             "example": "دعاء الصباح"},
            {"name": "keyword", "required": True,
             "limits": "1 word", "type": "text",
             "example": "النور"},
        ],
        "visual": {
            "palette": [
                {"hex": "#C9A227", "role": "gold (keyword)"},
                {"hex": "#F5EBD7", "role": "cream (paper)"},
                {"hex": "#1A1A1A", "role": "ink (title)"},
            ],
            "font": "Amiri Bold",
            "texture": "paper grain at 2% opacity",
            "line": "2 px gold rule under the keyword",
            "light": "soft top light, no hard shadow",
            "grain": 0.02,
            "depth": "title floats 8 px over the paper",
        },
        "layout": {
            "zones": [
                {"name": "title", "x_pct": 8, "y_pct": 10,
                 "w_pct": 84, "h_pct": 25},
                {"name": "subtitle", "x_pct": 12, "y_pct": 38,
                 "w_pct": 76, "h_pct": 8},
                {"name": "keyword", "x_pct": 30, "y_pct": 55,
                 "w_pct": 40, "h_pct": 12},
            ],
            "safe_margins": {"top": 5, "bottom": 5, "left": 5,
                             "right": 5},
        },
        "timeline": [
            {"second": 0.0, "what": "title scales in from 96%",
             "element_in": "title", "element_out": "—",
             "easing": "ease-out cubic", "length_s": 1.0,
             "hook": True},
            {"second": 1.0, "what": "subtitle fades in",
             "element_in": "subtitle", "element_out": "—",
             "easing": "ease-out", "length_s": 1.0},
            {"second": 4.0, "what": "keyword turns gold and pulses",
             "element_in": "keyword", "element_out": "—",
             "easing": "ease-in-out", "length_s": 1.0,
             "climax": True},
            {"second": 7.0, "what": "full title held for the end",
             "element_in": "—", "element_out": "—",
             "easing": "linear", "length_s": 1.0,
             "end_frame": True},
        ],
        "motion": {
            "new_element_every_s": 3.0,
            "signature_easing": "ease-out cubic",
            "background_motion": "paper grain drifts slowly",
            "camera": "static 9:16, no pan",
            "never_stands_still": "grain and keyword shimmer move "
                                   "on every frame",
        },
        "build": {
            "parts": {"title": "dom", "keyword": "dom",
                      "grain": "canvas2d"},
            "procedural": ["paper grain: seeded value noise at 2% "
                           "opacity",
                           "gold shimmer: sine pulse on keyword "
                           "opacity"],
            "formulas": ["keyword scale = 1 + 0.06 * sin(2π t / 2)",
                         "title y = 10% + 2% * ease_out(t)"],
        },
        "sound": {
            "music": "soft oud pad, −20 LUFS bed",
            "sfx": ["paper rustle at 0.0 s",
                    "soft chime at 4.0 s"],
            "voice": "none — on-screen text only",
        },
        "long_content": {
            "repeat_scenes": [],
            "stays": ["title + keyword"],
            "transitions": ["crossfade 0.3 s"],
        },
        "donts": ["never put the keyword in a second colour",
                  "never let the title exceed 2 lines",
                  "never freeze the grain — a still frame is a "
                  "broken frame",
                  "never use a font without Arabic glyphs"],
        "self_check": [
            "Does the gold keyword appear in the first 1 s?",
            "Is the title 2 lines or fewer?",
            "Does the grain move on every frame?",
            "Is the keyword the only gold element?",
            "Does the end frame hold the full title?",
            "Is every letter inside the 5% safe margins?",
        ],
    }


def _test_image(size=(480, 270)):
    """A synthetic test picture: sky gradient, sun, mountains, water."""
    w, h = size
    img = Image.new("RGB", size, (135, 180, 210))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)],
               fill=(int(135 + 100 * t), int(180 - 40 * t), int(210 - 90 * t)))
    d.ellipse([w - 130, 30, w - 70, 90], fill=(250, 220, 120))
    d.polygon([(0, h), (120, 90), (260, h)], fill=(60, 90, 70))
    d.polygon([(180, h), (330, 70), (480, h)], fill=(40, 70, 55))
    d.rectangle([0, int(h * 0.78), w, h], fill=(70, 110, 140))
    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = _test_image()
    for name in sorted(STYLES):
        out = apply_style(name, src)
        assert out.size == src.size and out.mode == "RGB"
        assert np.asarray(out).sum() != np.asarray(src).sum(), \
            "%s did not change the image" % name
        path = os.path.join(here, "film_style_demo_%s.png" % name)
        out.save(path)
        print("wrote", path, out.size)
    # unknown style must fail loudly
    try:
        apply_style("no-such-style", src)
    except ValueError as e:
        print("unknown style correctly rejected:", e)
    else:
        raise AssertionError("unknown style was not rejected")
    # guidance-spec demo: validate, render, keep the proof files
    spec = demo_guidance_spec()
    check = guidance_spec_check(spec)
    assert check["ok"], check["errors"]
    text = guidance_spec_text(spec)
    out_dir = os.path.join(here, "film_styles_out")
    os.makedirs(out_dir, exist_ok=True)
    md_path = os.path.join(out_dir, "guidance_spec_proof.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(text)
    proof = {"spec": spec, "check": check,
             "markdown_sha256": hashlib.sha256(
                 text.encode("utf-8")).hexdigest()}
    json_path = os.path.join(out_dir, "guidance_spec_proof.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(proof, f, indent=2, sort_keys=True,
                  ensure_ascii=False)
        f.write("\n")
    print("wrote", md_path, "(%d lines)" % check["line_count"])
    print("wrote", json_path, proof["markdown_sha256"][:8])
    return 0


if __name__ == "__main__":
    sys.exit(main())
