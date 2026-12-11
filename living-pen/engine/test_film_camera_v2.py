"""Tests for film_camera directing numbers (v2 additions).

Run: python3 -m pytest test_film_camera_v2.py
or: python3 test_film_camera_v2.py
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_camera import (  # noqa: E402
    CAMERA_MOVES_17, DOF_TABLE, MAX_STATIC_HOLD_FRAMES, PUNCH_IN_SCALE,
    PUNCH_IN_SCALE_CUT, PUNCH_OUT_SCALE, PUSH_IN_FRACTION,
    PUSH_IN_MAX_S, PUSH_IN_MIN_S, SCENE_TRANSITIONS_10, SLOW_PUSH_RANGE,
    ZOOM_ALTERNATION,
    alternate_zoom, camera_moves_check, camera_moves_coverage,
    camera_moves_plan, camera_moves_report, camera_moves_text,
    camera_transform, continuous_camera_ok,
    creeping_hold_ok, dof_blur, ease_out_burst_scale, log_space_zoom,
    om_space_camera, om_space_focus, punch_in_scale, punch_scale,
    push_in_12pct, slow_push_scale, zoom_alternation,
    camera_solve_plan, control_bundle_plan, apply_move,
)


def _frame(w=120, h=80):
    f = np.zeros((h, w, 3), dtype=np.uint8)
    f[:, :, 0] = np.arange(w, dtype=np.uint8)[None, :]
    f[:, :, 1] = 100
    f[:, :, 2] = 200
    return f


def test_zoom_alternation_values():
    assert ZOOM_ALTERNATION == (1.00, 1.075)
    assert zoom_alternation(0) == 1.00
    assert zoom_alternation(1) == 1.075
    assert zoom_alternation(2) == 1.00
    assert zoom_alternation(3) == 1.075


def test_alternate_zoom_toggles():
    assert alternate_zoom(1.00) == 1.075
    assert alternate_zoom(1.075) == 1.00


def test_alternate_zoom_rejects_other_scale():
    try:
        alternate_zoom(1.5)
    except ValueError:
        return
    raise AssertionError("non-alternation scale accepted")


def test_punch_in_only_for_punchline():
    assert PUNCH_IN_SCALE == 1.15
    assert punch_in_scale(True) == 1.15
    assert punch_in_scale(False) == 1.0


def test_push_in_12pct_endpoints_and_midpoint():
    assert PUSH_IN_FRACTION == 0.12
    assert (PUSH_IN_MIN_S, PUSH_IN_MAX_S) == (16.0, 20.0)
    assert push_in_12pct(0.0, 18.0) == 1.0
    assert push_in_12pct(18.0, 18.0) == 1.12
    assert abs(push_in_12pct(9.0, 18.0) - 1.06) < 1e-9


def test_push_in_12pct_rejects_out_of_range_duration():
    for bad in (10.0, 25.0):
        try:
            push_in_12pct(0.0, bad)
        except ValueError:
            continue
        raise AssertionError("duration %.1f accepted" % bad)


def test_punch_scale_values():
    assert punch_scale("out") == 1.28
    assert punch_scale("in") == 1.50
    assert (PUNCH_OUT_SCALE, PUNCH_IN_SCALE_CUT) == (1.28, 1.50)


def test_slow_push_scale_range_and_endpoints():
    assert SLOW_PUSH_RANGE == (1.04, 1.06)
    assert slow_push_scale(0.0, 10.0, 1.05) == 1.0
    assert abs(slow_push_scale(10.0, 10.0, 1.05) - 1.05) < 1e-9
    assert abs(slow_push_scale(10.0, 10.0, 1.05, "out") - 1.0) < 1e-9
    assert abs(slow_push_scale(0.0, 10.0, 1.05, "out") - 1.05) < 1e-9


def test_slow_push_scale_rejects_target_outside_range():
    for bad in (1.00, 1.10):
        try:
            slow_push_scale(0.0, 10.0, bad)
        except ValueError:
            continue
        raise AssertionError("target %.2f accepted" % bad)


def test_slow_push_is_log_space_midpoint():
    # Log-space midpoint is the geometric mean, not the arithmetic one.
    mid = slow_push_scale(5.0, 10.0, 1.06)
    assert abs(mid - math.sqrt(1.06)) < 1e-9
    assert mid < 1.03  # arithmetic midpoint would be 1.03


def test_ease_out_burst_scale():
    assert ease_out_burst_scale(0.0, 2.0) == 1.0
    assert ease_out_burst_scale(2.0, 2.0) == 1.06
    # Ease-out: most of the move happens early (7/8 by the midpoint).
    assert abs(ease_out_burst_scale(1.0, 2.0) - 1.0525) < 1e-9


def test_creeping_hold_ok():
    assert MAX_STATIC_HOLD_FRAMES == 4
    assert creeping_hold_ok(3) is True
    assert creeping_hold_ok(4) is False
    assert creeping_hold_ok(30) is False


def test_continuous_camera_ok():
    shots = [{"camera": {"rig": "rig-a"}}, {"camera": {"rig": "rig-a"}}]
    out = continuous_camera_ok(shots)
    assert out["ok"] is True and out["rigs"] == ["rig-a", "rig-a"]
    mixed = [{"camera": {"rig": "rig-a"}}, {"camera": {"rig": "rig-b"}}]
    assert continuous_camera_ok(mixed)["ok"] is False


def test_dof_table_and_blur():
    assert DOF_TABLE["near"]["blur_px"] == 10.0
    assert DOF_TABLE["mid"]["blur_px"] == 5.0
    assert DOF_TABLE["far"]["blur_px"] == 2.0
    assert DOF_TABLE["deep"]["blur_px"] == 0.0
    assert dof_blur(0.0) == 10.0
    assert dof_blur(0.5) == 5.0
    assert dof_blur(1.0) == 2.0
    assert dof_blur(0.25) == 7.5
    assert dof_blur(0.75) == 3.5


def test_log_space_zoom_endpoints_and_midpoint():
    assert log_space_zoom(0.0, 4.0, 1.0, 1.12) == 1.0
    assert abs(log_space_zoom(4.0, 4.0, 1.0, 1.12) - 1.12) < 1e-9
    mid = log_space_zoom(2.0, 4.0, 1.0, 1.12)
    assert abs(mid - math.sqrt(1.12)) < 1e-9


def test_om_space_focus_is_inverse_scale():
    assert om_space_focus(1.0) == 1.0
    assert abs(om_space_focus(1.12) - 1.0 / 1.12) < 1e-12
    assert abs(om_space_focus(2.0) - 0.5) < 1e-12


def test_om_space_camera_shape():
    cam = om_space_camera(0.0, 10.0, end_scale=1.05)
    assert cam["scale"] == 1.0
    assert cam["focus"] == 1.0
    assert cam["dx"] == 0.0
    end = om_space_camera(10.0, 10.0, end_scale=1.05)
    assert abs(end["scale"] - 1.05) < 1e-9
    assert abs(end["focus"] - 1.0 / 1.05) < 1e-9
    assert end["frame_size"] == (1080, 1920)


def test_camera_transform_punch_in_kind():
    f = _frame()
    out = camera_transform(f, 0.0, 2.0, {"kind": "punch-in",
                                         "punchline": True})
    assert out.shape == f.shape
    assert not np.array_equal(out, f)
    same = camera_transform(f, 0.0, 2.0, {"kind": "punch-in",
                                          "punchline": False})
    assert np.array_equal(same, f)


def test_camera_transform_slow_push_kind():
    f = _frame()
    out = camera_transform(f, 5.0, 10.0, {"kind": "slow-push",
                                          "target": 1.05})
    assert out.shape == f.shape
    assert not np.array_equal(out, f)


def test_camera_transform_log_push_in_kind():
    f = _frame()
    out = camera_transform(f, 5.0, 10.0, {"kind": "log-push-in",
                                          "zoom": 0.12})
    assert out.shape == f.shape
    assert not np.array_equal(out, f)


def test_camera_transform_burst_kind():
    f = _frame()
    out = camera_transform(f, 1.0, 2.0, {"kind": "burst", "peak": 0.06})
    assert out.shape == f.shape
    assert not np.array_equal(out, f)



def test_camera_solve_plan_gates_weak_frames():
    r = camera_solve_plan([
        {"background_points": 100, "inliers": 80, "pan": 0.1},
        {"background_points": 100, "inliers": 20},
        {"background_points": 0, "inliers": 0}])
    assert r["coverage"] == round(1 / 3, 4)
    assert r["solved"][0]["pan"] == 0.1
    assert [u["frame"] for u in r["unsolved"]] == [1, 2]


def test_camera_solve_plan_rejects_bad_counts():
    for bad in ([{"background_points": 5, "inliers": 6}],):
        try:
            camera_solve_plan(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("expected ValueError")


def test_control_bundle_plan_names_missing():
    r = control_bundle_plan(["pose", "depth", "edges"])
    assert not r["ready"] and r["missing"] == ["mask", "animatic",
                                                "contact_sheet"]
    full = control_bundle_plan(["pose", "depth", "edges", "mask",
                                "animatic", "contact_sheet", "extra"])
    assert full["ready"] and full["unknown"] == ["extra"]


def test_camera_transform_wander_kind():
    f = _frame()
    a = camera_transform(f, 1.0, 4.0,
                         {"kind": "wander", "amplitude": 6.0,
                          "hz": 0.5, "key": "shot-1"})
    b = camera_transform(f, 1.0, 4.0,
                         {"kind": "wander", "amplitude": 6.0,
                          "hz": 0.5, "key": "shot-1"})
    assert np.array_equal(a, b)  # same key + same t -> same drift
    c = camera_transform(f, 1.0, 4.0,
                         {"kind": "wander", "amplitude": 6.0,
                          "hz": 0.5, "key": "shot-2"})
    assert not np.array_equal(a, c)  # different key drifts differently
    assert not np.array_equal(a, f)  # drift moves the frame
    assert a.shape == f.shape and a.dtype == f.dtype


def test_camera_transform_wander_periodic():
    f = _frame()
    move = {"kind": "wander", "amplitude": 6.0, "hz": 0.5, "key": "loop"}
    a = camera_transform(f, 1.0, 4.0, move)
    b = camera_transform(f, 3.0, 4.0, move)  # +1/hz = +2 s
    assert np.array_equal(a, b)


def test_camera_transform_settle_push_kind():
    from film_camera import zoom
    from motion_tracks import settle
    f = _frame()
    move = {"kind": "settle-push", "zoom": 0.12}
    at_start = camera_transform(f, 0.0, 2.0, move)
    assert np.array_equal(at_start, f)  # settle(0) = 0 -> scale 1
    at_end = camera_transform(f, 2.0, 2.0, move)
    expect_end = zoom(f, 1.0 + 0.12 * settle(1.0))
    assert np.array_equal(at_end, expect_end)
    # Mid-move the scale overshoots 1 + zoom (damped landing).
    mid = camera_transform(f, 0.5, 2.0, move)
    expect_mid = zoom(f, 1.0 + 0.12 * settle(0.25))
    assert np.array_equal(mid, expect_mid)
    assert settle(0.25) > 1.0


def test_apply_move_is_camera_transform_alias():
    # Audit 2026-12-08 (run 6/6): apply_move was public API (__all__)
    # with no caller and no test. It is the short pipeline name for
    # camera_transform: same output, same shape, a real move.
    f = _frame()
    move = {"kind": "push-in", "zoom": 0.12}
    got = apply_move(f, move, 0.5, 1.0)
    expect = camera_transform(f, 0.5, 1.0, move)
    assert np.array_equal(got, expect)
    assert got.shape == f.shape
    assert not np.array_equal(got, f)
    assert np.array_equal(apply_move(f, {"kind": "static"}, 0.5, 1.0), f)


def _moves_good_shots():
    return [
        {"id": "s1", "duration_s": 4.0, "moves": [
            {"kind": "camera-push", "start_s": 0.0, "end_s": 4.0,
             "params": {"zoom": 0.12}},
            {"kind": "handheld", "start_s": 0.0, "end_s": 4.0,
             "params": {"amplitude_px": 3.0}}]},
        {"id": "s2", "duration_s": 3.0, "moves": [
            {"kind": "rack-focus", "start_s": 0.0, "end_s": 3.0,
             "params": {"from_layer": "foreground",
                        "to_layer": "subject", "max_blur": 14.0}}]},
    ]


def _moves_bad_shots():
    return [
        {"id": "a", "duration_s": 4.0, "moves": [
            {"kind": "no-such-move", "start_s": 0.0, "end_s": 1.0},
            {"kind": "camera-push", "start_s": 0.5, "end_s": 1.5,
             "params": {"zoom": 0.2}},
            {"kind": "snap-zoom", "start_s": 1.0, "end_s": 2.0,
             "params": {"factor": 1.5}},
            {"kind": "dutch-tilt", "start_s": 2.0, "end_s": 3.0,
             "params": {"angle_deg": 45.0}},
            {"kind": "freeze-frame", "start_s": 2.5, "end_s": 3.5}],
         "transition_out": {"kind": "no-such-transition",
                            "duration_s": 3.0}},
        {"id": "b", "duration_s": 2.0, "moves": [],
         "transition_out": {"kind": "whip", "duration_s": 0.5}},
    ]


def test_camera_moves_coverage_counts():
    cov = camera_moves_coverage()
    assert (cov["total"], cov["rendered"], cov["partial"],
            cov["recipe"], cov["transitions"]) == (17, 12, 2, 3, 10)
    for slug, entry in CAMERA_MOVES_17.items():
        assert entry["status"] in ("rendered", "partial", "recipe")
        assert entry["family"] and entry["when"]
        assert isinstance(entry["params"], dict)
    assert len(SCENE_TRANSITIONS_10) == 10
    for slug, entry in SCENE_TRANSITIONS_10.items():
        assert entry["status"] == "recipe" and entry["when"]


def test_camera_moves_good_plan_ships():
    plan = camera_moves_plan(_moves_good_shots())
    result = camera_moves_check(plan)
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 0
    assert result["moves_used"] == ["camera-push", "handheld",
                                    "rack-focus"]
    assert result["transitions_used"] == []
    assert "SHIPS" in camera_moves_text(plan)


def test_camera_moves_bad_plan_blocked():
    plan = camera_moves_plan(_moves_bad_shots())
    result = camera_moves_check(plan)
    assert result["ok"] is False
    assert result["errors"] == 7
    assert result["warnings"] == 2
    assert {f["code"] for f in result["findings"]
            if f["severity"] == "error"} == {
        "camera-move-unknown-kind",
        "camera-move-param-out-of-range",
        "camera-move-conflict",
        "camera-transition-unknown-kind",
        "camera-transition-duration",
        "camera-transition-no-next"}
    assert {f["code"] for f in result["findings"]
            if f["severity"] == "warning"} == {
        "camera-move-recipe-only", "camera-move-static-shot"}
    assert sum(1 for f in result["findings"]
               if f["code"] == "camera-move-conflict") == 2
    assert "BLOCKED" in camera_moves_text(plan)


def test_camera_moves_warn_plan_ships():
    plan = camera_moves_plan([
        {"id": "s1", "duration_s": 3.0, "moves": [
            {"kind": "dolly-zoom", "start_s": 0.0, "end_s": 3.0,
             "params": {"zoom": 1.5, "counter": 0.5}}],
         "transition_out": {"kind": "whip", "duration_s": 0.5}},
        {"id": "s2", "duration_s": 2.0, "moves": [
            {"kind": "camera-push", "start_s": 0.0, "end_s": 2.0}]},
    ])
    result = camera_moves_check(plan)
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 2
    assert [f["code"] for f in result["findings"]] == [
        "camera-move-partial-render", "camera-transition-recipe-only"]


def test_camera_moves_check_rederives():
    plan = camera_moves_plan(_moves_bad_shots())
    plan["findings"] = []
    plan["errors"] = 0
    plan["warnings"] = 0
    result = camera_moves_check(plan)
    assert result["errors"] == 7 and result["warnings"] == 2


def test_camera_moves_duplicate_shot_empty_span_no_duration():
    plan = camera_moves_plan([
        {"id": "s", "duration_s": 0.0, "moves": [
            {"kind": "camera-push", "start_s": 1.0, "end_s": 1.0}]},
        {"id": "s", "duration_s": 2.0, "moves": []},
    ])
    result = camera_moves_check(plan)
    assert {f["code"] for f in result["findings"]
            if f["severity"] == "error"} >= {
        "camera-shot-no-duration", "camera-move-empty-span",
        "camera-move-duplicate-shot"}


def test_camera_moves_missing_layer_and_bad_choice():
    plan = camera_moves_plan([
        {"id": "s1", "duration_s": 3.0, "moves": [
            {"kind": "rack-focus", "start_s": 0.0, "end_s": 3.0,
             "params": {"max_blur": 14.0}}]},
        {"id": "s2", "duration_s": 3.0, "moves": [
            {"kind": "crane", "start_s": 0.0, "end_s": 3.0,
             "params": {"travel_frac": 0.5,
                        "direction": "sideways"}}]},
    ])
    result = camera_moves_check(plan)
    codes = {f["code"] for f in result["findings"]}
    assert "camera-move-missing-param" in codes
    assert "camera-move-param-out-of-range" in codes
    assert result["errors"] == 3  # two missing layers + bad choice


def test_camera_moves_focus_conflict_only_when_overlapping():
    overlapping = camera_moves_plan([
        {"id": "s", "duration_s": 4.0, "moves": [
            {"kind": "rack-focus", "start_s": 0.0, "end_s": 3.0,
             "params": {"from_layer": "foreground",
                        "to_layer": "subject"}},
            {"kind": "focus-pulse", "start_s": 2.0, "end_s": 4.0,
             "params": {"pulses": 2}}]},
    ])
    assert camera_moves_check(overlapping)["errors"] == 1
    sequenced = camera_moves_plan([
        {"id": "s", "duration_s": 4.0, "moves": [
            {"kind": "rack-focus", "start_s": 0.0, "end_s": 2.0,
             "params": {"from_layer": "foreground",
                        "to_layer": "subject"}},
            {"kind": "focus-pulse", "start_s": 2.0, "end_s": 4.0,
             "params": {"pulses": 2}}]},
    ])
    assert camera_moves_check(sequenced)["errors"] == 0


def test_camera_moves_report_by_code():
    report = camera_moves_report(camera_moves_plan(_moves_bad_shots()))
    assert report["by_code"]["camera-move-conflict"] == 2
    assert report["by_code"]["camera-move-unknown-kind"] == 1
    assert report["text"].startswith("camera moves: 2 shot(s)")


def test_camera_moves_check_rejects_wrong_kind():
    for bad in ({}, {"kind": "style_crosswalk"}, {"kind": "camera_moves",
                                                   "shots": "nope"}):
        try:
            camera_moves_check(bad)
        except (ValueError, TypeError, AttributeError):
            continue
        raise AssertionError("expected a rejection for %r" % (bad,))


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
