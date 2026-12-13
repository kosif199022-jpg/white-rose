"""Index of the AI Style Atlas taxonomy (categories + counts only).

Source: ``teach/attachments/ai-style-atlas-prompts.md`` — distilled from
``ai-style-atlas-prompts-FULL.txt`` (Futurepedia AI Style Atlas,
86 entries in 14 families, read 2026-12-03). The source file declares
**no licence and no copyright notice**; the lesson distils style
knowledge in the Pen's own words.

This module indexes ONLY the taxonomy: family names, entry numbers
and entry names, and the lesson's own topic->family guidance.
**No prompt text is reproduced anywhere here** — entry names are
titles, not prompts. Nothing from the atlas's code or prompt bodies
is embedded.

The repo itself (kosif199022-jpg/ai-style-atlas-prompts) is INDEX-ONLY:
a one-line README plus an opaque 2.4 MB zip that was never inspected,
so this index is the complete, verified taxonomy from the attachments
track — 86 entries, 14 families — and nothing more.

Use it to pick a family before a look (lesson rule 1), to check a
style's family, and to suggest families for a topic (lesson rules
2, 31-35). Style *rendering* itself lives in the Pen's own style
modules (e.g. ``film_styles.py``); this module only points at names.

Pure standard library. Deterministic. Strict input validation.

Run:  PYTHONPATH=engine python3 engine/style_atlas_index.py
"""
from __future__ import annotations

import re

# The full taxonomy: family -> [(entry number, entry name), ...].
# Entry names are titles from the documented index (lesson table);
# no prompt text is stored.
CATEGORIES = {
    "Popular Explainer Looks": [
        (1, "Flat-Vector Science"), (6, "Tech Glow Explainer"),
        (7, "Papercraft Models"), (9, "Manim-Style Math"),
        (11, "Editorial Essay Collage"), (13, "Product Launch Reveal"),
        (20, "Kawaii Anime"),
    ],
    "Painterly": [
        (2, "Watercolor Wash"), (25, "Cathedral Glass"),
        (32, "Sumi-e Ink Wash"), (38, "Impasto Night"),
        (49, "Gouache Travel Poster"), (71, "Pointillist Afternoon"),
    ],
    "Paper & Craft": [
        (3, "Shadow Puppet Theatre"), (18, "Claymation Set"),
        (24, "Cut-Paper Diorama"), (28, "Origami Studio"),
        (35, "Punk Zine Collage"), (44, "Felt & Patchwork"),
        (57, "Cross-Stitch Sampler"),
    ],
    "Hand-Drawn": [
        (4, "Whiteboard Explainer"), (23, "Chalkboard Lesson"),
        (33, "Etch A Sketch Toy"), (37, "Engineering Blueprint"),
        (50, "Napkin Sketch"), (68, "Ballpoint Notebook"),
        (78, "Sketchbook Graphite"),
    ],
    "Cosmic & Psychedelic": [
        (5, "Psychedelic Poster"), (34, "Cosmic Star Chart"),
    ],
    "Light & Imaging": [
        (8, "1940s Film Noir"), (12, "Bioluminescent Deep Sea"),
        (19, "Neon Sign at Night"), (30, "Holographic Foil Card"),
        (36, "Thermal Camera"), (43, "Light Painting"),
        (52, "Radiograph on Lightbox"),
    ],
    "Illustration": [
        (10, "Illuminated Manuscript"), (41, "Manga Page"),
        (47, "Tarot Card"), (60, "Botanical Plate"),
        (62, "Byzantine Mosaic"), (64, "Sticky-Note Wall"),
        (73, "Patent Drawing"),
    ],
    "Print": [
        (14, "Halftone Pop Panel"), (17, "Risograph Zine"),
        (29, "Linocut Relief Print"), (42, "Wood Type Letterpress"),
        (65, "Vintage Newsprint"), (80, "Silkscreen Grid"),
    ],
    "Dimensional": [
        (15, "Isometric Pastel"), (31, "Voxel Diorama"),
        (40, "Low-Poly Faceted"), (46, "Glassmorphism UI"),
        (56, "Soft 3D Clay"), (66, "Hidden-Line Wireframe"),
    ],
    "Retro Digital": [
        (16, "Oscilloscope Vector Art"), (22, "16-Bit Pixel Odyssey"),
        (45, "Phosphor Terminal"), (59, "Pocket Monochrome"),
        (72, "Vector Arcade 1980"), (79, "Teletext Page"),
        (82, "ASCII Demoscene"), (85, "MacPaint 1984"),
    ],
    "Art & Design Movements": [
        (21, "Ukiyo-e Woodblock"), (51, "Art Deco Foil"),
        (58, "Constructivist Propaganda"), (67, "Memphis Group"),
        (74, "Bauhaus Poster"), (83, "International Typographic Style"),
    ],
    "Data & Information": [
        (26, "Editorial Chart"), (48, "Transit Map"),
        (55, "ISOTYPE Pictograms"), (70, "Topographic Survey"),
        (77, "Ridgeline"), (84, "Flow Field"),
    ],
    "Retro UI & Neon": [
        (27, "Synthwave Outrun"), (39, "Win95 Desktop"),
        (53, "Vaporwave"), (63, "Y2K Liquid Chrome"),
        (75, "Bitmap Paint Doodle"),
    ],
    "Generative & Type": [
        (54, "Ebru Paper Marbling"), (61, "Kinetic Type"),
        (69, "Op Art Sphere"), (76, "Nail & Thread String Art"),
        (81, "Guilloché Security Print"), (86, "Multi-scale Truchet"),
    ],
}

