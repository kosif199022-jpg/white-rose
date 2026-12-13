"""Tests for film_character. Run: python3 -m pytest test_film_character.py
or: python3 test_film_character.py"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_character import (apply_squash_stretch, arm_wave_angle,
                            bird_on_c_curve, blink_open,
                            breathing_stretch, draw_bird, draw_walker,
                            gait_solver_check, gait_solver_plan,
                            gait_solver_report, gait_solver_text,
                            gait_solve, head_turn_offset, walk_cycle_phase,
                            walk_position)


def test_walker_sprite_shape_and_alpha():
    s = draw_walker(phase=0.0)
    assert s.shape == (260, 200, 4) and s.dtype == np.uint8
    assert s[..., 3].max() == 255  # opaque pixels exist
    assert s[..., 3].min() == 0   # transparent background exists


def test_walker_phases_differ():
    a = draw_walker(phase=0.0)
    b = draw_walker(phase=0.25)
    assert not np.array_equal(a, b)


def test_walk_cycle_phase_wraps():
    assert walk_cycle_phase(0.0) == 0.0
    assert abs(walk_cycle_phase(0.5) - 0.5) < 1e-9  # half a cycle at 0.5 s
    assert abs(walk_cycle_phase(1.0) - 0.0) < 1e-9  # full cycle at 1 s


def test_walk_position_linear():
    assert walk_position(0.0, -100, 50) == -100.0
    assert walk_position(2.0, -100, 50) == 0.0


def test_breathing_stretch_oscillates_and_neutral_at_zero():
    assert abs(breathing_stretch(0.0) - 1.0) < 1e-9
    assert breathing_stretch(1.0, 0.25, 0.06) > 1.0  # in-breath at 1s
    assert breathing_stretch(3.0, 0.25, 0.06) < 1.0  # out-breath at 3s


def test_squash_stretch_keeps_area_and_feet():
    s = draw_walker(phase=0.0)
    out = apply_squash_stretch(s, 1.2)
    assert out.shape == s.shape
    # Feet stay planted: bottom rows still contain opaque pixels.
    assert out[-1, :, 3].max() > 0 or out[-5:, :, 3].max() > 0
    # Area (opaque pixel count) is roughly preserved.
    before = int((s[..., 3] > 0).sum())
    after = int((out[..., 3] > 0).sum())
    assert abs(after - before) / before < 0.15


def test_squash_stretch_rejects_nonpositive():
    try:
        apply_squash_stretch(draw_walker(), 0.0)
    except ValueError:
        return
    raise AssertionError("zero stretch accepted")


def test_blink_schedule():
    assert blink_open(0.5, [1.0, 3.0])
    assert not blink_open(1.05, [1.0, 3.0])
    assert blink_open(1.2, [1.0, 3.0])
    assert not blink_open(3.0, [1.0, 3.0])


def test_head_turn_offset_clamped():
    assert head_turn_offset(1.0) == 5.0
    assert head_turn_offset(-1.0) == -5.0
    assert head_turn_offset(99.0) == 5.0
    assert head_turn_offset(0.0) == 0.0


def test_arm_wave_angle_oscillates():
    assert abs(arm_wave_angle(0.0)) < 1e-9
    assert abs(arm_wave_angle(0.125) - 18.0) < 1e-9


def test_bird_sprite_and_c_curve():
    bird = draw_bird(wing_phase=0.25)
    assert bird.shape == (64, 64, 4)
    assert bird[..., 3].max() == 255
    x0, y0, _ = bird_on_c_curve(0.0, 3.0, (1080, 1920))
    x1, y1, _ = bird_on_c_curve(3.0, 3.0, (1080, 1920))
    assert x1 > x0  # flies left to right
    xm, ym, _ = bird_on_c_curve(1.5, 3.0, (1080, 1920))
    assert ym < y0 and ym < y1  # arcs up in the middle (C-curve)


def test_blink_changes_sprite():
    open_s = draw_walker(phase=0.0, blink=False)
    shut_s = draw_walker(phase=0.0, blink=True)
    assert not np.array_equal(open_s, shut_s)


def test_gait_solver_plan_defaults_and_validation():
    plan = gait_solver_plan()
    assert plan["ok"] is True
    assert plan["leg_length"] == 100.0
    assert plan["thigh"] == 50.0 and plan["shin"] == 50.0
    assert plan["stride_length"] == 60.0
    assert plan["steps_per_second"] == 2.0
    assert plan["foot_lift"] == 8.0
    assert "fingerprint" in plan
    assert gait_solver_plan(stride_length=200.0)["ok"] is False
    assert gait_solver_plan(stride_length=0.0)["ok"] is False
    assert gait_solver_plan(leg_length=0.0)["ok"] is False
    assert gait_solver_plan(thigh=60.0, shin=50.0)["ok"] is False
    assert gait_solver_plan(steps_per_second=0.0)["ok"] is False
    assert gait_solver_plan(steps_per_second=7.0)["ok"] is False


def test_gait_solve_hip_peaks_at_mid_stance():
    plan = gait_solver_plan()
    # Left leg heel-strikes at phase 0, mid-stance near 0.3: the hip
    # is lowest at the strike and highest near mid-stance.
    assert gait_solve(plan, 0.3)["hip_height"] > \
        gait_solve(plan, 0.0)["hip_height"]
    for ph in (0.0, 0.25, 0.5, 0.75):
        s = gait_solve(plan, ph)
        assert 0.75 * 100.0 <= s["hip_height"] <= 100.0


def test_gait_solve_heel_peel_and_knee_flex():
    plan = gait_solver_plan()
    assert gait_solve(plan, 0.0)["legs"]["left"]["pitch_deg"] == 25.0
    assert gait_solve(plan, 0.6)["legs"]["left"]["pitch_deg"] == -35.0
    assert gait_solve(plan, 0.3)["legs"]["left"]["pitch_deg"] == 0.0
    flexes = [gait_solve(plan, i / 200.0)["legs"][leg]
              ["knee_flex_deg"]
              for i in range(200) for leg in ("left", "right")]
    assert 0.0 < min(flexes) <= max(flexes) <= 150.0


def test_gait_solve_feet_never_below_ground_and_lift():
    plan = gait_solver_plan()
    lifts = []
    for i in range(200):
        s = gait_solve(plan, i / 200.0)
        for leg in s["legs"].values():
            assert leg["foot"][1] >= 0.0
            lifts.append(leg["foot"][1])
    assert max(lifts) > 7.0  # swing foot clears the ground


def test_gait_solve_deterministic_and_continuous():
    plan = gait_solver_plan()
    assert gait_solve(plan, 0.37) == gait_solve(plan, 0.37)
    prev = None
    max_jump = 0.0
    for i in range(201):
        s = gait_solve(plan, i / 200.0)
        if prev is not None:
            for leg in ("left", "right"):
                f = s["legs"][leg]["foot"]
                max_jump = max(max_jump, abs(f[0] - prev[leg][0]),
                               abs(f[1] - prev[leg][1]))
        prev = {leg: s["legs"][leg]["foot"]
                for leg in ("left", "right")}
    # Swing foot at ~225 px/phase; one 1/200 step moves it ~1.2 px.
    assert max_jump < 2.0


def test_gait_solver_check_good_passes_bad_samples_fail():
    import copy

    plan = gait_solver_plan()
    result = gait_solver_check(plan)
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 0
    assert result["samples"] == 41
    assert result["hip_min"] > 93.0 and result["hip_max"] <= 98.0
    samples = [gait_solve(plan, ph)
               for ph in (0.0, 0.25, 0.5, 0.75)]
    bad = copy.deepcopy(samples)
    foot = bad[0]["legs"]["left"]["foot"]
    bad[0]["legs"]["left"]["foot"] = (foot[0], -5.0)
    bad[1]["legs"]["left"]["pitch_deg"] = -60.0
    bad[2]["legs"]["left"]["knee_flex_deg"] = 0.0
    result = gait_solver_check(plan, samples=bad)
    assert result["ok"] is False
    assert result["errors"] == 3
    assert {f["code"] for f in result["findings"]} == \
        {"gait-foot-below-ground", "gait-foot-pitch",
         "gait-knee-flex"}


def test_gait_solver_deep_stride_warns_impossible_errors():
    plan = gait_solver_plan(stride_length=120.0)
    result = gait_solver_check(plan)
    assert result["ok"] is True
    assert result["warnings"] == 1
    assert result["findings"][0]["code"] == "gait-hip-low"
    plan = gait_solver_plan(stride_length=190.0)
    result = gait_solver_check(plan)
    assert result["ok"] is False
    assert any(f["code"] == "gait-hip-too-low"
               for f in result["findings"])


def test_gait_solver_report_and_text():
    plan = gait_solver_plan()
    report = gait_solver_report(plan)
    assert report["passes"] is True
    assert report["hip_min"] > 93.0
    assert "passes" in gait_solver_text(plan)
    assert "fails" in gait_solver_text(
        plan, samples=[dict(gait_solve(plan, 0.0),
                            legs={"left": dict(
                                gait_solve(plan, 0.0)["legs"]["left"],
                                foot=(30.0, -5.0)),
                                  "right": gait_solve(
                                      plan, 0.0)["legs"]["right"]})])


def test_gait_solver_rejects_tampered_plan_and_bad_samples():
    plan = gait_solver_plan()
    tampered = dict(plan)
    tampered["stride_length"] = 61.0
    try:
        gait_solve(tampered, 0.0)
    except ValueError as exc:
        assert "fingerprint mismatch" in str(exc)
    else:
        raise AssertionError("expected ValueError")
    try:
        gait_solver_check({"kind": "nope"})
    except ValueError as exc:
        assert "not a gait_solver_plan dict" in str(exc)
    else:
        raise AssertionError("expected ValueError")
    try:
        gait_solver_check(plan, samples=[{"phase": 0.0}])
    except ValueError as exc:
        assert "not a gait_solve dict" in str(exc)
    else:
        raise AssertionError("expected ValueError")


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
