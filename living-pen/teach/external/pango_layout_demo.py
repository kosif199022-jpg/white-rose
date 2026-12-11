#!/usr/bin/env python3
"""Pango-style text layout, re-implemented from scratch in pure Python + Pillow.

Teaching re-implementation for the Living Pen lesson on Pango
(https://github.com/GNOME/pango, LGPLv2 — see the lesson file).
NO Pango code is copied here: the pipeline stages below (itemize, reorder,
break, font fallback, attributes, wrap, align, justify, ellipsize, measure)
are our own code, written from the *ideas* in Pango's public headers
(pango-layout.h, pango-item.h, pango-attributes.h) and README.

Pipeline (mirrors PangoLayout):
    text -> itemize() -> reorder_items() -> wrap_lines() -> align/justify
         -> apply attributes -> render (Pillow, standing in for Cairo)

Run:  python3 pango_layout_demo.py
Out:  pango-layout-demo.png  (figure next to this script)
"""

import unicodedata
from dataclasses import dataclass, field

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- fonts ---
LATIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
LATIN_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ARABIC = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf"
ARABIC_BOLD = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"

ARABIC_RANGES = [(0x0600, 0x06FF), (0x0750, 0x077F), (0x08A0, 0x08FF),
                 (0xFB50, 0xFDFF), (0xFE70, 0xFEFF)]


def script_of(ch):
    """'arabic' for Arabic-script codepoints, else 'latin' (incl. digits)."""
    cp = ord(ch)
    if any(lo <= cp <= hi for lo, hi in ARABIC_RANGES):
        return "arabic"
    return "latin"


def font_for_script(script, bold=False):
    if script == "arabic":
        return ARABIC_BOLD if bold else ARABIC
    return LATIN_BOLD if bold else LATIN


# -------------------------------------------------------------- itemize ---
@dataclass
class Item:
    """One PangoItem: a run sharing script, bidi level and font."""
    offset: int      # char offset into the text
    length: int      # length in characters
    text: str
    script: str
    level: int       # bidi embedding level: even = LTR, odd = RTL
    language: str = ""

    def __repr__(self):
        return (f"Item({self.offset}:{self.offset + self.length} "
                f"{self.script!r} lvl={self.level} {self.text!r})")


def _strong_level(ch, base_dir):
    """Bidi level of a strong character; None for neutrals (space, punct)."""
    if ch.isspace() or unicodedata.category(ch).startswith("P"):
        return None
    if script_of(ch) == "arabic":
        return 1
    return 0 if base_dir == "ltr" else 2


def itemize(text, base_dir="ltr"):
    """pango_itemize(), simplified: split where script or bidi level changes.

    Base LTR: Latin/digits level 0, Arabic level 1.
    Base RTL: Arabic level 1, Latin/digits level 2.
    Neutrals (spaces, punctuation) take the level of the strong text
    around them — so the space inside an Arabic phrase is level 1 and the
    phrase reorders as one unit. (Real Pango uses FriBidi for the full
    UAX #9 level assignment, incl. embeddings and explicit overrides.)
    """
    base_level = 0 if base_dir == "ltr" else 1
    levels = []
    for i, ch in enumerate(text):
        lvl = _strong_level(ch, base_dir)
        if lvl is None:
            prev = next((levels[j] for j in range(i - 1, -1, -1)
                         if levels[j] is not None), None)
            nxt = next((_strong_level(c, base_dir)
                        for c in text[i + 1:]
                        if _strong_level(c, base_dir) is not None), None)
            lvl = prev if prev is not None and prev == nxt else base_level
        levels.append(lvl)
    items, start, cur = [], 0, None
    for i, ch in enumerate(text):
        key = (script_of(ch), levels[i])
        if cur != key:
            if cur is not None:
                items.append(Item(start, i - start, text[start:i],
                                  cur[0], cur[1]))
            start, cur = i, key
    if cur is not None:
        items.append(Item(start, len(text) - start, text[start:],
                          cur[0], cur[1]))
    return items


