#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
red_rose_outputs_demo.py — Quality-gate procedure for finished pieces,
taught by the red-rose-outputs lesson (Living Pen teaching program, wave 5,
REPOS track).

ORIGINAL CODE, written for this lesson. Nothing was copied from the
kosif199022-jpg/red-rose-outputs repository (no file from it was ever
retrieved: the repo's root listing was rate-limited and no output file
has ever been confirmed to exist). No rendered output from that repo is
republished here — every image below is drawn from scratch by this script.

Idea implemented (from the lesson rules):
  A finished piece is judged by COMPARISON against a registered reference,
  not by taste. The gate runs only measurable checks:
    1. dimensions: exact size, even width/height (video-safe), aspect ratio
    2. typography: text box inside the safe margins, contrast ratio
       (WCAG) of text vs its local background, no clipped text
    3. colour: palette size bounded, reference palette colours present
    4. consistency: every piece of one series shares size, aspect, font
       and palette family
  The gate also says honestly what it does NOT check (manual visual review,
  word-level audio alignment, motion-graphics presence in a real video).

The reference registry below starts EMPTY for red-rose-outputs itself:
no output from that archive has been verified, so nothing from it may be
registered. The one sample entry is ILLUSTRATIVE ONLY and comes from the
separately delivered lyric-video v3 (1080x1920, 9:16, gold Naskh, no
motion graphics) — it is NOT claimed to be a file from red-rose-outputs.

Run:
    python3 red_rose_outputs_demo.py