# Topic-kind -> families, from the lesson's own guidance (rules 2, 31-35).
# Keys are lowercase topic keywords; values are family names in
# preference order. A topic may match several keywords; all matching
# families are returned, most specific first.
TOPIC_FAMILIES = {
    "data": ["Data & Information"],
    "chart": ["Data & Information"],
    "money": ["Data & Information"],
    "map": ["Data & Information"],
    "craft": ["Paper & Craft"],
    "paper": ["Paper & Craft"],
    "code": ["Retro Digital", "Retro UI & Neon"],
    "terminal": ["Retro Digital"],
    "machine": ["Retro Digital", "Retro UI & Neon"],
    "computer": ["Retro Digital", "Retro UI & Neon"],
    "ocean": ["Light & Imaging"],
    "sea": ["Light & Imaging"],
    "history": ["Illustration", "Painterly"],
    "sacred": ["Illustration", "Painterly"],
    "old": ["Illustration", "Print"],
    "young": ["Popular Explainer Looks", "Paper & Craft", "Dimensional"],
    "kids": ["Popular Explainer Looks", "Paper & Craft", "Dimensional"],
    "expert": ["Data & Information", "Popular Explainer Looks"],
    "science": ["Popular Explainer Looks", "Data & Information"],
    "math": ["Popular Explainer Looks", "Data & Information"],
}

# Sanity check at import time: the documented totals must hold.
_TOTAL = sum(len(v) for v in CATEGORIES.values())
assert _TOTAL == 86, f"taxonomy must hold 86 entries, found {_TOTAL}"
assert len(CATEGORIES) == 14, "taxonomy must hold 14 families"
_NUMBERS = sorted(n for entries in CATEGORIES.values() for n, _ in entries)
assert _NUMBERS == list(range(1, 87)), "entry numbers must be 1..86 exactly once"


def _normalise_category(name):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("category must be a non-empty string")
    lowered = name.strip().lower()
    for family in CATEGORIES:
        if family.lower() == lowered:
            return family
    raise ValueError(f"unknown category: {name!r}")


def list_categories():
    """All 14 families with their entry counts, largest first."""
    return sorted(
        ((family, len(entries)) for family, entries in CATEGORIES.items()),
        key=lambda item: (-item[1], item[0]))


def category_count(category):
    """Number of entries in one family (case-insensitive name)."""
    return len(CATEGORIES[_normalise_category(category)])


def total_entries():
    """Total indexed entries: 86."""
    return _TOTAL


def entries_in_category(category):
    """[(number, name), ...] for one family, in entry-number order."""
    return sorted(CATEGORIES[_normalise_category(category)])


