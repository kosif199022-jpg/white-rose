"""Tests for film_camera. Run: python3 -m pytest test_film_camera.py
or: python3 test_film_camera.py"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_camera import (camera_transform, dolly_parallax,
                         handheld_shake, pan, tilt, zoom)


def _frame(w=120, h=80):
    f = np.zeros((h, w, 3), dtype=np.uint8)
    f[:, :, 0] = np.arange(w, dtype=np.uint8)[None, :]
    f[:, :, 1] = 100
    f[:, :, 2] = 200
    return f


def test_pan_shifts_content():
    f = _frame()
    out = pan(f, 0.1, 0.0)
    assert out.shape == f.shape
    assert not np.array_equal(out, f)


def test_pan_zero_is_identity():
    f = _frame()
    assert np.array_equal(pan(f, 0.0, 0.0), f)


def test_tilt_is_vertical_pan():
    f = _frame()
    assert np.array_equal(tilt(f, 0.1), pan(f, 0.0, 0.1))


def test_zoom_push_in_changes_frame():
    f = _frame()
    out = zoom(f, 1.5)
    assert out.shape == f.shape
    assert not np.array_equal(out, f)
    # Zooming about the centre keeps the centre pixel (nearly) fixed.
    assert abs(int(out[40, 60, 0]) - int(f[40, 60, 0])) <= 2


def test_zoom_rejects_nonpositive_scale():
    try:
        zoom(_frame(), 0.0)
    except ValueError:
        return
    raise AssertionError("zero scale accepted")


def test_handheld_shake_deterministic_and_bounded():
    a = handheld_shake(1.234, 3.0)
    b = handheld_shake(1.234, 3.0)
    assert a == b
    assert abs(a[0]) <= 3.0 and abs(a[1]) <= 3.0
    assert handheld_shake(0.0, 3.0) != handheld_shake(0.5, 3.0)


def test_camera_transform_push_in_progresses():
    f = _frame()
    early = camera_transform(f, 0.1, 3.0, {"kind": "push-in", "zoom": 0.3})
    late = camera_transform(f, 2.9, 3.0, {"kind": "push-in", "zoom": 0.3})
    assert not np.array_equal(early, late)
    # At t=0 the push-in is (nearly) the original frame.
    assert np.array_equal(camera_transform(f, 0.0, 3.0,
                                          {"kind": "push-in", "zoom": 0.3}),
                          f)


def test_camera_transform_pull_out_reverses():
    f = _frame()
    start = camera_transform(f, 0.0, 3.0, {"kind": "pull-out", "zoom": 0.3})
    end = camera_transform(f, 3.0, 3.0, {"kind": "pull-out", "zoom": 0.3})
    assert not np.array_equal(start, end)
    assert np.array_equal(end, f)


def test_camera_transform_unknown_kind_rejected():
    try:
        camera_transform(_frame(), 0.0, 1.0, {"kind": "orbit"})
    except ValueError:
        return
    raise AssertionError("unknown kind accepted")


def test_dolly_parallax_near_moves_more_than_far():
    layer = lambda d: {"image": np.zeros((80, 120, 4), dtype=np.uint8),
                       "depth": d, "x": 0, "y": 0}
    out = dolly_parallax([layer(0.0), layer(4.0)], 3.0, 3.0, pan_frac=0.2)
    near, far = out[0], out[1]
    assert abs(near["x"]) > abs(far["x"])
    assert near["scale"] > far["scale"] > 1.0


def test_dolly_parallax_rejects_bad_duration():
    try:
        dolly_parallax([], 0.0, 0.0)
    except ValueError:
        return
    raise AssertionError("zero duration accepted")


def test_camera_transform_with_track():
    f = _frame()
    track = [{"t": 0.0, "value": 0.0, "ease": "linear"},
             {"t": 1.0, "value": 1.0, "ease": "linear"}]
    out = camera_transform(f, 1.5, 3.0,
                           {"kind": "pan", "dx": 0.2, "track": track})
    assert out.shape == f.shape
    assert not np.array_equal(out, f)


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