Output: red_rose_outputs_demo_out/ (good.png, bad.png, good2.png, gate.json)
Requires: Pillow (PIL 10.x, raqm for Arabic shaping).
"""

from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "red_rose_outputs_demo_out"
OUT.mkdir(exist_ok=True)

NASKH = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf"
NASKH_BOLD = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf"
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ---------------------------------------------------------------------------
# Colour helpers (WCAG relative luminance / contrast ratio)
# ---------------------------------------------------------------------------

def _channel_lum(c: int) -> float:
    s = c / 255.0
    return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = (_channel_lum(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg: tuple[int, int, int], bg: tuple[int, int, int]) -> float:
    """WCAG contrast ratio, 1.0 (identical) .. 21.0 (black on white)."""
    l1, l2 = sorted((relative_luminance(fg), relative_luminance(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def merged_palette(dominant, tol: float = 30.0):
    """Merge near-identical colours (anti-aliasing shades of one colour)
    into single palette entries; returns [(rgb, share)] by share."""
    buckets: list[list] = []  # [rgb, share]
    for rgb, share in dominant:
        for b in buckets:
            if colour_distance(rgb, b[0]) <= tol:
                b[1] += share
                break
        else:
            buckets.append([rgb, share])
    return sorted(((rgb, s) for rgb, s in buckets),
                  key=lambda t: -t[1])
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def colour_distance(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


# ---------------------------------------------------------------------------
# Reference registry
# ---------------------------------------------------------------------------

@dataclass
class ReferenceEntry:
    """One verified reference a finished piece is compared against.

    `source` must name where the reference was actually verified.
    Never register an entry whose source is "assumed" or "the archive".
    """
    name: str
    source: str                      # where this reference was verified
    width: int
    height: int
    aspect: float                    # width / height
    palette: list[str]               # hex colours the reference is built from
    font: str                        # font family name
    min_contrast: float = 4.5        # WCAG AA for normal text
    safe_margin: float = 0.05        # fraction of width/height text must keep
    max_palette_colours: int = 6
    motion_graphics_allowed: bool = False


# The registry for red-rose-outputs itself is EMPTY: no output file from
# that archive has ever been confirmed, so nothing from it is registered.
REFERENCE_REGISTRY: dict[str, ReferenceEntry] = {}

# ILLUSTRATIVE sample only — from the separately delivered lyric-video v3
# (1080x1920, 9:16, gold Naskh typography, no motion graphics). It is NOT
# a file from red-rose-outputs and must never be cited as one.
ILLUSTRATIVE_REFERENCE = ReferenceEntry(
    name="lyric-video-v3 (illustrative)",
    source="delivered lyric-video v3, 2026-12-02 (separate delivery, "
           "NOT a red-rose-outputs file)",
    width=1080,
    height=1920,
    aspect=1080 / 1920,
    palette=["#1a120b", "#d4af37", "#f5e6c8", "#8a6d2b"],
    font="Noto Naskh Arabic",
    min_contrast=4.5,
    safe_margin=0.05,
    max_palette_colours=6,
    motion_graphics_allowed=False,
)


# ---------------------------------------------------------------------------
# Measurement
# ---------------------------------------------------------------------------

@dataclass
class MeasuredPiece:
    path: Path
    width: int
    height: int
    fmt: str
    mode: str
    dominant_colours: list[tuple[tuple[int, int, int], float]]  # (rgb, share)
    # Declared (not measured from pixels) — the producer must state them:
    font: str = ""
    text_boxes: list[dict] = field(default_factory=list)
    #   each: {"text": str, "bbox": (x0, y0, x1, y1), "fg": (r,g,b), "bg": (r,g,b)}
    motion_graphics: bool = False
    fps: float | None = None


def measure_image(path: Path, *, font: str = "", text_boxes=None,
                  motion_graphics: bool = False,
                  fps: float | None = None) -> MeasuredPiece:
    img = Image.open(path).convert("RGB")
    # Dominant colours: quantize to a small palette, count shares.
    small = img.resize((54, 96))
    quant = small.quantize(colors=8)
    palette = quant.getpalette()[: 8 * 3]
    counts = sorted(quant.getcolors() or [], reverse=True)
    total = sum(c for c, _ in counts) or 1
    dominant = []
    for count, idx in counts:
        rgb = tuple(palette[idx * 3: idx * 3 + 3])
        dominant.append((rgb, count / total))
    return MeasuredPiece(
        path=path, width=img.width, height=img.height,
        fmt=img.format or path.suffix.lstrip(".").upper(),
        mode=img.mode, dominant_colours=dominant,
        font=font, text_boxes=text_boxes or [],
        motion_graphics=motion_graphics, fps=fps,
    )


# ---------------------------------------------------------------------------
# The gate
# ---------------------------------------------------------------------------

@dataclass
class GateReport:
    ok: bool
    issues: list[str] = field(default_factory=list)
    warns: list[str] = field(default_factory=list)
    not_checked: list[str] = field(default_factory=list)
    details: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "ok": self.ok,
            "issues": self.issues,
            "warns": self.warns,
            "not_checked": self.not_checked,
            "details": self.details,
        }


NOT_CHECKED = [
    "manual visual review (no human looked at the pixels)",
    "word-level audio alignment (no captions/audio verified)",
    "motion-graphics presence in a real video file "
    "(still images carry only a declared flag)",
    "glyph shaping correctness (no shaping engine run on the text)",
]


def gate_piece(piece: MeasuredPiece, ref: ReferenceEntry) -> GateReport:
    """Judge one finished piece against one registered reference."""
    issues, warns, details = [], [], {}

    # 1. Dimensions ------------------------------------------------------
    details["size"] = (piece.width, piece.height)
    if (piece.width, piece.height) != (ref.width, ref.height):
        issues.append(
            f"size {piece.width}x{piece.height} != reference "
            f"{ref.width}x{ref.height}")
    if piece.width % 2 or piece.height % 2:
        issues.append(
            f"odd dimension {piece.width}x{piece.height}: video encoders "
            "require even width and height (yuv420p)")
    aspect = piece.width / piece.height
    details["aspect"] = round(aspect, 4)
    if abs(aspect - ref.aspect) > 0.002:
        issues.append(
            f"aspect {aspect:.4f} != reference {ref.aspect:.4f}")

    # 2. Typography ------------------------------------------------------
    mx = ref.safe_margin * piece.width
    my = ref.safe_margin * piece.height
    details["safe_margins_px"] = (round(mx, 1), round(my, 1))
    if not piece.text_boxes:
        warns.append("no text boxes declared: typography not checked")
    for tb in piece.text_boxes:
        x0, y0, x1, y1 = tb["bbox"]
        label = tb["text"][:24]
        if x0 < mx or y0 < my or x1 > piece.width - mx or y1 > piece.height - my:
            issues.append(
                f"text '{label}' escapes safe margins: bbox {tb['bbox']} "
                f"vs margins x>={mx:.0f} y>={my:.0f} "
                f"x<={piece.width - mx:.0f} y<={piece.height - my:.0f}")
        if x0 < 0 or y0 < 0 or x1 > piece.width or y1 > piece.height:
            issues.append(f"text '{label}' is CLIPPED by the frame edge")
        ratio = contrast_ratio(tb["fg"], tb["bg"])
        details[f"contrast:{label}"] = round(ratio, 2)
        if ratio < ref.min_contrast:
            issues.append(
                f"text '{label}' contrast {ratio:.2f} < {ref.min_contrast} "
                "(WCAG AA)")
        elif ratio < 7.0:
            warns.append(
                f"text '{label}' contrast {ratio:.2f} passes AA but not AAA")

    # 3. Colour ----------------------------------------------------------
    # Colours below 1% share are anti-aliasing noise, not palette colours;
    # near-identical shades are merged first (one gold, not five golds).
    merged = merged_palette(piece.dominant_colours)
    significant = [(rgb, s) for rgb, s in merged if s >= 0.01]
    details["dominant_colours"] = [
        (f"#{r:02x}{g:02x}{b:02x}", round(share, 3))
        for (r, g, b), share in significant[:4]
    ]
    if len(significant) > ref.max_palette_colours:
        warns.append(
            f"palette has {len(significant)} significant colours, "
            f"reference allows {ref.max_palette_colours}")
    ref_rgbs = [hex_to_rgb(h) for h in ref.palette]
    for (r, g, b), share in significant[:2]:
        nearest = min(colour_distance((r, g, b), c) for c in ref_rgbs)
        if nearest > 90:
            warns.append(
                f"dominant colour #{r:02x}{g:02x}{b:02x} (share {share:.2f}) "
                "is far from every reference palette colour")

    # 4. Declared properties ---------------------------------------------
    if piece.font and piece.font != ref.font:
        warns.append(f"font '{piece.font}' != reference font '{ref.font}'")
    if piece.motion_graphics and not ref.motion_graphics_allowed:
        issues.append("motion graphics present but reference forbids them")

    return GateReport(
        ok=not issues, issues=issues, warns=warns,
        not_checked=list(NOT_CHECKED), details=details)


def check_set_consistency(pieces: list[MeasuredPiece]) -> GateReport:
    """Every piece of one series must agree: size, aspect, font, palette."""
    issues, warns = [], []
    if len(pieces) < 2:
        return GateReport(ok=True, warns=["single piece: consistency is vacuous"],
                          not_checked=list(NOT_CHECKED))
    first = pieces[0]
    for p in pieces[1:]:
        if (p.width, p.height) != (first.width, first.height):
            issues.append(
                f"{p.path.name}: size {p.width}x{p.height} != series "
                f"{first.width}x{first.height}")
        if p.font != first.font:
            issues.append(
                f"{p.path.name}: font '{p.font}' != series font "
                f"'{first.font}'")
        if p.motion_graphics != first.motion_graphics:
            issues.append(
                f"{p.path.name}: motion-graphics flag differs within series")
        # palette family: the two dominant colours must be near the series'
        for (rgb, share), (rgb0, _s0) in zip(p.dominant_colours[:2],
                                             first.dominant_colours[:2]):
            if share >= 0.05 and colour_distance(rgb, rgb0) > 60:
                warns.append(
                    f"{p.path.name}: dominant colour #{rgb[0]:02x}{rgb[1]:02x}"
                    f"{rgb[2]:02x} drifts from series palette")
    return GateReport(ok=not issues, issues=issues, warns=warns,
                      not_checked=list(NOT_CHECKED),
                      details={"series_size": (first.width, first.height),
                               "series_font": first.font,
                               "n_pieces": len(pieces)})


# ---------------------------------------------------------------------------
# Test pieces, drawn from scratch by this script
# ---------------------------------------------------------------------------

def draw_piece(path: Path, size, bg, text, fg, font_path, font_size,
               text_xy, *, clip: bool = False) -> dict:
    """Draw one test piece; return the declared text box for the gate."""
    img = Image.new("RGB", size, bg)
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(font_path, font_size)
    # decorative frame, drawn well inside the margins (part of the design)
    draw.rectangle([30, 30, size[0] - 30, size[1] - 30],
                   outline=(138, 109, 43), width=4)
    x, y = text_xy
    if clip:
        x = 2  # deliberately touching the left edge
    draw.text((x, y), text, font=font, fill=fg)
    # measure the box the way a producer would declare it
    bbox = draw.textbbox((x, y), text, font=font)
    img.save(path)
    return {"text": text, "bbox": bbox, "fg": fg, "bg": bg}


def main() -> int:
    ref = ILLUSTRATIVE_REFERENCE
    print(f"reference: {ref.name}")
    print(f"  source: {ref.source}")
    print(f"  registry entries for red-rose-outputs itself: "
          f"{len(REFERENCE_REGISTRY)} (empty — nothing verified)")
    print(f"  spec: {ref.width}x{ref.height} aspect {ref.aspect:.4f} "
          f"font {ref.font} min_contrast {ref.min_contrast} "
          f"margin {ref.safe_margin}")

    # --- good piece: inside margins, gold on dark, even 1080x1920 --------
    good_box = draw_piece(
        OUT / "good.png", (1080, 1920), (26, 18, 11),
        "القلم الحي", (212, 175, 55), NASKH_BOLD, 150, (300, 850))
    good = measure_image(OUT / "good.png", font="Noto Naskh Arabic",
                         text_boxes=[good_box], motion_graphics=False)
    good2_box = draw_piece(
        OUT / "good2.png", (1080, 1920), (26, 18, 11),
        "الوردة الحمراء", (212, 175, 55), NASKH_BOLD, 130, (240, 850))
    good2 = measure_image(OUT / "good2.png", font="Noto Naskh Arabic",
                          text_boxes=[good2_box], motion_graphics=False)

    # --- bad piece: odd width, pale text on pale ground, text at the edge -
    bad_box = draw_piece(
        OUT / "bad.png", (1081, 1920), (200, 190, 150),
        "القلم الحي", (201, 180, 88), NASKH_BOLD, 150, (300, 850),
        clip=True)
    bad = measure_image(OUT / "bad.png", font="Noto Naskh Arabic",
                        text_boxes=[bad_box], motion_graphics=True)

    # --- gates ------------------------------------------------------------
    reports = {}
    for name, piece in (("good", good), ("good2", good2), ("bad", bad)):
        rep = gate_piece(piece, ref)
        reports[name] = rep
        print(f"\ngate {name}: ok={rep.ok}")
        for i in rep.issues:
            print(f"  ISSUE: {i}")
        for w in rep.warns:
            print(f"  warn: {w}")
        print(f"  details: {rep.details}")
    print("\ngate does NOT check:")
    for n in NOT_CHECKED:
        print(f"  - {n}")

    set_ok = check_set_consistency([good, good2])
    print(f"\nset consistency [good, good2]: ok={set_ok.ok} "
          f"issues={set_ok.issues} warns={set_ok.warns}")
    set_bad = check_set_consistency([good, bad])
    print(f"set consistency [good, bad]: ok={set_bad.ok} "
          f"issues={set_bad.issues}")

    (OUT / "gate.json").write_text(json.dumps(
        {k: v.to_dict() for k, v in reports.items()} |
        {"set_good": set_ok.to_dict(), "set_bad": set_bad.to_dict()},
        ensure_ascii=False, indent=2), encoding="utf-8")

    # --- assertions: the gate must pass the good and refuse the bad -------
    assert reports["good"].ok, "good piece must pass the gate"
    assert reports["good2"].ok, "good2 piece must pass the gate"
    assert not reports["bad"].ok, "bad piece must fail the gate"
    bad_text = " ".join(reports["bad"].issues)
    assert "odd dimension" in bad_text, "gate must catch the odd width"
    assert "safe margins" in bad_text or "CLIPPED" in bad_text, \
        "gate must catch text at the edge"
    assert "contrast" in bad_text, "gate must catch the low contrast"
    assert "motion graphics" in bad_text, \
        "gate must catch forbidden motion graphics"
    assert set_ok.ok, "the good series must be consistent"
    assert not set_bad.ok, "the mixed series must fail consistency"
    # contrast sanity: gold on dark is strong, pale on pale is weak
    assert contrast_ratio((212, 175, 55), (26, 18, 11)) >= 4.5
    assert contrast_ratio((201, 180, 88), (200, 190, 150)) < 4.5
    print("\nchecks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
