#!/usr/bin/env python3
"""Arabic ad-fonts registry tool (Living Pen lesson demo).

Scans a fonts directory, reads each font's name table via fontTools when
available (falling back to filename parsing), verifies that an OFL licence
text exists alongside the fonts, checks basic Arabic coverage, and prints
a usage report for Arabic advertising typography.

Usage:
    python3 arabic_ad_fonts_demo.py [fonts_dir]

No font binaries are copied or modified; this tool only reads metadata.
"""

import os
import sys

ARABIC_BLOCK = range(0x0600, 0x0700)
ARABIC_LETTERS = [0x0627, 0x0628, 0x062A, 0x062B, 0x0644, 0x0645, 0x064A, 0x0629]


def inspect_with_fonttools(path):
    """Return a metadata dict from the font's tables, or None if unavailable."""
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        return None
    try:
        font = TTFont(path, fontNumber=0, lazy=True)
    except Exception as exc:  # unreadable / not a font
        return {"error": "fontTools could not open file: %s" % exc}
    name = font["name"]
    meta = {
        "family": name.getDebugName(1),
        "subfamily": name.getDebugName(2),
        "full_name": name.getDebugName(4),
        "version": name.getDebugName(5),
        "copyright": name.getDebugName(0),
        "licence": name.getDebugName(13),
        "weight": font["OS/2"].usWeightClass,
        "glyphs": font["maxp"].numGlyphs,
        "axes": [],
        "arabic_block": None,
        "arabic_letters_ok": None,
    }
    if "fvar" in font:
        for axis in font["fvar"].axes:
            meta["axes"].append(
                "%s %.0f..%.0f (default %.0f)"
                % (axis.axisTag, axis.minValue, axis.maxValue, axis.defaultValue)
            )
    cmap = font.getBestCmap()
    meta["arabic_block"] = sum(1 for cp in ARABIC_BLOCK if cp in cmap)
    meta["arabic_letters_ok"] = all(cp in cmap for cp in ARABIC_LETTERS)
    font.close()
    return meta


def inspect_from_filename(path):
    """Fallback when fontTools is missing: parse the file name only."""
    base = os.path.splitext(os.path.basename(path))[0]
    parts = base.replace("_", "-").split("-")
    return {
        "family": parts[0],
        "subfamily": parts[1] if len(parts) > 1 else "Regular",
        "full_name": base,
        "version": None,
        "copyright": None,
        "licence": None,
        "weight": None,
        "glyphs": None,
        "axes": ["unknown (fontTools not installed)"],
        "arabic_block": None,
        "arabic_letters_ok": None,
        "fallback": True,
    }


def find_ofl_texts(directory, family):
    """Return OFL licence files in the directory (matched loosely to family)."""
    found = []
    for entry in sorted(os.listdir(directory)):
        if entry.lower().endswith((".txt", ".md")) and "ofl" in entry.lower():
            with open(os.path.join(directory, entry), "r", errors="replace") as fh:
                text = fh.read()
            matched = family.lower() in text.lower() or family.lower() in entry.lower()
            found.append((entry, matched, "SIL Open Font License" in text))
    return found


def role_advice(family, axes, weight):
    """Display-role advice for Arabic advertising typography."""
    if family and family.lower() == "lalezar":
        return "DISPLAY headline face: use large, short Arabic headlines; never for body text."
    if axes:
        return (
            "VARIABLE workhorse: use wght 200-300 for captions, 400-600 for body, "
            "700-900 for bold headlines; slnt only for emphasis, never for body."
        )
    if weight and weight >= 700:
        return "BOLD display face: headlines and call-outs only."
    return "TEXT face: body copy, subtitles, and secondary lines."


def main(argv):
    directory = argv[1] if len(argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    if not os.path.isdir(directory):
        print("ERROR: not a directory: %s" % directory)
        return 2
    font_files = sorted(
        f for f in os.listdir(directory) if f.lower().endswith((".ttf", ".otf"))
    )
    print("Arabic ad-fonts registry report")
    print("directory: %s" % directory)
    print("fonts found: %d" % len(font_files))
    print()
    for fname in font_files:
        path = os.path.join(directory, fname)
        size = os.path.getsize(path)
        meta = inspect_with_fonttools(path)
        if meta is None:
            meta = inspect_from_filename(path)
            print("[%s] (metadata via filename fallback - fontTools missing)" % fname)
        else:
            print("[%s]" % fname)
        if "error" in meta:
            print("  ERROR: %s" % meta["error"])
            continue
        print("  family: %s | subfamily: %s | full: %s"
              % (meta["family"], meta["subfamily"], meta["full_name"]))
        print("  version: %s | size: %d bytes | glyphs: %s | weight class: %s"
              % (meta["version"], size, meta["glyphs"], meta["weight"]))
        if meta["axes"]:
            print("  variable axes: %s" % "; ".join(meta["axes"]))
        else:
            print("  variable axes: none (static font)")
        if meta["arabic_block"] is not None:
            print("  Arabic block U+0600-06FF coverage: %d/256 codepoints" % meta["arabic_block"])
            print("  core Arabic letters present: %s" % meta["arabic_letters_ok"])
        ofl = find_ofl_texts(directory, meta["family"] or "")
        if ofl:
            for entry, matched, is_ofl in ofl:
                print("  licence file: %s (mentions family: %s, OFL text: %s)"
                      % (entry, matched, is_ofl))
        else:
            print("  licence file: NONE FOUND - do not use this font commercially")
        print("  role: %s" % role_advice(meta["family"], meta["axes"], meta["weight"]))
        print()
    print("Usage rules reminder:")
    print("  - OFL fonts may be used, embedded and bundled, but never sold alone.")
    print("  - Keep the OFL text next to any font you ship; never commit font")
    print("    binaries to the public living-pen repo (metadata and rules only).")
    print("  - Pair one display face (Lalezar) with one variable text face (Cairo).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