def entry_by_number(number):
    """(family, name) for one atlas entry number (1..86)."""
    if not isinstance(number, int) or isinstance(number, bool) \
            or not 1 <= number <= 86:
        raise ValueError("number must be an int in 1..86")
    for family, entries in CATEGORIES.items():
        for n, name in entries:
            if n == number:
                return family, name
    raise ValueError(f"no entry numbered {number}")  # pragma: no cover


def search(query, *, category=None):
    """Search entry names by substring (case-insensitive).

    ``category`` optionally restricts the search to one family.
    Returns [(number, name, family), ...] in entry-number order.
    The query matches names only — there is no prompt text to search.
    """
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be a non-empty string")
    needle = query.strip().lower()
    families = [CATEGORIES[_normalise_category(category)]] \
        if category is not None else list(CATEGORIES.values())
    family_names = ([_normalise_category(category)] if category is not None
                    else list(CATEGORIES))
    results = []
    for family, entries in zip(family_names, families):
        for number, name in entries:
            if needle in name.lower():
                results.append((number, name, family))
    return sorted(results)


def suggest_families_for_topic(topic):
    """Suggest families for a topic, from the lesson's topic guidance.

    Matches lowercase keywords in the topic against TOPIC_FAMILIES;
    returns family names in preference order, deduplicated. Returns an
    empty list when the topic matches no documented keyword — the
    caller then picks a family by hand (rule 1: name the family first).
    """
    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("topic must be a non-empty string")
    words = set(re.findall(r"[a-z]+", topic.lower()))
    suggested = []
    for keyword, families in TOPIC_FAMILIES.items():
        if keyword in words:
            for family in families:
                if family not in suggested:
                    suggested.append(family)
    return suggested


def describe_entry(number):
    """One-line description of an entry: number, name, family, family size."""
    family, name = entry_by_number(number)
    return (f"#{number:02d} {name} — {family} "
            f"({len(CATEGORIES[family])} entries in family)")


# ---------------------------------------------------------------------------
# Demo / self-check
# ---------------------------------------------------------------------------

def _demo():
    checks = []

    assert total_entries() == 86 and len(list_categories()) == 14
    checks.append(f"taxonomy: {total_entries()} entries in "
                  f"{len(list_categories())} families")

    largest = list_categories()[0]
    assert largest == ("Retro Digital", 8), largest
    smallest = list_categories()[-1]
    assert smallest == ("Cosmic & Psychedelic", 2), smallest
    checks.append(f"largest family: {largest[0]} ({largest[1]}); "
                  f"smallest: {smallest[0]} ({smallest[1]})")

    assert category_count("retro digital") == 8
    assert [n for n, _ in entries_in_category("Data & Information")] == \
        [26, 48, 55, 70, 77, 84]
    checks.append("category lookup (case-insensitive) + ordered entries: ok")

    family, name = entry_by_number(9)
    assert (family, name) == ("Popular Explainer Looks", "Manim-Style Math")
    checks.append(f"entry #09: {describe_entry(9)}")

    hits = search("paper")
    assert ("Ebru Paper Marbling" in [n for _, n, _ in hits]
            and "Manga Page" not in [n for _, n, _ in hits])
    checks.append(f"search 'paper': {len(hits)} hits "
                  f"({', '.join(n for _, n, _ in hits)})")

    hits = search("terminal", category="Retro Digital")
    assert hits == [(45, "Phosphor Terminal", "Retro Digital")]
    checks.append("search 'terminal' in Retro Digital: 1 hit")

    assert suggest_families_for_topic("ocean biology") == ["Light & Imaging"]
    assert suggest_families_for_topic("how AI learns") == []
    assert suggest_families_for_topic("money and data") == ["Data & Information"]
    checks.append("topic suggestions: ocean -> Light & Imaging; "
                  "money/data -> Data & Information; unmatched -> []")

    try:
        entry_by_number(87)
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
    try:
        _normalise_category("No Such Family")
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
    checks.append("invalid entry number / category rejected: ok")

    for line in checks:
        print(line)
    print("checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(_demo())
