"""Tests for film_composite. Run: python3 -m pytest test_film_composite.py
or: python3 test_film_composite.py"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_composite import (alpha_over, composite_layers, crossfade,
                            green_screen_key, resize_frame,
                            wipe_transition)


def _base(w=100, h=80, colour=(10, 20, 30)):
    f = np.zeros((h, w, 3), dtype=np.uint8)
    f[:] = colour
    return f


def _overlay(w=20, h=20, colour=(200, 100, 50), alpha=255):
    f = np.zeros((h, w, 4), dtype=np.uint8)
    f[..., :3] = colour
    f[..., 3] = alpha
    return f


def test_alpha_over_opaque_replaces():
    out = alpha_over(_base(), _overlay(), 10, 10)
    assert out.shape == _base().shape
    assert tuple(out[15, 15]) == (200, 100, 50)
    assert tuple(out[0, 0]) == (10, 20, 30)


def test_alpha_over_semi_transparent_blends():
    out = alpha_over(_base(), _overlay(alpha=128), 0, 0)
    # 128/255 blend of (200,100,50) over (10,20,30).
    assert 95 <= int(out[0, 0, 0]) <= 115
    assert 55 <= int(out[0, 0, 1]) <= 70


def test_alpha_over_transparent_is_identity():
    out = alpha_over(_base(), _overlay(alpha=0), 0, 0)
    assert np.array_equal(out, _base())


def test_alpha_over_clips_overhang():
    out = alpha_over(_base(), _overlay(), 95, 75)
    assert out.shape == _base().shape
    assert tuple(out[79, 99]) == (200, 100, 50)


def test_composite_layers_depth_order():
    far = _overlay(colour=(255, 0, 0))
    near = _overlay(colour=(0, 0, 255))
    out = composite_layers(_base(), [
        {"image": near, "x": 0, "y": 0, "depth": 0.0},
        {"image": far, "x": 0, "y": 0, "depth": 5.0},
    ])
    # Near (blue) is drawn last, so it wins where they overlap.
    assert tuple(out[5, 5]) == (0, 0, 255)


def test_green_screen_key_removes_background():
    f = np.zeros((40, 40, 3), dtype=np.uint8)
    f[:] = (0, 200, 0)
    f[10:30, 10:30] = (200, 60, 50)  # subject
    keyed = green_screen_key(f)
    assert keyed.shape == (40, 40, 4)
    assert keyed[0, 0, 3] == 0        # background transparent
    assert keyed[20, 20, 3] == 255    # subject opaque
    assert tuple(keyed[20, 20, :3]) == (200, 60, 50)


def test_wipe_transition_endpoints_and_mid():
    a = _base(colour=(255, 0, 0))
    b = _base(colour=(0, 0, 255))
    assert np.array_equal(wipe_transition(a, b, 0.0, "left"), a)
    assert np.array_equal(wipe_transition(a, b, 1.0, "left"), b)
    mid = wipe_transition(a, b, 0.5, "left")
    assert tuple(mid[40, 10]) == (255, 0, 0)   # left still A
    assert tuple(mid[40, 90]) == (0, 0, 255)   # right already B


def test_wipe_unknown_direction_rejected():
    try:
        wipe_transition(_base(), _base(), 0.5, "diagonal")
    except ValueError:
        return
    raise AssertionError("unknown direction accepted")


def test_crossfade_midpoint():
    a = _base(colour=(0, 0, 0))
    b = _base(colour=(200, 200, 200))
    mid = crossfade(a, b, 0.5)
    assert abs(int(mid[0, 0, 0]) - 100) <= 1
    assert np.array_equal(crossfade(a, b, 0.0), a)
    assert np.array_equal(crossfade(a, b, 1.0), b)


def test_resize_frame_shape():
    out = resize_frame(_base(), 50, 40)
    assert out.shape == (40, 50, 3)


def test_mismatched_frames_rejected():
    try:
        crossfade(_base(), _base(w=50), 0.5)
    except ValueError:
        return
    raise AssertionError("mismatched frames accepted")


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