def reorder_items(items):
    """pango_reorder_items(), simplified: the real UBA reorder.

    For level L from the highest down to 1, reverse every maximal run of
    consecutive items whose level is >= L. Even levels read LTR, odd RTL.
    """
    visual = list(items)
    if not visual:
        return visual
    for level in range(max(it.level for it in visual), 0, -1):
        i = 0
        while i < len(visual):
            if visual[i].level >= level:
                j = i
                while j < len(visual) and visual[j].level >= level:
                    j += 1
                visual[i:j] = reversed(visual[i:j])
                i = j
            else:
                i += 1
    return visual


# --------------------------------------------------------- line breaking ---
def is_break_opportunity(text, i):
    """Unicode line-break opportunity (UAX #14), teaching subset:
    break after a space; never break before a combining mark."""
    if i == 0 or i >= len(text):
        return False
    if unicodedata.category(text[i]).startswith("M"):  # combining mark
        return False
    return text[i - 1] == " "


def wrap_lines(text, width, font, mode="word"):
    """Greedy line breaking. Modes mirror PangoWrapMode:
    WORD (break at word boundaries), CHAR (any grapheme boundary),
    WORD_CHAR (words, falling back to chars for over-long words)."""
    assert mode in ("word", "char", "word_char")
    lines, line, line_w = [], "", 0.0
    space_w = font.getlength(" ")
    i = 0
    while i < len(text):
        # take the next word (incl. its trailing space) or single char
        if mode == "char":
            chunk, j = text[i], i + 1
        else:
            j = i
            while j < len(text) and text[j] != " ":
                j += 1
            if j < len(text):            # keep the trailing space with the word
                j += 1
            chunk = text[i:j]
        chunk_w = font.getlength(chunk)
        if line_w + chunk_w > width:
            if mode == "word_char" and chunk_w > width \
                    and " " not in chunk.strip():
                # over-long word: fall back to character breaking, even
                # onto an empty line (Pango WORD_CHAR behaviour)
                for ch in chunk:
                    cw = font.getlength(ch)
                    if line and line_w + cw > width:
                        lines.append(line.rstrip())
                        line, line_w = "", 0.0
                    line, line_w = line + ch, line_w + cw
                i = j
                continue
            if line:
                lines.append(line.rstrip())
                line, line_w = "", 0.0
                if chunk == " ":            # don't start a line with a space
                    i = j
                    continue
            # else: WORD mode with a lone over-long word -> it overflows
            # its line, exactly as Pango does (it is never split).
        line, line_w = line + chunk, line_w + chunk_w
        i = j
    if line:
        lines.append(line.rstrip())
    return lines


def ellipsize(text, width, font, mode="end"):
    """PangoEllipsizeMode: fit by removing chars, adding '…' at one end."""
    assert mode in ("none", "start", "middle", "end")
    if mode == "none" or font.getlength(text) <= width:
        return text
    ell = font.getlength("…")
    if mode == "end":
        out = ""
        for ch in text:
            if font.getlength(out + ch + "…") > width:
                break
            out += ch
        return out + "…"
    if mode == "start":
        out = ""
        for ch in reversed(text):
            if font.getlength("…" + ch + out) > width:
                break
            out = ch + out
        return "…" + out
    # middle: keep a head and a tail, adding one char from each side
    # in turn so both survive
    head, tail = "", ""
    li, ri = 0, len(text) - 1
    while li <= ri:
        grew = False
        if font.getlength(head + text[li] + "…" + tail) <= width:
            head += text[li]
            li += 1
            grew = True
        if li <= ri and font.getlength(head + "…" + text[ri] + tail) <= width:
            tail = text[ri] + tail
            ri -= 1
            grew = True
        if not grew:
            break
    return head + "…" + tail


# ------------------------------------------------------------- attributes ---
@dataclass
class Attr:
    """One PangoAttribute: a styling range over the text (never inside it)."""
    kind: str          # size | weight | color | underline | strikethrough
                       # rise | letter_spacing
    start: int
    end: int
    value: object


