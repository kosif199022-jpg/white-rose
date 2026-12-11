"""Tests for film_lighting value layering / low-sun / night (v2).

Run: python3 -m pytest test_film_lighting_v2.py
or: python3 test_film_lighting_v2.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_lighting import (  # noqa: E402
    GRADE_KNOBS, LOW_SUN, NIGHT_LIGHT, VALUE_LAYERS,
    auto_grade_rounds_plan, cast_shadow, grade_knobs_plan, low_sun,
    night_lighting, shadow_throw_plan, value_layering,
)


def _frame():
    # Left: near-white core; middle: saturated red body;
    # right: dark rim. 30x90, three bands.
    f = np.zeros((30, 90, 3), dtype=np.uint8)
    f[:, :30] = (250, 245, 240)   # white-hot core
    f[:, 30:60] = (200, 40, 30)   # saturated red body
    f[:, 60:] = (20, 25, 30)      # dark rim
    return f


def test_value_layer_thresholds():
    assert VALUE_LAYERS["core_threshold"] == 0.85
    assert VALUE_LAYERS["rim_threshold"] == 0.35
    assert VALUE_LAYERS["body_saturation"] == 1.25
    assert VALUE_LAYERS["rim_darken"] == 0.75


def test_value_layering_core_stays_white():
    out = value_layering(_frame())
    assert out.shape == _frame().shape
    core = out[:, :30].astype(float).mean()
    assert core >= 248.0  # white-hot core is lifted toward white


def test_value_layering_body_gains_saturation():
    f = _frame()
    out = value_layering(f)
    # Saturated body: red channel grows relative to green/blue.
    before = f[:, 30:60].astype(float)
    after = out[:, 30:60].astype(float)
    before_spread = before[..., 0].mean() - before[..., 1].mean()
    after_spread = after[..., 0].mean() - after[..., 1].mean()
    assert after_spread > before_spread


def test_value_layering_rim_darkens():
    f = _frame()
    out = value_layering(f)
    assert out[:, 60:].astype(float).mean() < f[:, 60:].astype(float).mean()
    assert out[:, 60:].astype(float).mean() <= 30 * 0.75 + 1.0


def test_value_layering_strength_zero_is_identity():
    f = _frame()
    assert np.array_equal(value_layering(f, strength=0.0), f)


def test_low_sun_constants_and_warmth():
    assert LOW_SUN["tint"] == (1.14, 0.86, 0.58)
    assert LOW_SUN["sun_elevation_deg"] == 8.0
    assert LOW_SUN["colour_temp_k"] == 3200
    f = np.full((40, 40, 3), 150, dtype=np.uint8)
    out = low_sun(f)
    # Warm: red rises relative to blue.
    assert out[..., 0].astype(float).mean() > out[..., 2].astype(float).mean()
    # Warmth grows toward the bottom of the frame.
    assert out[-1, :, 0].astype(float).mean() > \
        out[0, :, 0].astype(float).mean()


def test_low_sun_strength_zero_is_identity():
    f = np.full((20, 20, 3), 150, dtype=np.uint8)
    assert np.array_equal(low_sun(f, strength=0.0), f)


def test_night_lighting_constants_and_cool_dark():
    assert NIGHT_LIGHT["tint"] == (0.58, 0.68, 1.02)
    assert NIGHT_LIGHT["colour_temp_k"] == 7000
    f = np.full((40, 40, 3), 150, dtype=np.uint8)
    out = night_lighting(f)
    # Cool and dark: blue is the strongest channel, mean well below 150.
    assert out[..., 2].astype(float).mean() > out[..., 0].astype(float).mean()
    assert out.astype(float).mean() < 110.0
    # Moonlight from above: the top stays brighter than the bottom.
    assert out[0, :, :].astype(float).mean() > \
        out[-1, :, :].astype(float).mean()


def test_night_lighting_strength_zero_is_identity():
    f = np.full((20, 20, 3), 150, dtype=np.uint8)
    assert np.array_equal(night_lighting(f, strength=0.0), f)


def test_grade_knobs_neutral_and_changed():
    r = grade_knobs_plan({"exposure": 0.5, "saturation": -20})
    assert len(r["knobs"]) == 10 and len(GRADE_KNOBS) == 10
    assert r["changed"] == ["exposure", "saturation"]
    assert r["knobs"]["contrast"] == 0.0
    assert r["steps"] == ["knobs:16-bit-float"]


def test_grade_knobs_log_needs_lut():
    r = grade_knobs_plan(log_profile="D-Log M")
    assert r["steps"][0] == "lut:built-in-d-log-m->rec709"
    try:
        grade_knobs_plan(log_profile="d-log")
        assert False
    except ValueError:
        pass
    assert grade_knobs_plan(log_profile="d-log", lut="dji.cube")["steps"][0] == "lut:dji.cube->rec709"


def test_grade_knobs_rejects_unknown_and_range():
    for bad in ({"gain": 1}, {"exposure": 4}, {"tint": -101}):
        try:
            grade_knobs_plan(bad); assert False
        except ValueError:
            pass


def test_auto_grade_rounds_converge_and_cap():
    r = auto_grade_rounds_plan([8.0, 2.0, 0.3, 0.1])
    assert r == {"rounds_run": 3, "deltas": [8.0, 2.0, 0.3],
                 "converged": True, "capped": False}
    r2 = auto_grade_rounds_plan([9.0, 7.0, 5.0, 1.0])
    assert r2["rounds_run"] == 3 and not r2["converged"] and r2["capped"]


# --- Cast shadow by light elevation (pixelcore v0.2.0 study) ---

def test_shadow_throw_plan_math():
    # 45 deg, height 100: length 100, azimuth 0 throws it right.
    p = shadow_throw_plan(45, 0, 100)
    assert p["length_px"] == 100.0
    assert p["dx_px"] == 100.0 and p["dy_px"] == 0.0
    # Azimuth 90 throws it straight down the frame.
    p = shadow_throw_plan(45, 90, 100)
    assert p["dx_px"] == 0.0 and p["dy_px"] == 100.0
    # Azimuth 180 throws it left.
    p = shadow_throw_plan(45, 180, 100)
    assert p["dx_px"] == -100.0 and p["dy_px"] == 0.0


def test_shadow_throw_overhead_is_zero():
    p = shadow_throw_plan(90, 0, 100)
    assert p["length_px"] == 0.0
    assert p["dx_px"] == 0.0 and p["dy_px"] == 0.0


def test_shadow_throw_low_sun_is_longest():
    # The low sun (8 deg, LOW_SUN) throws ~7.1x the height.
    low = shadow_throw_plan(LOW_SUN["sun_elevation_deg"], 0, 100)
    high = shadow_throw_plan(45, 0, 100)
    assert low["length_px"] > high["length_px"]
    assert abs(low["length_px"] - 100 / 0.14054083470239144) < 0.01
    assert low["blur_radius"] > high["blur_radius"]  # long = soft


def test_shadow_throw_rejects_bad_inputs():
    for bad in ((0, 0, 100), (91, 0, 100), (-5, 0, 100),
                (45, 360, 100), (45, -1, 100), (45, 0, -1),
                (45, 0, 100, 0.0), (45, 0, 100, 1.5),
                (45, 0, 100, 0.45, 0.0), (45, 0, 100, 0.45, 65.0)):
        try:
            shadow_throw_plan(*bad); assert False
        except ValueError:
            pass


def _shadow_scene():
    # Uniform bright ground, one 10x10 dark pillar silhouette at x 20..29.
    f = np.full((60, 120, 3), 200, dtype=np.uint8)
    m = np.zeros((60, 120), dtype=np.float64)
    m[20:30, 20:30] = 1.0
    return f, m


def test_cast_shadow_strength_zero_is_identity():
    f, m = _shadow_scene()
    p = shadow_throw_plan(45, 0, 20)
    assert np.array_equal(cast_shadow(f, m, p, strength=0.0), f)


def test_cast_shadow_darkens_offset_region_not_source():
    f, m = _shadow_scene()
    # 45 deg, height 20, azimuth 0: shadow lands 20 px to the right.
    p = shadow_throw_plan(45, 0, 20)
    out = cast_shadow(f, m, p)
    assert out.shape == f.shape
    # Shadow centre (x ~45, y ~25) is clearly darker than the ground.
    assert out[25, 45].astype(float).mean() < 200 - 40
    # The pillar's own footprint is untouched by its shadow.
    assert np.array_equal(out[25, 25], f[25, 25])
    # Far from both, the ground is untouched.
    assert np.array_equal(out[5, 5], f[5, 5])


def test_cast_shadow_deterministic_and_rgba():
    f, m = _shadow_scene()
    p = shadow_throw_plan(30, 120, 40)
    a = cast_shadow(f, m, p)
    b = cast_shadow(f, m, p)
    assert np.array_equal(a, b)
    f4 = np.concatenate([f, np.full((60, 120, 1), 255, dtype=np.uint8)],
                        axis=2)
    out4 = cast_shadow(f4, m, p)
    assert out4.shape == f4.shape
    assert np.all(out4[..., 3] == 255)  # alpha preserved


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
