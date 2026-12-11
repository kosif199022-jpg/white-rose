"""Stage 2, partial and honest: Arabic TYPESETTING for lyric motion (not hand calligraphy).

What it does (used for the «الراجل والست» song reels, 2026-11-25/26):

* draws a word or a line with a real Naskh font (Amiri Bold by default) through PIL + libraqm,
  so joining, lam-alef and tashkeel come from the font's own OpenType tables;
* stretches words with kashida (tatweel U+0640) at the joins that allow it;
* lays a line out word by word right-to-left, so each word is its own sprite and can be revealed
  on its onset (``line_at``), and stacks rows (the «الدنيا / بنعيشا / مرّة» layout, ``stack``).

What it does NOT do: Ibn Muqla's proportioned script, hand-drawn strokes, or adding tashkeel that
the text does not carry. Without libraqm it falls back to ``arabic_shape.shape`` (presentation
forms) and says so in ``FONT_REPORT``.

Font: ``font=`` argument, else env ``LIVING_PEN_FONT``, else the usual install paths. Fonts are
never shipped in this repo (OFL fonts are fetched by the user: ``apt-get install fonts-hosny-amiri``).
"""
from __future__ import annotations

import glob
import os
import unicodedata

from PIL import Image, ImageDraw, ImageFont, features

TATWEEL = "\u0640"
HAS_RAQM = bool(features.check("raqm"))
FONT_PATHS = [
    "/usr/share/fonts/truetype/fonts-hosny-amiri/Amiri-Bold.ttf",
    "/usr/share/fonts/truetype/amiri/Amiri-Bold.ttf",
    os.path.expanduser("~/.fonts/Amiri-Bold.ttf"),
    os.path.expanduser("~/.local/share/fonts/Amiri-Bold.ttf"),
    "C:/Windows/Fonts/Amiri-Bold.ttf",
]
FONT_GLOBS = [os.path.expanduser("~/.red-rose/fonts/google/Amiri-700-*.ttf"), "/usr/share/fonts/**/Amiri*Bold*.ttf"]

# letters that never connect to the NEXT letter (right-joining only): no kashida after them
_NON_JOINING_LEFT = set("اأإآٱدذرزوؤءةى")


def find_font(font=None):
    """Path of an Arabic font, or None. Order: argument, $LIVING_PEN_FONT, known paths."""
    for p in [font, os.environ.get("LIVING_PEN_FONT")] + FONT_PATHS:
        if p and os.path.isfile(p):
            return p
    for g in FONT_GLOBS:
        hit = sorted(glob.glob(g, recursive=True))
        if hit:
            return hit[0]
    return None


def _is_letter(ch):
    return "\u0620" <= ch <= "\u064A" or "\u066E" <= ch <= "\u06D3"


def _is_mark(ch):
    return unicodedata.category(ch) == "Mn"


def kashida_slots(word):
    """Indexes after which a tatweel may go: a joining letter (plus its marks) followed by a letter."""
    slots = []
    i = 0
    while i < len(word):
        ch = word[i]
        j = i + 1
        while j < len(word) and _is_mark(word[j]):
            j += 1                                   # tashkeel stays on its base letter
        if _is_letter(ch) and ch not in _NON_JOINING_LEFT and j < len(word) and _is_letter(word[j]):
            slots.append(j)
        i = j
    return slots


def kashida(word, n=1, where="last"):
    """Insert n tatweels at one join. where: 'last' (most common in song titles), 'first' or 'middle'."""
    slots = kashida_slots(word)
    if not slots or n <= 0:
        return word
    k = {"first": slots[0], "middle": slots[len(slots) // 2]}.get(where, slots[-1])
    return word[:k] + TATWEEL * n + word[k:]


def _font(size, font=None):
    p = find_font(font)
    if not p:
        raise FileNotFoundError("no Arabic font: pass font=, set LIVING_PEN_FONT, or install fonts-hosny-amiri")
    kw = {"layout_engine": ImageFont.Layout.RAQM} if HAS_RAQM else {}
    return ImageFont.truetype(p, size, **kw)


def _prep(text):
    if HAS_RAQM:
        return text
    from arabic_shape import shape                  # fallback: presentation forms + visual order
    return shape(text)


def word_sprite(word, size=96, fill=(255, 255, 255, 255), stroke=0, stroke_fill=(0, 0, 0, 255), font=None, pad=None):
    """One word as an RGBA image, tight with padding. Direction rtl when raqm is there."""
    f = _font(size, font)
    t = _prep(word)
    kw = {"direction": "rtl"} if HAS_RAQM else {}
    x0, y0, x1, y1 = f.getbbox(t, stroke_width=stroke, **kw)
    pad = int(size * .25) if pad is None else pad
    im = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - x0, pad - y0), t, font=f, fill=fill, stroke_width=stroke,
                            stroke_fill=stroke_fill, **kw)
    return im


def layout_line(text, size=96, gap=None, **kw):
    """Words of a line as sprites with x positions, right to left. Returns (width, height, [(sprite, x)])."""
    sprites = [word_sprite(w, size, **kw) for w in text.split()]
    gap = int(size * .18) if gap is None else gap
    width = sum(s.width for s in sprites) + gap * max(0, len(sprites) - 1)
    height = max((s.height for s in sprites), default=0)
    out, x = [], width
    for s in sprites:
        x -= s.width
        out.append((s, x))
        x -= gap
    return width, height, out


def line_at(text, onsets, t, size=96, fade=0.18, rise=0.25, **kw):
    """The line at time t: word k appears at onsets[k], fading in over `fade` s and rising `rise`*size px."""
    width, height, parts = layout_line(text, size, **kw)
    lift = int(size * rise)
    im = Image.new("RGBA", (width, height + lift), (0, 0, 0, 0))
    for (s, x), t0 in zip(parts, onsets):
        a = min(1.0, max(0.0, (t - t0) / fade)) if fade > 0 else float(t >= t0)
        if a <= 0:
            continue
        e = 1 - (1 - a) ** 3                          # ease-out
        sp = s if a >= 1 else Image.fromarray(_scale_alpha(s, a))
        im.alpha_composite(sp, (x, int(lift * (1 - e)) + (height - s.height)))
    return im


def _scale_alpha(s, a):
    import numpy as np
    arr = np.array(s)
    arr[..., 3] = (arr[..., 3].astype(float) * a).astype("uint8")
    return arr


def stack(rows, size=110, leading=1.05, align="center", **kw):
    """Rows stacked top to bottom (one RGBA image). leading = row pitch / size."""
    lines = [layout_line(r, size, **kw) for r in rows]
    W = max(w for w, _, _ in lines)
    pitch = int(size * leading)
    H = pitch * (len(rows) - 1) + max(h for _, h, _ in lines)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i, (w, h, parts) in enumerate(lines):
        ox = {"right": W - w, "left": 0}.get(align, (W - w) // 2)
        for s, x in parts:
            im.alpha_composite(s, (ox + x, i * pitch + (h - s.height)))
    return im


FONT_REPORT = {"raqm": HAS_RAQM, "font": find_font(),
               "note": "typeset Naskh (font's own shaping), not hand calligraphy"}