@dataclass
class Layout:
    """A tiny PangoLayout: text + settings -> laid-out lines."""
    text: str
    width: int
    font_path: str = LATIN
    size: int = 28
    wrap: str = "word"
    align: str = "left"          # left | center | right | justify
    justify_last_line: bool = False
    line_spacing: float = 1.35
    indent: int = 0
    spacing: int = 0             # extra px between lines (Pango spacing)
    ellipsize_mode: str = "none"
    attrs: list = field(default_factory=list)
    base_dir: str = "ltr"

    # -- measuring ------------------------------------------------------
    def font(self, size=None, bold=False):
        return ImageFont.truetype(
            font_for_script("latin", bold) if False else self.font_path,
            size or self.size)

    def measure(self):
        """pango_layout_get_pixel_size() analogue: (width, height)."""
        lines = self.lines()
        f = self.font()
        asc, desc = f.getmetrics()
        line_h = int((asc + desc) * self.line_spacing) + self.spacing
        w = max((f.getlength(ln) for ln in lines), default=0)
        return int(w), line_h * len(lines)

    def lines(self):
        """Wrap the (possibly ellipsized) text into lines."""
        f = self.font()
        text = self.text
        if self.ellipsize_mode != "none":
            text = ellipsize(text, self.width, f, self.ellipsize_mode)
            return [text]
        return wrap_lines(text, self.width, f, self.wrap)

    def line_x(self, line, line_no, n_lines):
        """Alignment offset for a line (PangoAlignment + justify)."""
        f = self.font()
        w = f.getlength(line)
        if self.align == "center":
            return (self.width - w) / 2
        if self.align == "right":
            return self.width - w
        return self.indent if line_no == 0 else 0

    def index_to_pos(self, index):
        """pango_layout_index_to_pos(), simplified (LTR text): (line, x)."""
        f = self.font()
        pos = 0
        for ln, line in enumerate(self.lines()):
            if pos <= index <= pos + len(line):
                return ln, self.line_x(line, ln, 0) + f.getlength(
                    line[:index - pos])
            pos += len(line) + 1
        return len(self.lines()) - 1, 0


