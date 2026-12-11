"""Tests for colour day-night palette. Run: python3 test_colour_v2.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from colour import DAY_NIGHT_STOPS, day_night_palette  # noqa: E402


def test_exact_at_stops():
    for hour, sky, shadow, light in DAY_NIGHT_STOPS:
        p = day_night_palette(hour)
        assert p["sky"] == sky and p["shadow"] == shadow and p["light"] == light


def test_midpoint_and_wrap():
    # 7:00 is halfway dawn(6) -> morning(8); 24 wraps to 0; -1 == 23.
    p = day_night_palette(7.0)
    assert p["sky"] == (210, 196, 188), p
    assert day_night_palette(24.0) == day_night_palette(0.0)
    assert day_night_palette(-1.0)["hour"] == 23.0
    night = day_night_palette(23.0)["sky"]
    assert all(0 <= c <= 255 for c in night)


def test_noon_brighter_than_midnight():
    noon = sum(day_night_palette(12.0)["sky"])
    midnight = sum(day_night_palette(0.0)["sky"])
    assert noon > midnight + 300


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)}/{len(tests)} passed")
