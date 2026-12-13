"""Tests for film_lighting. Run: python3 -m pytest test_film_lighting.py
or: python3 test_film_lighting.py"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_lighting import (apply_film_style, fade, glow,
                           grade_dual_scheme, sun_position, time_of_day,
                           vignette)


def _frame(w=120, h=80):
    f = np.zeros((h, w, 3), dtype=np.uint8)
    f[:] = (150, 150, 150)
    f[30:50, 50:70] = (250, 250, 250)  # bright patch for the glow
    return f


def test_time_of_day_modes_change_frame():
    f = _frame()
    for mode in ("day", "dusk", "night", "dawn"):
        out = time_of_day(f, mode)
        assert out.shape == f.shape and out.dtype == np.uint8
    assert not np.array_equal(time_of_day(f, "night"), f)
    assert time_of_day(f, "night").mean() < f.mean()
    assert time_of_day(f, "dusk")[0, 0, 0] > time_of_day(f, "dusk")[0, 0, 2]


def test_time_of_day_strength_zero_is_identity():
    f = _frame()
    assert np.array_equal(time_of_day(f, "night", strength=0.0), f)


def test_time_of_day_unknown_mode_rejected():
    try:
        time_of_day(_frame(), "eclipse")
    except ValueError:
        return
    raise AssertionError("unknown mode accepted")


def test_vignette_darkens_corners_more_than_centre():
    f = _frame()
    out = vignette(f, strength=0.8)
    assert out.shape == f.shape
    assert out[0, 0].mean() < out[40, 60].mean()
    assert out[40, 60].mean() == f[40, 60].mean()  # exact centre untouched


def test_vignette_strength_zero_is_identity():
    f = _frame()
    assert np.array_equal(vignette(f, strength=0.0), f)


def test_glow_brightens_bright_patch_only():
    f = _frame()
    out = glow(f, threshold=200.0, strength=1.0, blur_radius=6)
    # The bright patch and its halo gain; a dark corner does not.
    assert out[40, 60].mean() >= f[40, 60].mean()
    assert out[0, 0].mean() == f[0, 0].mean()


def test_grade_dual_scheme_changes_frame():
    f = _frame()
    out = grade_dual_scheme(f, 35.0, 210.0, strength=1.0)
    assert out.shape == f.shape
    assert not np.array_equal(out, f)


def test_grade_strength_zero_is_identity():
    f = _frame()
    assert np.array_equal(grade_dual_scheme(f, 35, 210, strength=0.0), f)


def test_apply_film_style_known_styles():
    f = _frame()
    for style in ("ink_wash", "watercolor", "chalkboard", "ukiyoe"):
        out = apply_film_style(f, style)
        assert out.shape == f.shape and out.dtype == np.uint8


def test_fade_endpoints():
    f = _frame()
    assert np.array_equal(fade(f, 0.0), f)
    assert np.all(fade(f, 1.0) == 0)
    mid = fade(f, 0.5)
    assert abs(mid.mean() - f.mean() / 2.0) < 1.0


def test_sun_rises_over_duration():
    _, y0 = sun_position(0.0, 6.0, (1080, 1920))
    _, y1 = sun_position(6.0, 6.0, (1080, 1920))
    assert y1 < y0  # y decreases = sun climbs
    x0, _ = sun_position(0.0, 6.0, (1080, 1920))
    assert abs(x0 - 1080 * 0.68) < 1.0


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
