"""Tests for motion_tracks springs / motion languages (v2 additions).

Run: python3 -m pytest test_motion_tracks_v2.py
or: python3 test_motion_tracks_v2.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from motion_tracks import (
    frame_interpolate, scene_envelope, series_layout,  # noqa: E402
    EASING_PRESETS, MOTION_DURATIONS, MOTION_LANGUAGES,
    OM_SPRING_DEFAULTS, ONE_MOVE_PER_BEAT, bezier_ease, check_one_move,
    list_motion_languages, morph_bridge, motion_language, om_spring,
    preset_ease, smooth_move, spring_closed_form, spring_step_response,
    spring_track, step_time_to, underdamped_spring,
    actor_crossfade_plan, clip_inspect, clip_validate,
    retarget_pose, shape_hint_check, tween_plan,
    anim_group_phase, anim_group_plan,
    scene_layer_draws, scene_layer_plan,
    cue_phase, hold_step, hold_on_twos,
    ease_in_quad, ease_out_quad, ease_out_cubic, ease_in_out_cubic,
    settle, wander, loop_fade_life, loop_phase_in,
    MASS_EASINGS, mass_ease, check_mass_variety,
    ARC_SPAN_MIN_RAD, ARC_SPAN_MAX_RAD, ARC_CHORD_TOLERANCE_PX,
    RING_GAP_EM, RING_MAX_REPEATS, RING_MIN_RADIUS_EM,
    STAR_INNER_RATIO, MIRROR_GAP_EM, MARGIN_EM,
    arc_warp_plan, ring_text_plan, star_points, arc_warp_check,
    MOTION_PRINCIPLES, MOTION_PRINCIPLE_METHODS,
    MOTION_PRINCIPLE_SQUASH_TOL, MOTION_PRINCIPLE_MIN_DURATION_S,
    MOTION_PRINCIPLE_MAX_DURATION_S, MOTION_PRINCIPLE_BIG_MOVE_PX,
    MOTION_PRINCIPLE_BIG_TURN_DEG, MOTION_PRINCIPLE_SCALE_MIN,
    MOTION_PRINCIPLE_SCALE_MAX,
    motion_principles_plan, motion_principles_check,
    motion_principles_report, motion_principles_text,
    _glyph_advance,
)


def test_spring_starts_at_x0_and_settles_on_target():
    assert spring_closed_form(0.0, 10.0, 200.0, 12.0, 0.6, x0=0.0) == 0.0
    settled = spring_closed_form(10.0, 10.0, 200.0, 12.0, 0.6, x0=0.0)
    assert abs(settled - 10.0) < 1e-6


def test_spring_underdamped_overshoots():
    # zeta = 12 / (2*sqrt(200*0.6)) ~ 0.55 < 1: one visible overshoot.
    values = [spring_closed_form(t / 10.0, 1.0, 200.0, 12.0, 0.6, x0=0.0)
              for t in range(0, 21)]
    assert max(values) > 1.0  # overshoots the target
    assert values[0] == 0.0
    assert abs(values[-1] - 1.0) < 0.01


def test_spring_critically_damped_no_overshoot():
    import math
    # zeta == 1: c = 2*sqrt(k*m) = 2*sqrt(100*1) = 20.
    k, m = 100.0, 1.0
    c = 2.0 * math.sqrt(k * m)
    values = [spring_closed_form(t / 10.0, 1.0, k, c, m, x0=0.0)
              for t in range(0, 21)]
    assert max(values) <= 1.0 + 1e-9  # never overshoots
    assert abs(values[-1] - 1.0) < 0.01


def test_spring_overdamped_creeps_without_oscillation():
    # zeta > 1: c = 40 with k=100, m=1 -> zeta = 2.
    values = [spring_closed_form(t / 5.0, 1.0, 100.0, 40.0, 1.0, x0=0.0)
              for t in range(0, 21)]
    assert all(values[i] <= values[i + 1] + 1e-12
               for i in range(len(values) - 1))  # monotone creep
    assert abs(values[-1] - 1.0) < 0.05


def test_spring_deterministic_same_t_same_value():
    a = spring_closed_form(0.37, 5.0, 200.0, 12.0, 0.6, x0=1.0, v0=2.0)
    b = spring_closed_form(0.37, 5.0, 200.0, 12.0, 0.6, x0=1.0, v0=2.0)
    assert a == b


def test_om_spring_defaults():
    assert OM_SPRING_DEFAULTS == {"stiffness": 200.0, "damping": 12.0,
                                  "mass": 0.6}
    assert om_spring(0.0, 1.0, 1.12) == 1.0
    settled = om_spring(10.0, 1.0, 1.12)
    assert abs(settled - 1.12) < 1e-6
    assert max(om_spring(t / 10.0, 1.0, 1.12) for t in range(21)) > 1.12


def test_underdamped_spring_requires_zeta_below_one():
    assert abs(underdamped_spring(10.0, 1.0, 200.0, 12.0, 0.6) - 1.0) \
        < 1e-6
    try:
        underdamped_spring(1.0, 1.0, 100.0, 20.0, 1.0)  # zeta == 1
    except ValueError:
        return
    raise AssertionError("critically damped spring accepted as "
                         "under-damped")


def test_smooth_move_endpoints_and_midpoint():
    assert smooth_move(0.0, 2.0, 0.0, 10.0) == 0.0
    assert smooth_move(2.0, 2.0, 0.0, 10.0) == 10.0
    assert smooth_move(1.0, 2.0, 0.0, 10.0) == 5.0
    # Ease-in-out: a quarter of the way through, less than a quarter
    # of the distance (slow start).
    assert smooth_move(0.5, 2.0, 0.0, 10.0) < 2.5


def test_one_move_per_beat_flag():
    assert ONE_MOVE_PER_BEAT is True


def test_check_one_move_clean():
    moves = [{"element": "hero", "start": 0.0, "end": 1.0},
             {"element": "hero", "start": 1.0, "end": 2.0},
             {"element": "card", "start": 0.5, "end": 1.5}]
    assert check_one_move(moves)["ok"] is True


def test_check_one_move_overlap_violation():
    moves = [{"element": "hero", "start": 0.0, "end": 1.5},
             {"element": "hero", "start": 1.0, "end": 2.0}]
    out = check_one_move(moves)
    assert out["ok"] is False
    assert "hero" in out["violations"][0]


def test_twenty_motion_languages():
    assert len(MOTION_LANGUAGES) == 20
    assert len(list_motion_languages()) == 20
    for name in ("ken-burns", "spring-pop", "morph-bridge", "whip-pan",
                 "breathing-zoom", "carry", "slow-push"):
        assert name in MOTION_LANGUAGES


def test_motion_language_params():
    pop = motion_language("spring-pop")
    assert pop["stiffness"] == 200.0
    assert pop["damping"] == 12.0
    assert pop["mass"] == 0.6
    kb = motion_language("ken-burns")
    assert kb["zoom"] == 0.12
    assert kb["duration_s"] == (16.0, 20.0)


def test_motion_language_unknown_raises():
    try:
        motion_language("no-such-language")
    except KeyError:
        return
    raise AssertionError("unknown motion language accepted")


def test_morph_bridge_endpoints_and_midpoint():
    a = {"x": 0.0, "scale": 1.0}
    b = {"x": 100.0, "scale": 2.0}
    assert morph_bridge(0.0, 1.0, a, b) == {"x": 0.0, "scale": 1.0}
    assert morph_bridge(1.0, 1.0, a, b) == {"x": 100.0, "scale": 2.0}
    mid = morph_bridge(0.5, 1.0, a, b)
    assert mid == {"x": 50.0, "scale": 1.5}


def test_morph_bridge_key_mismatch_raises():
    try:
        morph_bridge(0.5, 1.0, {"x": 0.0}, {"x": 0.0, "y": 1.0})
    except ValueError:
        return
    raise AssertionError("mismatched morph shapes accepted")


# --- retargetable spring tracks (product-launch-motion Track model) -------
def test_step_response_endpoints():
    assert spring_step_response(0.0, 200.0, 12.0, 0.6) == 0.0
    assert abs(spring_step_response(10.0, 200.0, 12.0, 0.6) - 1.0) < 1e-9
    # Over-damped creeps to 1 without overshoot.
    assert 0.0 < spring_step_response(0.5, 10.0, 100.0, 1.0) < 1.0


def test_spring_track_single_change_matches_closed_form():
    # One change == one spring from x0 to the target.
    for t in (0.0, 0.1, 0.5, 2.0):
        a = spring_track(t, [(0.5, 10.0)], 200.0, 12.0, 0.6, x0=0.0)
        b = spring_closed_form(max(0.0, t - 0.5), 10.0, 200.0, 12.0, 0.6,
                               x0=0.0)
        assert abs(a - b) < 1e-9, (t, a, b)


def test_spring_track_before_first_change_is_x0():
    assert spring_track(0.2, [(0.5, 10.0)], 200.0, 12.0, 0.6, x0=3.0) == 3.0


def test_spring_track_settles_on_last_target():
    v = spring_track(10.0, [(0.0, 10.0), (1.0, -5.0), (2.0, 4.0)],
                     200.0, 12.0, 0.6, x0=0.0)
    assert abs(v - 4.0) < 1e-6


def test_spring_track_continuous_at_change():
    # A step response starts at 0 with zero velocity: no jump, no kink.
    before = spring_track(0.999, [(0.0, 10.0), (1.0, -5.0)],
                          200.0, 12.0, 0.6, x0=0.0)
    at = spring_track(1.0, [(0.0, 10.0), (1.0, -5.0)],
                      200.0, 12.0, 0.6, x0=0.0)
    after = spring_track(1.001, [(0.0, 10.0), (1.0, -5.0)],
                         200.0, 12.0, 0.6, x0=0.0)
    assert abs(at - before) < 0.01
    assert abs(after - at) < 0.01


def test_spring_track_unsorted_changes_accepted():
    a = spring_track(3.0, [(2.0, 4.0), (0.0, 10.0), (1.0, -5.0)],
                     200.0, 12.0, 0.6, x0=0.0)
    b = spring_track(3.0, [(0.0, 10.0), (1.0, -5.0), (2.0, 4.0)],
                     200.0, 12.0, 0.6, x0=0.0)
    assert abs(a - b) < 1e-9


def test_spring_track_bad_inputs_raise():
    for bad in (lambda: spring_track(-0.1, [(0.0, 1.0)], 200.0, 12.0),
                lambda: spring_track(0.5, [(-0.1, 1.0)], 200.0, 12.0),
                lambda: spring_step_response(-0.1, 200.0, 12.0)):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError("bad spring-track input accepted")


def test_step_time_to_reaches_frac():
    t = step_time_to(200.0, 12.0, 0.6, frac=0.99)
    assert 0.05 < t < 2.0, t
    assert spring_step_response(t, 200.0, 12.0, 0.6) >= 0.99
    # Just before the first crossing the response is still short.
    assert spring_step_response(max(0.0, t - 0.05), 200.0, 12.0, 0.6) < 0.99
    # A critically damped spring settles slower than the OM pop.
    t_crit = step_time_to(200.0, 2 * (200.0 * 0.6) ** 0.5, 0.6, frac=0.99)
    assert t_crit > t


def test_step_time_to_bad_frac_raises():
    for frac in (0.0, 1.0, 1.5):
        try:
            step_time_to(200.0, 12.0, 0.6, frac=frac)
        except ValueError:
            continue
        raise AssertionError("bad frac accepted")


def test_easing_presets_endpoints_and_shape():
    assert sorted(EASING_PRESETS) == ["EI", "EIO", "EO", "POP"]
    for name in EASING_PRESETS:
        assert preset_ease(name, 0.0) == 0.0
        assert preset_ease(name, 1.0) == 1.0
    # EO is nearly landed by half-time; EI has barely started.
    assert preset_ease("EO", 0.5) > 0.9
    assert preset_ease("EI", 0.5) < 0.1
    # EIO is symmetric about the midpoint.
    assert abs(preset_ease("EIO", 0.5) - 0.5) < 1e-9
    # POP overshoots past 1 before settling exactly on it.
    assert max(preset_ease("POP", p / 100) for p in range(101)) > 1.05


def test_bezier_linear_is_identity_and_bad_input_raises():
    for p in range(21):
        assert abs(bezier_ease(p / 20, 0.0, 0.0, 1.0, 1.0) - p / 20) < 1e-9
    for bad in (lambda: bezier_ease(0.5, -0.1, 0.0, 1.0, 1.0),
                lambda: bezier_ease(float("nan"), 0.0, 0.0, 1.0, 1.0),
                lambda: preset_ease("NOPE", 0.5)):
        try:
            bad()
        except (ValueError, KeyError):
            continue
        raise AssertionError("bad bezier input accepted")


def test_motion_durations_bands():
    assert MOTION_DURATIONS["entrance_s"] == (0.6, 0.9)
    assert MOTION_DURATIONS["exit_s"][1] < MOTION_DURATIONS["entrance_s"][0]
    assert MOTION_DURATIONS["min_text_hold_s"] == 1.5
    for key, band in MOTION_DURATIONS.items():
        if isinstance(band, tuple):
            assert band[0] < band[1], key


def test_scene_envelope_phases_and_half_open_window():
    # Half-open [start, end): boundary belongs to the entering scene.
    assert scene_envelope(2.999, 3.0, 6.0)["phase"] == "hidden"
    assert scene_envelope(3.0, 3.0, 6.0)["phase"] == "enter"
    assert scene_envelope(6.0, 3.0, 6.0)["phase"] == "hidden"
    assert scene_envelope(4.5, 3.0, 6.0) == {"opacity": 1.0, "ty": 0.0, "phase": "hold"}
    assert scene_envelope(5.9, 3.0, 6.0)["phase"] == "exit"


def test_scene_envelope_values():
    mid_enter = scene_envelope(3.15, 3.0, 6.0)  # prog 0.05, u=0.5
    assert abs(mid_enter["opacity"] - 0.875) < 1e-9
    assert abs(mid_enter["ty"] - 3.0) < 1e-9
    mid_exit = scene_envelope(5.775, 3.0, 6.0)  # prog 0.925, u=0.5
    assert abs(mid_exit["opacity"] - 0.5) < 1e-9
    assert abs(mid_exit["ty"] + 6.0) < 1e-9
    # Adjacent scenes never both hold.
    for i in range(121):
        t = i / 20
        phases = [scene_envelope(t, a, a + 3.0)["phase"] for a in (0.0, 3.0, 6.0)]
        assert phases.count("hold") <= 1


def test_scene_envelope_bad_input_raises():
    for bad in (lambda: scene_envelope(0, 1, 1),
                lambda: scene_envelope(float("nan"), 0, 1),
                lambda: scene_envelope(0.5, 0, 1, enter_frac=0.9, hold_end=0.85)):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError("bad scene_envelope input accepted")


def test_series_layout_back_to_back_and_overlap():
    lay = series_layout([60, 60], offsets=[0, -15])
    assert [(p["start"], p["end"]) for p in lay["placements"]] == [(0, 60), (45, 105)]
    assert lay["total_frames"] == 105 and lay["last_frame"] == 104
    assert lay["overlaps"] == [15]
    gap = series_layout([30, 30], offsets=[0, 10])
    assert gap["placements"][1]["gap_prev"] == 10 and gap["total_frames"] == 70


def test_frame_interpolate_clamps_by_default():
    assert frame_interpolate(15, [0, 30], [0, 1]) == 0.5
    assert frame_interpolate(90, [0, 30], [0, 1]) == 1.0
    assert frame_interpolate(-5, [0, 30], [0, 1]) == 0.0
    assert frame_interpolate(60, [0, 30], [0, 1], clamp=False) == 2.0
    assert frame_interpolate(45, [0, 30, 60], [0, 1, 0]) == 0.5


def test_series_and_interpolate_bad_input():
    for bad in (lambda: series_layout([]), lambda: series_layout([0]),
                lambda: series_layout([10, 10], offsets=[0]),
                lambda: series_layout([10, 10], offsets=[0, -20]),
                lambda: frame_interpolate(1, [0, 0], [0, 1]),
                lambda: frame_interpolate(1, [0], [0])):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError("bad input accepted")


def test_clip_validate_loop_copies_first_pose():
    r = clip_validate("idle", 2, 24,
                      [{"time": 0, "bones": {"root": {"y": 0}}},
                       {"time": 1, "bones": {"root": {"y": -6}}},
                       {"time": 2, "bones": {"root": {"y": 99}}}],
                      ["root"], loop=True)
    assert r["ok"] and r["clip"]["poses"][-1]["bones"]["root"]["y"] == 0, r
    assert clip_inspect(r["clip"])["ok"]


def test_clip_validate_rejects_whole_clip():
    r = clip_validate("idle", 2, 24,
                      [{"time": 0, "bones": {"ghost": {"y": 0}}},
                       {"time": 0, "bones": {"root": {"zoom": 1}}},
                       {"time": 3, "ease": "bezier", "bezier": [2, 0, 0, 1],
                        "bones": {}}],
                      ["root"], existing=["idle"],
                      expected_revision=1, revision=2)
    assert not r["ok"] and r["clip"] is None and len(r["errors"]) >= 5, r


def test_clip_inspect_names_discontinuity():
    clip = {"loop": True, "poses": [
        {"time": 0, "bones": {"root": {"y": 0, "scaleY": 1}}},
        {"time": 2, "bones": {"root": {"y": -6}}}]}
    r = clip_inspect(clip)
    assert not r["ok"] and r["discontinuities"][0]["channel"] == "y", r
    assert not clip_validate("x", 0.01, 99, [], ["root"])["ok"]

def test_tween_plan_endpoints_and_rotation_paths():
    a={"x":0,"y":0,"rotation":350}; b={"x":100,"y":50,"rotation":10}
    r=tween_plan(a,b,10,ease="linear")
    assert len(r)==11 and r[0]["x"]==0 and r[-1]["x"]==100
    assert r[-1]["rotation"]==370  # shortest: +20 across 360
    assert tween_plan(a,b,4,ease="linear",rotate="ccw")[-1]["rotation"]==10
    assert tween_plan(b,a,4,ease="linear",rotate="cw")[-1]["rotation"]==350


def test_tween_plan_orient_to_path():
    r=tween_plan({"x":0,"y":0},{"x":0,"y":100},4,ease="linear",orient_to_path=True)
    assert all(abs(p["rotation"]-90)<1e-9 for p in r[1:]), r
    try:
        tween_plan({},{},0); raise AssertionError("accepted")
    except ValueError:
        pass


def test_shape_hint_check():
    ok=shape_hint_check([(0,0)]*4,[(1,1)]*4,[(0,2),(1,3)])
    assert ok["ok"] and ok["unhinted_a"]==[2,3] and ok["unhinted_b"]==[0,1]
    bad=shape_hint_check([(0,0)]*3,[(1,1)]*4,[(0,0),(0,1),(9,2)])
    assert not bad["ok"] and len(bad["errors"])>=3


def test_retarget_pose_offsets_and_dropped():
    r=retarget_pose({"arm":{"rotation":30},"tail":{"rotation":5}},
                    {"arm":"upper_arm"},["upper_arm","head"],
                    rest={"_source":{"arm":{"rotation":10}},
                          "upper_arm":{"rotation":100}})
    assert r["pose"]["upper_arm"]["rotation"]==120 and r["dropped"]==["tail"]
    assert not r["ok"] and r["unmapped_targets"]==["head"]


def test_actor_crossfade_weights_sum_to_one():
    r=actor_crossfade_plan([{"name":"a","start":0,"duration":2},
                            {"name":"b","start":1.5,"duration":2,"crossfade":0.5}],fps=10)
    assert r["ok"] and r["duration"]==3.5
    for f in r["frames"]:
        if f["weights"]:
            assert abs(sum(f["weights"].values())-1)<1e-6, f
    mid=[f for f in r["frames"] if abs(f["t"]-1.7)<1e-9][0]
    assert abs(mid["weights"]["b"]-0.4)<1e-6


def test_actor_crossfade_rejects_bad_overlap():
    r=actor_crossfade_plan([{"name":"a","start":0,"duration":2},
                            {"name":"b","start":1,"duration":2,"crossfade":0.5}])
    assert not r["ok"] and r["errors"]
    assert not actor_crossfade_plan([])["ok"]


def test_anim_group_parallel_delay_speed_loop():
    r=anim_group_plan([{"name":"bob","duration":2,"loop":"loop"},
                       {"name":"spin","duration":1,"delay":0.5,"speed":2},
                       {"name":"off","duration":1,"enabled":False}],speed=2)
    assert r["ok"] and r["skipped"]==["off"] and r["loops"]
    e={x["name"]:x for x in r["entries"]}
    assert e["bob"]["end"]==1.0 and e["spin"]["start"]==0.25 and e["spin"]["end"]==0.5
    ph=anim_group_phase(r,1.25)
    assert ph["bob"]==0.25 and ph["spin"]==1.0


def test_anim_group_sequential_forces_loop_off():
    r=anim_group_plan([{"name":"a","duration":1,"loop":"pingpong"},
                       {"name":"b","duration":2,"delay":0.5}],mode="sequential")
    assert r["ok"] and r["duration"]==3.5 and not r["loops"]
    assert r["entries"][0]["loop_forced_off"] and r["entries"][1]["start"]==1.5
    assert anim_group_phase(r,0.5)=={"a":0.5,"b":None}


def test_anim_group_pingpong_and_rejects_bad():
    r=anim_group_plan([{"name":"a","duration":1,"loop":"pingpong"}])
    assert anim_group_phase(r,1.25)["a"]==0.75
    assert not anim_group_plan([],mode="parallel")["ok"]
    assert not anim_group_plan([{"name":"a","duration":0}])["ok"]
    assert not anim_group_plan([{"name":"a","duration":1},{"name":"a","duration":1}])["ok"]


def test_scene_layer_plan_sorts_and_tiles():
    r=scene_layer_plan([{"name":"hero","width":200,"parallax":1,"z":2,"repeat":False,"sheet":"hero.png"},
                        {"name":"sky","width":540,"parallax":0,"z":0},
                        {"name":"hills","width":360,"parallax":0.5,"z":1,"sheet":"bg.png"}],viewport_w=1080)
    assert r["ok"] and [e["name"] for e in r["entries"]]==["sky","hills","hero"]
    assert r["entries"][1]["tiles"]==5 and r["sheets"]==["bg.png","hero.png"]


def test_scene_layer_draws_parallax_and_coverage():
    r=scene_layer_plan([{"name":"sky","width":540,"parallax":0},
                        {"name":"hills","width":360,"parallax":0.5},
                        {"name":"hero","width":200,"parallax":1,"repeat":False}],viewport_w=1080)
    d={x["name"]:x["xs"] for x in scene_layer_draws(r,400)}
    assert d["hero"]==[-400.0] and d["sky"][0]==-540.0
    assert d["hills"][0]<=-0 and d["hills"][-1]+360>=1080, d


def test_scene_layer_plan_rejects_bad():
    assert not scene_layer_plan([])["ok"]
    assert not scene_layer_plan([{"name":"a","width":0}])["ok"]
    assert not scene_layer_plan([{"name":"a","width":10,"parallax":3}])["ok"]
    assert not scene_layer_plan([{"name":"a","width":10},{"name":"a","width":10}])["ok"]


def test_parallax_loop_check():
    from motion_tracks import parallax_loop_check
    r=parallax_loop_check([{"name":"sky","width":360,"speed":0},
                           {"name":"hills","width":360,"speed":90}],4.0)
    assert r["ok"] and r["entries"][1]["travel_px"]==360.0
    r=parallax_loop_check([{"name":"hills","width":360,"speed":100}],4.0)
    e=r["entries"][0]
    assert not r["ok"] and not e["closes"] and e["remainder_px"]==40.0
    assert e["fix_speeds"]==(90.0,180.0), e

def test_cel_loop_plan():
    from motion_tracks import cel_loop_plan
    r=cel_loop_plan(48,[{"name":"walker","cels":8},{"name":"bird","cels":7}])
    assert not r["ok"]
    assert r["entries"][0]["closes"] and r["entries"][0]["cycles"]==6.0
    assert r["entries"][1]["fix_loop_frames"]==(42,49)

def test_loop_checks_reject_bad():
    from motion_tracks import parallax_loop_check, cel_loop_plan
    for fn in (lambda: parallax_loop_check([],4),
               lambda: parallax_loop_check([{"name":"a","width":0}],4),
               lambda: parallax_loop_check([{"name":"a","width":10}],0),
               lambda: cel_loop_plan(0,[{"name":"a","cels":4}]),
               lambda: cel_loop_plan(48,[{"name":"a","cels":0}]),
               lambda: cel_loop_plan(48,[])):
        try:
            fn(); raise AssertionError("bad loop")
        except ValueError: pass


def test_riso_cue_phase_edges():
    assert cue_phase(-1.0, 2.0, 1.0) == 0.0
    assert cue_phase(2.0, 2.0, 1.0) == 0.0
    assert cue_phase(2.5, 2.0, 1.0) == 0.5
    assert cue_phase(3.0, 2.0, 1.0) == 1.0
    assert cue_phase(9.0, 2.0, 1.0) == 1.0
    for bad in (lambda: cue_phase(0.5, 0.0, 0.0),
                lambda: cue_phase(0.5, 0.0, -1.0)):
        try:
            bad(); raise AssertionError("bad cue")
        except ValueError:
            pass


def test_riso_hold_step_on_twos():
    # Step 0.5 s: every t in [1.0, 1.5) holds at 1.0.
    assert hold_step(1.0, 0.5) == 1.0
    assert hold_step(1.49, 0.5) == 1.0
    assert hold_step(1.5, 0.5) == 1.5
    # On twos at 30 fps the step is 2/30 s.
    assert hold_on_twos(0.0) == 0.0
    assert hold_on_twos(2.0 / 30.0) == 2.0 / 30.0
    assert abs(hold_on_twos(0.09) - 2.0 / 30.0) < 1e-12
    for bad in (lambda: hold_step(1.0, 0.0),
                lambda: hold_on_twos(1.0, fps=0.0)):
        try:
            bad(); raise AssertionError("bad hold")
        except ValueError:
            pass


def test_riso_quad_cubic_easings():
    for fn in (ease_in_quad, ease_out_quad, ease_out_cubic,
               ease_in_out_cubic):
        assert fn(0.0) == 0.0
        assert fn(1.0) == 1.0
    assert ease_in_quad(0.5) == 0.25
    assert ease_out_quad(0.5) == 0.75
    # ease-out cubic is ~two-thirds done in the first third.
    assert abs(ease_out_cubic(1.0 / 3.0) - 0.7037037) < 1e-6
    assert ease_in_out_cubic(0.25) == 0.0625
    assert ease_in_out_cubic(0.5) == 0.5
    assert ease_in_out_cubic(0.75) == 0.9375
    try:
        ease_in_quad(float("nan")); raise AssertionError("nan phase")
    except ValueError:
        pass


def test_riso_settle_lands_with_overshoot():
    assert settle(0.0) == 0.0
    assert abs(settle(1.0) - 1.0) < 3e-4
    values = [settle(u / 100.0) for u in range(101)]
    assert max(values) > 1.0  # overshoots before landing
    assert values[-1] > 0.999
    # One bounce settles differently from two.
    assert abs(settle(0.25, bounces=1) - settle(0.25, bounces=2)) > 0.01
    for bad in (lambda: settle(0.5, bounces=0),
                lambda: settle(0.5, damp=0.0)):
        try:
            bad(); raise AssertionError("bad settle")
        except ValueError:
            pass


def test_riso_wander_periodic_and_deterministic():
    import math as _math
    from motion_tracks import _wander_phases
    assert wander("window-seat", 0.0) == wander("window-seat", 0.0)
    # Periodic in 1/hz: hz=0.5 -> period 2 s.
    for t in (0.0, 0.37, 1.0, 1.73):
        assert abs(wander("window-seat", t + 2.0, hz=0.5)
                   - wander("window-seat", t, hz=0.5)) < 1e-9
    # One harmonic is exactly a single sine with the keyed phase.
    phi0 = _wander_phases("k", 1)[0]
    assert abs(wander("k", 0.25, hz=1.0, harmonics=1)
               - _math.sin(2 * _math.pi * 0.25 + phi0)) < 1e-12
    for bad in (lambda: wander("k", 0.0, hz=0.0),
                lambda: wander("k", 0.0, harmonics=0)):
        try:
            bad(); raise AssertionError("bad wander")
        except ValueError:
            pass


def test_riso_wander_key_and_range():
    assert wander("a", 0.5) != wander("b", 0.5)
    for key in ("window-seat", "roost", "held"):
        for i in range(21):
            v = wander(key, i * 0.13, hz=0.5)
            assert -1.0 <= v <= 1.0
    # Harmonics beyond 4 must not repeat phases (counter-derived).
    assert abs(wander("k", 0.31, harmonics=6)
               - wander("k", 0.31, harmonics=4)) > 1e-6


def test_riso_loop_fade_life():
    assert loop_fade_life(0.0) == 0.0
    assert loop_fade_life(1.0) == 0.0
    assert loop_fade_life(0.5) == 1.0
    assert 0.0 < loop_fade_life(0.05) < 1.0
    assert abs(loop_fade_life(0.05) - loop_fade_life(0.95)) < 1e-12
    for bad in (lambda: loop_fade_life(1.5),
                lambda: loop_fade_life(0.5, edge=0.0),
                lambda: loop_fade_life(0.5, edge=0.6)):
        try:
            bad(); raise AssertionError("bad loop fade")
        except ValueError:
            pass


def test_riso_loop_phase_in():
    import math as _math
    assert loop_phase_in(0.0, 1.0, 0.5) == 0.0
    # Starts at rest: the lag term grows as u^2/(2*tau), so the first
    # hundredth of a cycle advances far less than the steady clock.
    assert loop_phase_in(0.01, 1.0, 0.5) < 2 * _math.pi * 0.01 * 0.1
    # Always lags the unphased clock, and increases with u.
    for u in (0.1, 0.5, 1.0, 2.0):
        th = loop_phase_in(u, 1.0, 0.5)
        assert 0.0 < th < 2 * _math.pi * u
    assert loop_phase_in(1.0, 1.0, 0.5) > loop_phase_in(0.5, 1.0, 0.5)
    for bad in (lambda: loop_phase_in(0.5, 0.0, 0.5),
                lambda: loop_phase_in(-0.5, 1.0, 0.5)):
        try:
            bad(); raise AssertionError("bad loop phase-in")
        except ValueError:
            pass


def test_riso_mass_ease_values():
    assert set(MASS_EASINGS) == {"stone", "leaf", "iris"}
    assert mass_ease("stone", 0.5) == 0.25
    assert mass_ease("leaf", 0.5) == 0.5
    # Iris area grows as the square of its ease: eio(0.5)^2 = 0.25.
    assert mass_ease("iris", 0.5) == 0.25
    assert mass_ease("stone", 0.0) == 0.0
    assert mass_ease("iris", 1.0) == 1.0
    try:
        mass_ease("feather", 0.5); raise AssertionError("unknown mass")
    except ValueError:
        pass


def test_riso_check_mass_variety():
    r = check_mass_variety(["iris", "iris", "iris"])
    assert not r["ok"] and "slideshow" in r["findings"][0]
    assert check_mass_variety(["stone", "leaf", "iris"])["ok"]
    assert check_mass_variety(["stone"])["ok"]
    for bad in (lambda: check_mass_variety([]),
                lambda: check_mass_variety(["stone", "feather"])):
        try:
            bad(); raise AssertionError("bad variety check")
        except ValueError:
            pass


def test_arc_warp_span_clamps_low():
    # Short text on a wide arc: natural span < 1.8 rad clamps up.
    plan = arc_warp_plan("ab", 1000.0, em_px=64.0)
    assert plan["span_rad"] == ARC_SPAN_MIN_RAD
    assert plan["span_clamped"] is True
    assert plan["span_requested_rad"] < ARC_SPAN_MIN_RAD


def test_arc_warp_span_clamps_high():
    # Long text on a tight arc: natural span > 2.6 rad clamps down.
    plan = arc_warp_plan("a" * 40, 100.0, em_px=64.0)
    assert plan["span_rad"] == ARC_SPAN_MAX_RAD
    assert plan["span_clamped"] is True


def test_arc_warp_glyphs_on_circle_and_tangent():
    import math
    plan = arc_warp_plan("hello", 200.0, em_px=64.0,
                         center=(100.0, 50.0))
    assert len(plan["glyphs"]) == 5
    for g in plan["glyphs"]:
        dist = math.hypot(g["x"] - 100.0, g["y"] - 50.0)
        assert abs(dist - 200.0) < 1e-6
        assert abs(g["rotation_deg"]
                   - (math.degrees(g["angle_rad"]) + 90.0)) < 1e-6


def test_arc_warp_angles_monotonic_both_directions():
    # 17 glyphs at r=400: clamped span 1.8 rad, sagitta ~0.56 px < 1.5.
    cw = arc_warp_plan("hello world hello", 400.0, em_px=64.0,
                       direction=1)
    ccw = arc_warp_plan("hello world hello", 400.0, em_px=64.0,
                        direction=-1)
    angs = [g["angle_rad"] for g in cw["glyphs"]]
    assert all(b > a for a, b in zip(angs, angs[1:]))
    angs = [g["angle_rad"] for g in ccw["glyphs"]]
    assert all(b < a for a, b in zip(angs, angs[1:]))
    assert arc_warp_check(cw)["ok"]
    assert arc_warp_check(ccw)["ok"]


def test_arc_warp_check_flags_sagitta_and_span():
    # One wide glyph on a tiny arc: chord sagitta ~11 px > 1.5 px.
    plan = arc_warp_plan("a", 20.0, em_px=64.0)
    assert not arc_warp_check(plan)["ok"]
    assert any("sagitta" in f for f in arc_warp_check(plan)["findings"])
    # Tampered span outside the clamp is flagged too.
    good = arc_warp_plan("hello", 200.0, em_px=64.0)
    good["span_rad"] = 3.0
    findings = arc_warp_check(good)["findings"]
    assert any("span" in f for f in findings)


def test_arc_warp_bad_inputs_raise():
    for bad in (lambda: arc_warp_plan("", 200.0),
                lambda: arc_warp_plan("hi", 0.0),
                lambda: arc_warp_plan("hi", 200.0, em_px=0.0),
                lambda: arc_warp_plan("hi", 200.0, direction=0)):
        try:
            bad(); raise AssertionError("bad arc warp accepted")
        except ValueError:
            pass
    try:
        arc_warp_check({"kind": "mystery"}); raise AssertionError("bad kind")
    except ValueError:
        pass


def test_glyph_advance_model():
    # Space narrower than a letter; Arabic wider than Latin at same em.
    assert _glyph_advance(" ", 64.0) < _glyph_advance("a", 64.0)
    assert _glyph_advance("ب", 64.0) > _glyph_advance("a", 64.0)
    assert _glyph_advance("a", 64.0) == 0.55 * 64.0


def test_ring_text_repeats_until_min_radius():
    # em 64: rings at 64, 92.8, 121.6 — final radius >= 1.7 em (108.8).
    plan = ring_text_plan("ab", em_px=64.0)
    assert plan["repeat_count"] == 3
    assert plan["gap_px"] == RING_GAP_EM * 64.0
    assert abs(plan["final_radius_px"] - 121.6) < 1e-9
    assert plan["final_radius_px"] >= RING_MIN_RADIUS_EM * 64.0
    radii = [r["radius_px"] for r in plan["rings"]]
    assert len(radii) == 3
    assert all(abs(a - b) < 1e-9
               for a, b in zip(radii, [64.0, 92.8, 121.6]))
    assert arc_warp_check(plan)["ok"]


def test_ring_text_repeats_text_around_circle():
    # "النور" (5 Arabic letters, em 120): ring 120 px has circumference
    # 754 px vs 372 px of text, so the text repeats 2x per ring and one
    # glyph stays near its natural advance instead of stretching 2x.
    plan = ring_text_plan("النور", em_px=120.0)
    assert plan["rings"][0]["repetitions"] == 2
    assert len(plan["rings"][0]["glyphs"]) == 5 * 2
    natural = 0.62 * 120.0
    for ring in plan["rings"]:
        for g in ring["glyphs"]:
            assert 0.5 * natural < g["advance_px"] < 1.5 * natural
    assert arc_warp_check(plan)["ok"]


def test_ring_text_check_flags_rule_breaks():
    plan = ring_text_plan("ab", em_px=64.0)
    too_many = dict(plan)
    too_many["repeat_count"] = RING_MAX_REPEATS + 1
    assert any("repeats" in f
               for f in arc_warp_check(too_many)["findings"])
    short = dict(plan)
    short["final_radius_px"] = 10.0
    assert any("radius" in f
               for f in arc_warp_check(short)["findings"])
    wide_gap = dict(plan)
    wide_gap["gap_px"] = 999.0
    assert any("gap" in f for f in arc_warp_check(wide_gap)["findings"])


def test_star_points_eight_point():
    import math
    star = star_points(100.0)
    assert len(star["points"]) == 16
    assert star["inner_radius_px"] == STAR_INNER_RATIO * 100.0
    for i, (x, y) in enumerate(star["points"]):
        dist = math.hypot(x, y)
        want = 100.0 if i % 2 == 0 else 42.0
        assert abs(dist - want) < 1e-6
    # First outer point is at the top.
    assert abs(star["points"][0][0]) < 1e-6
    assert star["points"][0][1] == -100.0


def test_khatt_constants_match_study():
    assert ARC_SPAN_MIN_RAD == 1.8
    assert ARC_SPAN_MAX_RAD == 2.6
    assert ARC_CHORD_TOLERANCE_PX == 1.5
    assert RING_GAP_EM == 0.45
    assert RING_MAX_REPEATS == 8
    assert RING_MIN_RADIUS_EM == 1.7
    assert STAR_INNER_RATIO == 0.42
    assert MIRROR_GAP_EM == 0.08
    assert MARGIN_EM == 0.45


def _principles_good_moves():
    return [
        {"name": "leap", "beat": 1, "focus": True, "kind": "move",
         "dx": 120, "dy": -80, "duration_s": 0.6, "mass": 1.0,
         "ease": "ease-out", "path": "arc", "anticipation_s": 0.15,
         "method": "pose-to-pose", "exaggeration": 1.3},
        {"name": "land", "beat": 2, "focus": True, "kind": "impact",
         "duration_s": 0.3, "mass": 1.0, "ease": "ease-in-out",
         "path": "arc", "anticipation_s": 0.1,
         "method": "pose-to-pose", "squash": (1.25, 0.8),
         "trailing": True, "follow_lag_s": 0.12},
        {"name": "scarf", "beat": 2, "secondary": True, "kind": "move",
         "dx": 30, "duration_s": 0.4, "mass": 0.3, "ease": "ease-out",
         "path": "arc", "anticipation_s": 0.05,
         "method": "straight-ahead", "trailing": True,
         "follow_lag_s": 0.2},
    ]


def _principles_bad_moves():
    return [
        {"name": "jump", "beat": 1, "focus": True, "kind": "move",
         "dx": 150, "duration_s": 0.05, "mass": 1.0, "ease": "linear",
         "path": "straight"},
        {"name": "land", "beat": 1, "focus": True, "kind": "impact",
         "duration_s": 0.5, "mass": 2.0, "ease": "ease-in-out",
         "path": "arc", "squash": (1.5, 1.5)},
        {"name": "heavy", "beat": 2, "focus": True, "kind": "move",
         "dx": 150, "duration_s": 0.2, "mass": 3.0,
         "ease": "ease-in-out", "path": "arc"},
        {"name": "light", "beat": 2, "kind": "move", "dx": 150,
         "duration_s": 0.6, "mass": 0.5, "ease": "ease-in-out",
         "path": "arc", "method": "pose-to-pose"},
    ]


def test_motion_principles_twelve_registered():
    assert len(MOTION_PRINCIPLES) == 12
    ids = [p["id"] for p in MOTION_PRINCIPLES]
    assert len(set(ids)) == 12
    for p in MOTION_PRINCIPLES:
        assert p["name"] and p["title"] and p["check"]
    assert MOTION_PRINCIPLE_METHODS == ("straight-ahead", "pose-to-pose")
    assert MOTION_PRINCIPLE_SQUASH_TOL == 0.05
    assert MOTION_PRINCIPLE_MIN_DURATION_S == 0.08
    assert MOTION_PRINCIPLE_MAX_DURATION_S == 4.0
    assert MOTION_PRINCIPLE_BIG_MOVE_PX == 100.0
    assert MOTION_PRINCIPLE_BIG_TURN_DEG == 90.0
    assert MOTION_PRINCIPLE_SCALE_MIN == 0.2
    assert MOTION_PRINCIPLE_SCALE_MAX == 3.0


def test_motion_principles_good_plan_ships():
    plan = motion_principles_plan(
        _principles_good_moves(),
        appeal_note="the braid flies, the landing is soft")
    assert plan["kind"] == "motion_principles"
    assert plan["ok"] is True
    assert plan["errors"] == 0 and plan["warnings"] == 0
    result = motion_principles_check(plan)
    assert result["ok"] is True
    assert result["moves"] == 3 and result["beats"] == 2
    assert result["principles"] == 12
    assert "SHIPS" in motion_principles_text(plan)


def test_motion_principles_bad_plan_blocks():
    plan = motion_principles_plan(_principles_bad_moves())
    result = motion_principles_check(plan)
    assert result["ok"] is False
    assert result["errors"] == 13
    assert result["warnings"] == 1
    assert {f["code"] for f in result["findings"]} == {
        "principle-no-anticipation", "principle-no-method",
        "principle-linear-ease", "principle-straight-path",
        "principle-timing", "principle-squash-volume",
        "principle-staging", "principle-timing-mass",
        "principle-no-appeal"}
    assert "BLOCKED" in motion_principles_text(plan)


def test_motion_principles_squash_volume():
    base = {"name": "land", "beat": 1, "focus": True, "kind": "impact",
            "duration_s": 0.3, "method": "pose-to-pose",
            "ease": "ease-in-out", "path": "arc"}
    no_squash = motion_principles_check(
        motion_principles_plan([dict(base)],
                               appeal_note="soft"))
    assert any(f["code"] == "principle-no-squash"
               for f in no_squash["findings"])
    for squash in ((1.0, 1.0), (1.25, 0.8), (0.8, 1.25)):
        ok = motion_principles_check(motion_principles_plan(
            [dict(base, squash=squash)], appeal_note="soft"))
        assert ok["errors"] == 0, squash
    doubled = motion_principles_check(motion_principles_plan(
        [dict(base, squash=(1.5, 1.5))], appeal_note="soft"))
    assert any(f["code"] == "principle-squash-volume"
               for f in doubled["findings"])
    broken = motion_principles_check(motion_principles_plan(
        [dict(base, squash=(0.0, 1.0))], appeal_note="soft"))
    assert any(f["code"] == "principle-volume-break"
               for f in broken["findings"])


def test_motion_principles_anticipation_arcs_and_method():
    base = {"name": "step", "beat": 1, "focus": True, "kind": "move",
            "duration_s": 0.5, "method": "pose-to-pose",
            "ease": "ease-in-out", "path": "arc",
            "anticipation_s": 0.1}
    small = motion_principles_check(motion_principles_plan(
        [dict(base, dx=20, anticipation_s=0.0)], appeal_note="calm"))
    assert small["errors"] == 0
    big = motion_principles_check(motion_principles_plan(
        [dict(base, dx=150, anticipation_s=0.0)], appeal_note="calm"))
    assert any(f["code"] == "principle-no-anticipation"
               for f in big["findings"])
    straight = motion_principles_check(motion_principles_plan(
        [dict(base, dx=50, path="straight")], appeal_note="calm"))
    assert any(f["code"] == "principle-straight-path"
               for f in straight["findings"])
    no_method = motion_principles_check(motion_principles_plan(
        [dict(base, dx=50, method="")], appeal_note="calm"))
    assert any(f["code"] == "principle-no-method"
               for f in no_method["findings"])
    linear = motion_principles_check(motion_principles_plan(
        [dict(base, dx=50, ease="linear")], appeal_note="calm"))
    assert any(f["code"] == "principle-linear-ease"
               for f in linear["findings"])


def test_motion_principles_staging_and_secondary():
    one = {"name": "a", "beat": 1, "focus": True, "kind": "move",
           "dx": 10, "duration_s": 0.5, "method": "pose-to-pose",
           "ease": "ease-in-out", "path": "arc"}
    two = dict(one, name="b")
    staged = motion_principles_check(motion_principles_plan(
        [one, two], appeal_note="one focus"))
    assert any(f["code"] == "principle-staging"
               for f in staged["findings"])
    none_focus = motion_principles_check(motion_principles_plan(
        [dict(one, focus=False)], appeal_note="none"))
    assert any(f["code"] == "principle-staging"
               for f in none_focus["findings"])
    competing = motion_principles_check(motion_principles_plan(
        [dict(one, secondary=True)], appeal_note="competes"))
    assert any(f["code"] == "principle-secondary-competes"
               for f in competing["findings"])


def test_motion_principles_timing_and_mass():
    base = {"name": "m", "beat": 1, "focus": True, "kind": "move",
            "dx": 100, "method": "pose-to-pose", "ease": "ease-in-out",
            "path": "arc", "anticipation_s": 0.1}
    fast = motion_principles_check(motion_principles_plan(
        [dict(base, duration_s=0.05)], appeal_note="fast"))
    assert any(f["code"] == "principle-timing"
               for f in fast["findings"])
    slow = motion_principles_check(motion_principles_plan(
        [dict(base, duration_s=5.0)], appeal_note="slow"))
    assert any(f["code"] == "principle-timing"
               for f in slow["findings"])
    heavy_fast = motion_principles_check(motion_principles_plan(
        [dict(base, name="heavy", mass=3.0, duration_s=0.2),
         dict(base, name="light", beat=2, focus=True, mass=0.5,
              duration_s=0.6)], appeal_note="mass"))
    assert any(f["code"] == "principle-timing-mass"
               for f in heavy_fast["findings"])
    heavy_slow = motion_principles_check(motion_principles_plan(
        [dict(base, name="heavy", mass=3.0, duration_s=0.6),
         dict(base, name="light", beat=2, focus=True, mass=0.5,
              duration_s=0.2)], appeal_note="mass"))
    assert heavy_slow["errors"] == 0


def test_motion_principles_exaggeration_and_follow_through():
    base = {"name": "m", "beat": 1, "focus": True, "kind": "move",
            "dx": 10, "duration_s": 0.5, "method": "pose-to-pose",
            "ease": "ease-in-out", "path": "arc"}
    flat = motion_principles_check(motion_principles_plan(
        [dict(base, exaggeration=1.0)], appeal_note="flat"))
    assert any(f["code"] == "principle-exaggeration"
               for f in flat["findings"])
    bold = motion_principles_check(motion_principles_plan(
        [dict(base, exaggeration=1.4)], appeal_note="bold"))
    assert bold["errors"] == 0
    no_lag = motion_principles_check(motion_principles_plan(
        [dict(base, trailing=True, follow_lag_s=0.0)],
        appeal_note="dead"))
    assert any(f["code"] == "principle-no-follow-through"
               for f in no_lag["findings"])


def test_motion_principles_check_rederives_and_empty():
    plan = motion_principles_plan(_principles_bad_moves())
    tampered = dict(plan)
    tampered["findings"] = []
    tampered["errors"] = 0
    assert motion_principles_check(tampered)["errors"] == 13
    empty = motion_principles_check(
        motion_principles_plan([], appeal_note="nothing"))
    assert empty["errors"] == 1
    assert empty["findings"][0]["code"] == "principle-empty-plan"
    try:
        motion_principles_check({"kind": "nope"})
    except ValueError:
        pass
    else:
        raise AssertionError("wrong kind must raise ValueError")


def test_motion_principles_report_and_text():
    good = motion_principles_plan(
        _principles_good_moves(), appeal_note="the braid flies")
    report = motion_principles_report(good)
    assert report["ok"] is True and report["by_code"] == {}
    assert report["text"].startswith("motion principles: 3 move(s)")
    bad = motion_principles_report(
        motion_principles_plan(_principles_bad_moves()))
    assert bad["by_code"]["principle-no-anticipation"] == 3
    assert bad["by_code"]["principle-no-method"] == 3


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