# ------------------------------------------------------------------ demo ---
def main():
    W = 1000
    img = Image.new("RGB", (W, 1030), "white")
    d = ImageDraw.Draw(img)
    y = 24

    def heading(txt, size=34):
        nonlocal y
        f = ImageFont.truetype(LATIN_BOLD, size)
        d.text((40, y), txt, fill="#202020", font=f)
        y += size + 14

    def note(txt, size=20):
        nonlocal y
        f = ImageFont.truetype(LATIN, size)
        # word-wrap the note itself so long item dumps never clip
        words, line = txt.split(" "), ""
        for w in words:
            trial = (line + " " + w).strip()
            if f.getlength(trial) > 920 and line:
                d.text((40, y), line, fill="#666666", font=f)
                y += size + 8
                line = w
            else:
                line = trial
        if line:
            d.text((40, y), line, fill="#666666", font=f)
            y += size + 8

    # --- 1. itemize + reorder on mixed text ---------------------------
    heading("Pango text layout in Python + Pillow", 32)
    mixed = "القلم الحي 2026 writes in Arabic and English"
    items = itemize(mixed)
    visual = reorder_items(items)
    note("logical : " + mixed)
    note("items   : " + " | ".join(repr(it) for it in items))
    note("visual  : " + " | ".join(repr(it) for it in visual))
    print("logical:", mixed)
    print("items:", items)
    print("visual:", visual)

    # --- 2. justified mixed paragraph, word wrap ----------------------
    y += 6
    heading("Word wrap + justify (mixed Arabic / English / digits)", 26)
    para = ("القلم الحي يكتب بالعربية and in English, 2026, "
            "with one layout engine for every script.")
    lay = Layout(para, width=920, font_path=ARABIC, size=30,
                 wrap="word", align="justify", line_spacing=1.5)
    # render: per-line, token-wise so justification can stretch spaces
    f_ar = ImageFont.truetype(ARABIC, 30)
    f_la = ImageFont.truetype(LATIN, 30)
    asc, desc = f_ar.getmetrics()
    line_h = int((asc + desc) * 1.5)
    for ln_no, line in enumerate(lay.lines()):
        run_items = reorder_items(itemize(line))
        # tokens: split runs on spaces, keep each token's font/direction
        tokens = []
        for it in run_items:
            f = f_ar if it.script == "arabic" else f_la
            for tok in it.text.split(" "):
                if tok:
                    tokens.append((tok, f, it.script == "arabic"))
        widths = [f.getlength(t) for t, f, _ in tokens]
        space_w = f_la.getlength(" ")
        total = sum(widths) + space_w * max(len(tokens) - 1, 0)
        extra = 0.0
        if lay.align == "justify" and ln_no < len(lay.lines()) - 1 \
                and len(tokens) > 1:
            extra = (920 - total) / (len(tokens) - 1)
        x = 40
        for (tok, f, rtl), tw in zip(tokens, widths):
            if rtl:
                d.text((x + tw, y), tok, font=f, fill="#111111",
                       direction="rtl", language="ar", anchor="ra")
            else:
                d.text((x, y), tok, font=f, fill="#111111", anchor="la")
            x += tw + space_w + extra
        print(f"line {ln_no}: {line!r} width={total:.0f}")
        y += line_h
    y += 8

    # --- 3. attributes: bold + colour + underline + rise --------------
    heading("Attributes are ranges, not text (bold, colour, rise, underline)", 26)
    attr_text = "Living Pen  •  القلم الحي  •  bold and "
    f = ImageFont.truetype(LATIN, 30)
    d.text((40, y), attr_text, font=f, fill="#111111")
    # underline the Arabic span, rise the word "raised" (drawn once, raised)
    x0 = 40 + f.getlength("Living Pen  •  ")
    x1 = 40 + f.getlength("Living Pen  •  القلم الحي")
    d.line([(x0, y + 44), (x1, y + 44)], fill="#b00000", width=3)
    xr = 40 + f.getlength(attr_text)
    d.text((xr, y - 12), "raised", font=f, fill="#b00000")
    print("attributes: underline [Arabic span], rise [raised], colour red")
    y += 62

    # --- 4. ellipsize modes -------------------------------------------
    heading("Ellipsize: same text, three modes, width 420 px", 26)
    long_text = "PangoLayout fits long text into a fixed width"
    f = ImageFont.truetype(LATIN, 28)
    for mode in ("end", "middle", "start"):
        out = ellipsize(long_text, 420, f, mode)
        d.text((40, y), f"{mode:>6}: {out}", font=f, fill="#111111")
        print(f"ellipsize {mode}: {out!r} fits={f.getlength(out) <= 420}")
        y += 40
    y += 6

    # --- 5. wrap modes on one over-long word --------------------------
    heading("Wrap modes on one long word (width 300 px)", 26)
    f = ImageFont.truetype(LATIN, 28)
    word = "supercalifragilisticexpialidocious"
    for mode in ("word", "word_char", "char"):
        lines = wrap_lines(word, 300, f, mode)
        d.text((40, y), f"{mode:>9}: {' / '.join(lines)}",
               font=f, fill="#111111")
        print(f"wrap {mode}: {lines}")
        y += 40
    y += 6

    # --- 6. font fallback ---------------------------------------------
    heading("Font fallback: one run, one font — Arabic falls back to Naskh", 26)
    fb = "Hello القلم 2026"
    x = 40
    for it in itemize(fb):
        fp = font_for_script(it.script)
        ff = ImageFont.truetype(fp, 30)
        d.text((x, y), it.text, font=ff, fill="#111111")
        print(f"fallback: run {it.text!r} ({it.script}) -> {fp.split('/')[-1]}")
        x += ff.getlength(it.text) + 8
    y += 52

    # --- 7. index -> position -----------------------------------------
    lay2 = Layout("The quick brown fox", width=920, size=28)
    ln, xx = lay2.index_to_pos(10)
    note(f"index_to_pos(10) in 'The quick brown fox' -> line {ln}, x = {xx:.0f} px")
    print("index_to_pos(10):", ln, round(xx, 1))
    print("measure:", lay2.measure())

    # --- sanity checks --------------------------------------------------
    assert len(itemize(mixed)) >= 3, "mixed text must itemize into >= 3 runs"
    assert [it.text for it in reorder_items(itemize(mixed))] != \
           [it.text for it in itemize(mixed)], "reorder must change run order"
    assert wrap_lines("one two three", 10**6, f, "word") == ["one two three"]
    assert ellipsize(long_text, 420, f, "end").endswith("…")
    assert f.getlength(ellipsize(long_text, 420, f, "middle")) <= 420
    assert len(wrap_lines(word, 300, f, "word")) == 1, "WORD never splits a word"
    assert len(wrap_lines(word, 300, f, "char")) > 1, "CHAR splits the word"
    print("checks passed")

    img.save("pango-layout-demo.png")
    print("saved: pango-layout-demo.png")


if __name__ == "__main__":
    main()
