"""Tests for dimensional spec-sheet model. Run: python3 test_perspective_v2.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from perspective import dimension_sheet_check, nested_radius  # noqa: E402


def test_nested_radius_chain_and_clamp():
    assert nested_radius(24, [1, 11]) == 12.0
    assert nested_radius(10, [6, 6]) == 0.0  # insets consume radius -> square
    assert nested_radius(None, [4]) is None  # TBD stays TBD


def test_sheet_ok_with_tbd():
    layers = [
        {"name": "card", "radius": 24, "style": (2, "solid", "none")},
        {"name": "inner", "radius": 12, "inset": 12, "style": (1, "dash", "none")},
        {"name": "chip", "radius": None, "inset": 4, "style": (1, "solid", "diag")},
    ]
    r = dimension_sheet_check(layers)
    assert r["ok"] and r["tbd"] == ["chip"], r
    assert r["expected"] == {"card": 24, "inner": 12.0, "chip": 8.0}, r


def test_sheet_flags_wrong_radius_and_duplicate_style():
    layers = [
        {"name": "card", "radius": 24, "style": (2, "solid", "none")},
        {"name": "inner", "radius": 20, "inset": 12, "style": (2, "solid", "none")},
    ]
    r = dimension_sheet_check(layers)
    assert not r["ok"] and len(r["errors"]) == 2, r


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)}/{len(tests)} passed")
