"""Tests for film_pipeline governance (v2 additions).

Run: python3 -m pytest test_film_pipeline_v2.py
or: python3 test_film_pipeline_v2.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_pipeline import (  # noqa: E402
    ACCEPTANCE_TESTS, AUDIO_FIRST_IMAGE_S, MAX_REVIEW_ROUNDS,
    SAMPLE_SHOT_ID, SHOTBOOK_FACES, BRIEF_MODES, brief_claims_check,
    brief_manifest_plan, frame_zero_poster, image_windows,
    keep_flag, layout_rhythm_check, make_shot, make_shotbook,
    make_storyboard, never_put_back, one_hero_per_line,
    run_three_tests, sample_shot_gate, segmented_master_plan,
    shotbook_entry, silence_before_hit, time_forward_ok,
    triple_acceptance, directions_gate, versioned_revision,
)


def _board():
    shots = [make_shot("s01", "Hook", 8.0, poster=True),
             make_shot("s02", "Body", 16.0),
             make_shot("s03", "Payoff", 8.0)]
    return make_storyboard("Test film", shots, fps=24)


def _entries():
    return [shotbook_entry("s01", background="sky", subject="hero",
                           text="Hook line",
                           beats=[{"t": 0.0, "anchor": "w0",
                                   "what": "hero enters"}],
                           material="V:hero.mp4", skinning="card->gold"),
            shotbook_entry("s02", material="V:body.mp4"),
            shotbook_entry("s03", material="文")]


def test_shotbook_faces_are_three():
    assert SHOTBOOK_FACES == ("background", "subject", "text")


def test_shotbook_entry_shape():
    e = shotbook_entry("s01", background="sky", subject="hero",
                       text="line", material="V:x.mp4")
    assert e["faces"] == {"background": "sky", "subject": "hero",
                          "text": "line"}
    assert e["material"] == "V:x.mp4"
    assert e["beats"] == [] and e["unfinished"] == []


def test_make_shotbook_valid():
    sb = make_shotbook(_board(), _entries(),
                       style_sheet={"domain": "history"},
                       sample_shot_id="s01")
    assert sb["valid"] is True and sb["errors"] == []
    assert sb["sample_shot"] == "s01"
    assert sb["g0_style_sheet"] == {"domain": "history"}


def test_make_shotbook_missing_entry_fails():
    sb = make_shotbook(_board(), _entries()[:2])
    assert sb["valid"] is False
    assert any("s03" in e for e in sb["errors"])


def test_make_shotbook_unknown_entry_fails():
    entries = _entries() + [shotbook_entry("s99")]
    sb = make_shotbook(_board(), entries)
    assert sb["valid"] is False


def test_sample_shot_gate_passes_when_approved_and_only_sample():
    sb = make_shotbook(_board(), _entries())
    gate = sample_shot_gate(sb, True, ["s01"])
    assert gate["passed"] is True and gate["reasons"] == []


def test_sample_shot_gate_blocks_unapproved():
    sb = make_shotbook(_board(), _entries())
    gate = sample_shot_gate(sb, False, ["s01"])
    assert gate["passed"] is False
    assert any("not approved" in r for r in gate["reasons"])


def test_sample_shot_gate_blocks_build_ahead():
    sb = make_shotbook(_board(), _entries())
    gate = sample_shot_gate(sb, True, ["s01", "s02"])
    assert gate["passed"] is False
    assert any("s02" in r for r in gate["reasons"])


def test_directions_gate_needs_three_and_treatment():
    assert directions_gate([{"name": "a"}, {"name": "b"}, {"name": "c"}],
                           "treatment text")["passed"] is True
    bad = directions_gate([{"name": "a"}], "")
    assert bad["passed"] is False
    assert bad["directions"] == 1 and bad["treatment_chars"] == 0


def test_triple_acceptance_passes():
    gates = [{"name": "motion", "passed": True},
             {"name": "beat", "passed": True}]
    rounds = [{"reviewer": "independent", "p0_p1_fixed": True}]
    out = triple_acceptance(gates, rounds)
    assert out["accepted"] is True and out["rounds"] == 1


def test_triple_acceptance_rejects_self_review():
    out = triple_acceptance([{"name": "m", "passed": True}],
                            [{"reviewer": "self", "p0_p1_fixed": True}])
    assert out["accepted"] is False
    assert any("self-review" in r for r in out["reasons"])


def test_triple_acceptance_rejects_failed_gate_and_unfixed_p0():
    out = triple_acceptance([{"name": "m", "passed": False}],
                            [{"reviewer": "independent",
                              "p0_p1_fixed": False}])
    assert out["accepted"] is False
    assert len(out["reasons"]) == 2


def test_triple_acceptance_cap_is_three_rounds():
    assert MAX_REVIEW_ROUNDS == 3
    rounds = [{"reviewer": "independent", "p0_p1_fixed": True}] * 4
    out = triple_acceptance([{"name": "m", "passed": True}], rounds)
    assert out["accepted"] is False
    assert any("cap 3" in r for r in out["reasons"])


def test_segmented_master_plan_frame_count():
    plan = segmented_master_plan(_board())
    assert plan["frame_count_ok"] is True
    assert plan["total_frames"] == 32 * 24  # 32 s at 24 fps
    assert plan["expected_frames"] == 768
    assert len(plan["segments"]) == 3
    assert plan["audio"] == "whole-track-once"
    assert all(s["process"] == "single" for s in plan["segments"])
    assert plan["segments"][0]["frames"] == 192


def test_frame_zero_poster():
    assert frame_zero_poster(_board()) == {"ok": True, "shot_id": "s01",
                                           "poster": True}
    board = make_storyboard("X", [make_shot("s01", "Hook", 4.0)])
    assert frame_zero_poster(board)["ok"] is False


def test_three_tests_names():
    assert ACCEPTANCE_TESTS == ("is-it-this-product", "energy-shape",
                                "is-any-stretch-a-slide")


def test_run_three_tests_all_pass():
    out = run_three_tests(True, True, False)
    assert out["passed"] is True and out["failed"] == []


def test_run_three_tests_stretch_slide_fails():
    out = run_three_tests(True, True, True)
    assert out["passed"] is False
    assert out["failed"] == ["is-any-stretch-a-slide"]
    assert out["tests"]["is-any-stretch-a-slide"] is False


def test_versioned_revision_paths():
    assert versioned_revision("film1", 1) == {
        "film_id": "film1", "revision": 1, "previous_revision": None,
        "path": "film1/rev01"}
    rev2 = versioned_revision("film1", 2, previous_revision=1)
    assert rev2["path"] == "film1/rev02"
    assert rev2["previous_revision"] == 1


def test_versioned_revision_wrong_previous_raises():
    try:
        versioned_revision("film1", 3, previous_revision=1)
    except ValueError:
        return
    raise AssertionError("wrong previous revision accepted")


def test_keep_flag_dedupes_and_sorts():
    out = keep_flag(["b", "a", "a"], ["x", "x"])
    assert out == {"kept": ["a", "b"], "flagged": ["x"]}


def test_never_put_back():
    assert never_put_back(["old-line", "bad-card"], "old-line") is True
    assert never_put_back(["old-line"], "new-line") is False


def test_silence_before_hit():
    assert silence_before_hit(10.0) == (9.5, 10.0)
    assert silence_before_hit(0.2) == (0.0, 0.2)
    assert silence_before_hit(10.0, silence_s=1.0) == (9.0, 10.0)


def test_image_windows_eight_seconds():
    assert AUDIO_FIRST_IMAGE_S == 8.0
    assert image_windows(24.0) == [(0.0, 8.0), (8.0, 16.0), (16.0, 24.0)]
    assert image_windows(20.0) == [(0.0, 8.0), (8.0, 16.0), (16.0, 20.0)]
    assert image_windows(4.0) == [(0.0, 4.0)]


def test_one_hero_per_line():
    ok = one_hero_per_line([{"line": "a", "heroes": ["hero"]},
                            {"line": "b", "heroes": []}])
    assert ok["ok"] is True
    bad = one_hero_per_line([{"line": "a", "heroes": ["h1", "h2"]}])
    assert bad["ok"] is False and len(bad["violations"]) == 1


def test_time_forward_ok():
    assert time_forward_ok([{"t": 0.0}, {"t": 1.5}, {"t": 1.5},
                            {"t": 3.0}])["ok"] is True
    bad = time_forward_ok([{"t": 2.0}, {"t": 1.0}])
    assert bad["ok"] is False


def test_layout_rhythm_card_three_in_a_row():
    shots = [{"card": "c1", "host_form": "chip", "material_container": "bed",
              "broll": "b1"},
             {"card": "c1", "host_form": "half", "material_container": "bed",
              "broll": "b2"},
             {"card": "c1", "host_form": "chip", "material_container": "bed",
              "broll": "b3"}]
    out = layout_rhythm_check(shots)
    assert out["ok"] is False
    assert any("3 shots in a row" in v for v in out["violations"])


def test_layout_rhythm_card_over_one_third():
    shots = []
    for i in range(6):
        shots.append({"card": "c1" if i < 3 else "c%d" % i,
                      "host_form": "chip" if i % 2 else "half",
                      "material_container": "bed" if i % 2 else "cell",
                      "broll": "b%d" % i})
    out = layout_rhythm_check(shots)
    assert out["ok"] is False
    assert any("> 1/3" in v for v in out["violations"])


def test_layout_rhythm_no_change_every_three():
    shots = [{"card": "c%d" % i, "host_form": "chip",
              "material_container": "bed", "broll": "b%d" % i}
             for i in range(3)]
    out = layout_rhythm_check(shots)
    assert out["ok"] is False
    assert any("neither host form nor material container changes" in v
               for v in out["violations"])


def test_layout_rhythm_adjacent_broll():
    shots = [{"card": "c1", "host_form": "chip",
              "material_container": "bed", "broll": "same"},
             {"card": "c2", "host_form": "half",
              "material_container": "cell", "broll": "same"}]
    out = layout_rhythm_check(shots)
    assert out["ok"] is False
    assert any("adjacent" in v for v in out["violations"])


def test_layout_rhythm_clean_passes():
    shots = [{"card": "c%d" % i,
              "host_form": "chip" if i % 2 else "half",
              "material_container": "bed" if i % 2 else "cell",
              "broll": "b%d" % i} for i in range(6)]
    assert layout_rhythm_check(shots)["ok"] is True



def test_shot_take_plan():
    from film_pipeline import shot_take_plan, TAKE_CHAIN_STAGES
    full={s:True for s in TAKE_CHAIN_STAGES}
    r=shot_take_plan([{"shot":"s1","stages":full},
                      {"shot":"s2","stages":{**full,"continuity":False}},
                      {"shot":"s3","stages":{"cinematographer":True}}])
    assert not r["ok"] and r["approved"]==("s1",)
    assert r["entries"][1]["retake_from"]=="continuity"
    assert r["entries"][2]["pending"]==("renderer","critic","continuity")

def test_edit_decision_plan():
    from film_pipeline import edit_decision_plan
    r=edit_decision_plan([{"shot":"s1","duration_s":2.5,"approved":True},
                          {"shot":"s2","duration_s":3,"approved":False},
                          {"shot":"s3","duration_s":1.5,"approved":True}])
    assert not r["ok"] and r["gaps"]==("s2",) and r["total_s"]==4.0
    assert r["entries"][1]["start_s"]==2.5 and r["entries"][1]["end_s"]==4.0

def test_take_plans_reject_bad():
    from film_pipeline import shot_take_plan, edit_decision_plan
    for fn in (lambda: shot_take_plan([]),
               lambda: shot_take_plan([{"shot":"a","stages":{"bogus":True}}]),
               lambda: shot_take_plan([{"shot":"a"},{"shot":"a"}]),
               lambda: edit_decision_plan([]),
               lambda: edit_decision_plan([{"shot":"a","duration_s":0,"approved":True}])):
        try:
            fn(); raise AssertionError("bad take plan")
        except ValueError: pass



def test_storyboard_canvas_plan():
    from film_pipeline import storyboard_canvas_plan
    r=storyboard_canvas_plan(
        [{"id":"ref","kind":"reference"},{"id":"pv","kind":"previs"},
         {"id":"s1","kind":"shot"},{"id":"n1","kind":"note"}],
        [{"from":"ref","to":"pv"},{"from":"pv","to":"s1"}])
    assert r["order"]==("ref","n1","pv","s1") or r["order"].index("ref")<r["order"].index("pv")<r["order"].index("s1")
    assert r["ancestors"]["s1"]==("ref","pv") and r["orphans"]==("n1",)
    assert r["shots"]==("s1",)

def test_previs_capture_plan():
    from film_pipeline import previs_capture_plan
    r=previs_capture_plan([
        {"shot":"s2","t":4,"views":["a","b","c"],"camera_mode":"follow","source_node":"pv"},
        {"shot":"s1","t":1,"views":["a","b","c","d"],"camera_mode":"look_at","source_node":"pv"}])
    assert not r["ok"] and r["incomplete"]==("s2",)
    assert [e["shot"] for e in r["entries"]]==["s1","s2"]
    assert r["entries"][0]["complete"] and r["entries"][0]["source_node"]=="pv"

def test_canvas_plans_reject_bad():
    from film_pipeline import storyboard_canvas_plan, previs_capture_plan
    for fn in (lambda: storyboard_canvas_plan([],[]),
               lambda: storyboard_canvas_plan([{"id":"a","kind":"bogus"}],[]),
               lambda: storyboard_canvas_plan([{"id":"a","kind":"shot"},{"id":"b","kind":"shot"}],
                   [{"from":"a","to":"b"},{"from":"b","to":"a"}]),
               lambda: storyboard_canvas_plan([{"id":"a","kind":"shot"}],[{"from":"a","to":"x"}]),
               lambda: previs_capture_plan([]),
               lambda: previs_capture_plan([{"shot":"s","t":-1,"views":[],"source_node":"p"}]),
               lambda: previs_capture_plan([{"shot":"s","t":0,"views":["a","a"],"source_node":"p"}]),
               lambda: previs_capture_plan([{"shot":"s","t":0,"views":[],"camera_mode":"bogus","source_node":"p"}])):
        try:
            fn(); raise AssertionError("bad canvas plan")
        except ValueError: pass


def test_runtime_override_plan():
    from film_pipeline import runtime_override_plan
    authored={"fps":24,"stage":{"w":1080,"h":1920},"shots":["a"]}
    r=runtime_override_plan(authored,{"stage":{"w":720},"shots":["a","b"]})
    assert r["effective"]=={"fps":24,"stage":{"w":720,"h":1920},"shots":["a","b"]}
    assert r["changed"]==("shots","stage.w")
    assert authored=={"fps":24,"stage":{"w":1080,"h":1920},"shots":["a"]}
    r["effective"]["stage"]["w"]=1
    assert authored["stage"]["w"]==1080

def test_format_migration_plan():
    from film_pipeline import format_migration_plan
    steps=[{"from":19,"to":20,"name":"add-graph"},{"from":20,"to":21,"name":"bundle"}]
    r=format_migration_plan(19,21,steps)
    assert r["step_count"]==2 and [s["name"] for s in r["steps"]]==["add-graph","bundle"]
    assert format_migration_plan(21,21,steps)["steps"]==[]

def test_override_and_migration_reject_bad():
    from film_pipeline import runtime_override_plan, format_migration_plan
    for fn in (lambda: runtime_override_plan({"fps":24},{"bogus":1}),
               lambda: runtime_override_plan({},{"fps":24}),
               lambda: format_migration_plan(21,19,[]),
               lambda: format_migration_plan(19,21,[{"from":19,"to":20,"name":"x"}]),
               lambda: format_migration_plan(19,20,[{"from":19,"to":19,"name":"x"}]),
               lambda: format_migration_plan(19,21,[{"from":19,"to":20,"name":"a"},
                                                     {"from":19,"to":21,"name":"b"}])):
        try:
            fn(); raise AssertionError("bad override/migration")
        except ValueError: pass



def test_shared_clock_plan():
    from film_pipeline import shared_clock_plan
    r=shared_clock_plan([
        {"name":"anim","kind":"animation","events":[0.0,0.5]},
        {"name":"type","kind":"typography","events":[0.51]},
        {"name":"music","kind":"music","events":[1.0]},
        {"name":"sfx","kind":"sound","events":[]}],fps=24,duration_s=2.0)
    assert r["kinds_present"]==("animation","music","sound","typography")
    assert r["tracks"][0]["events"][1]=={"t":0.5,"frame":12,"drift_s":0.0}
    assert r["tracks"][1]["events"][0]["frame"]==12
    assert r["within_half_frame"] and r["max_abs_drift_s"]<0.02

def test_master_output_plan():
    from film_pipeline import master_output_plan
    r=master_output_plan([
        {"name":"wide","width":1920,"height":1080,"fps":24},
        {"name":"vertical","width":1080,"height":1920,"fps":24}],duration_s=6.0)
    assert r["has_portrait"] and r["has_landscape"]
    assert [o["frames"] for o in r["outputs"]]==[144,144]
    assert r["total_pixel_frames"]==2*1920*1080*144

def test_shared_clock_and_master_reject_bad():
    from film_pipeline import shared_clock_plan, master_output_plan
    for fn in (lambda: shared_clock_plan([],fps=24),
               lambda: shared_clock_plan([{"name":"a","kind":"bogus","events":[]}]),
               lambda: shared_clock_plan([{"name":"a","kind":"music","events":[3.0]}],duration_s=2.0),
               lambda: shared_clock_plan([{"name":"a","kind":"music","events":[]},
                                          {"name":"a","kind":"sound","events":[]}]),
               lambda: master_output_plan([],duration_s=1.0),
               lambda: master_output_plan([{"name":"x","width":1081,"height":1920,"fps":24}],duration_s=1.0),
               lambda: master_output_plan([{"name":"x","width":1080,"height":1920,"fps":0}],duration_s=1.0)):
        try:
            fn(); raise AssertionError("bad clock/master plan")
        except ValueError: pass


def test_tick_timebase_plan():
    from film_pipeline import tick_timebase_plan
    r=tick_timebase_plan([(24000,1001),(30000,1001),(60000,1001),(24,1),(48000,1),(44100,1)])
    assert r["all_exact"] and r["ok"]
    assert r["rates"][0]["ticks_per_unit"]==254016000000*1001//24000
    assert not tick_timebase_plan([(11,1)])["all_exact"]

def test_three_point_edit_plan():
    from film_pipeline import three_point_edit_plan
    assert three_point_edit_plan(240,48,24,"insert")["new_total_frames"]==264
    assert three_point_edit_plan(240,48,24,"insert")["downstream_shift"]==24
    assert three_point_edit_plan(240,48,24,"overwrite")["new_total_frames"]==240
    assert three_point_edit_plan(240,228,24,"overwrite")["new_total_frames"]==252
    lift=three_point_edit_plan(240,48,24,"lift")
    assert lift["new_total_frames"]==240 and lift["gap_frames"]==24
    ext=three_point_edit_plan(240,48,24,"extract")
    assert ext["new_total_frames"]==216 and ext["downstream_shift"]==-24

def test_tick_and_edit_reject_bad():
    from film_pipeline import tick_timebase_plan, three_point_edit_plan
    for fn in (lambda: tick_timebase_plan([]),
               lambda: tick_timebase_plan([(0,1)]),
               lambda: three_point_edit_plan(240,241,24,"insert"),
               lambda: three_point_edit_plan(240,48,0,"insert"),
               lambda: three_point_edit_plan(240,48,24,"bogus"),
               lambda: three_point_edit_plan(240,228,24,"extract")):
        try:
            fn(); raise AssertionError("bad tick/edit plan")
        except ValueError: pass


def test_cut_list_plan():
    from film_pipeline import cut_list_plan
    r = cut_list_plan([
        {"id": "a", "source": "cam1", "start": 2.0, "end": 5.0, "approved": True},
        {"id": "b", "source": "cam1", "start": 8.0, "end": 9.5, "approved": False},
        {"id": "c", "source": "cam2", "start": 0.0, "end": 1.0, "approved": True}])
    assert [s["id"] for s in r["render"]] == ["a", "c"]
    assert r["pending"] == ["b"] and not r["ok"]
    assert r["total_duration"] == 4.0
    assert (r["render"][1]["output_start"], r["render"][1]["output_end"]) == (3.0, 4.0)


def test_transition_justification_plan():
    from film_pipeline import transition_justification_plan
    r = transition_justification_plan([
        {"id": "x", "transition": "dissolve", "time_change": True},
        {"id": "y", "transition": "push"},
        {"id": "z", "transition": "cut", "place_change": True}])
    assert [b["planned"] for b in r["boundaries"]] == ["dissolve", "cut", "cut"]
    assert r["unjustified"] == ["y"] and not r["ok"]
    assert r["boundaries"][0]["reasons"] == ["time"]


def test_cut_list_and_transition_reject_bad():
    from film_pipeline import cut_list_plan, transition_justification_plan
    for fn in (lambda: cut_list_plan([]),
               lambda: cut_list_plan([{"id": "a", "source": "s", "start": 3, "end": 3, "approved": True}]),
               lambda: cut_list_plan([
                   {"id": "a", "source": "s", "start": 0, "end": 4, "approved": True},
                   {"id": "b", "source": "s", "start": 3, "end": 5, "approved": True}]),
               lambda: cut_list_plan([
                   {"id": "a", "source": "s", "start": 0, "end": 1, "approved": True},
                   {"id": "a", "source": "s", "start": 2, "end": 3, "approved": True}]),
               lambda: transition_justification_plan([]),
               lambda: transition_justification_plan([{"transition": "spin"}])):
        try:
            fn(); raise AssertionError("bad cut/transition plan")
        except ValueError: pass


def test_svg_import_review_plan():
    from film_pipeline import svg_import_review_plan
    r=svg_import_review_plan(
        [{"id":"a","kind":"rect"},{"id":"b","kind":"filter"},
         {"id":"c","kind":"script"}],
        supported={"rect","path"}, approximated={"filter":"blur baked"})
    assert r["kept"]==["a"] and r["editable_count"]==2
    assert r["approximated"][0]["loss"]=="blur baked"
    assert r["dropped"]==[{"id":"c","kind":"script"}]
    assert not r["ok"] and not r["lossless"]
    assert svg_import_review_plan([{"id":"a","kind":"rect"}],{"rect"})["lossless"]

def test_single_evaluator_plan():
    from film_pipeline import single_evaluator_plan
    r=single_evaluator_plan(
        [{"name":"canvas","evaluator":"eval-1"},
         {"name":"preview","evaluator":"eval-1"},
         {"name":"png_export","evaluator":"eval-0"}], "eval-1")
    assert r["agreed"]==["canvas","preview"] and not r["ok"]
    assert r["mismatched"]==[{"name":"png_export","evaluator":"eval-0"}]
    assert single_evaluator_plan([{"name":"canvas","evaluator":"e"}],"e")["ok"]

def test_svg_and_evaluator_reject_bad():
    from film_pipeline import svg_import_review_plan, single_evaluator_plan
    for fn in (lambda: svg_import_review_plan([],{"rect"}),
               lambda: svg_import_review_plan([{"id":"a","kind":"rect"},{"id":"a","kind":"path"}],{"rect","path"}),
               lambda: svg_import_review_plan([{"id":"a","kind":"rect"}],{"rect"},{"rect":"x"}),
               lambda: single_evaluator_plan([],"e"),
               lambda: single_evaluator_plan([{"name":"a","evaluator":"e"},{"name":"a","evaluator":"e"}],"e"),
               lambda: single_evaluator_plan([{"name":"a","evaluator":"e"}],"")):
        try:
            fn(); raise AssertionError("bad svg/evaluator plan")
        except ValueError: pass


def test_local_only_route_plan():
    from film_pipeline import local_only_route_plan
    r=local_only_route_plan([{"id":"render","route":"local","cost":0},
        {"id":"gen","route":"cloud","cost":0},
        {"id":"stock","route":"local","cost":2.5}])
    assert r["allowed"]==["render"] and not r["ok"]
    assert [b["id"] for b in r["blocked"]]==["gen","stock"]
    assert local_only_route_plan([{"id":"a","route":"local"}])["ok"]

def test_spend_cap_plan():
    from film_pipeline import spend_cap_plan
    r=spend_cap_plan([{"id":"a","cost":0},{"id":"b","cost":0},
                      {"id":"c","cost":1},{"id":"d","cost":0}], cap=0)
    assert r["admitted"]==["a","b"] and r["deferred"]==["c","d"]
    assert r["total"]==0 and r["remaining"]==0 and not r["ok"]
    assert spend_cap_plan([{"id":"a","cost":3},{"id":"b","cost":2}],5)["ok"]

def test_local_route_and_cap_reject_bad():
    from film_pipeline import local_only_route_plan, spend_cap_plan
    for fn in (lambda: local_only_route_plan([]),
               lambda: local_only_route_plan([{"id":"a","route":"moon"}]),
               lambda: local_only_route_plan([{"id":"a","route":"local","cost":-1}]),
               lambda: spend_cap_plan([],0),
               lambda: spend_cap_plan([{"id":"a","cost":0}],-1),
               lambda: spend_cap_plan([{"id":"a"},{"id":"a"}],0)):
        try:
            fn(); raise AssertionError("bad route/cap plan")
        except ValueError: pass


def test_page_film_plan():
    from film_pipeline import page_film_plan
    r=page_film_plan([{"id":"s1","file":"shot1.html","duration_s":2.5},
                      {"id":"s2","file":"shot2.html","duration_s":1.5}])
    assert r["ok"] and r["entry"]=="film.html" and r["total_s"]==4.0
    assert [(p["start_s"],p["end_s"]) for p in r["pages"]]==[(0.0,2.5),(2.5,4.0)]

def test_point_edit_plan():
    from film_pipeline import point_edit_plan
    els=[{"id":"title","x":0,"y":0,"scale":1,"rotation":0,"text":"old",
          "start_s":0,"end_s":3},{"id":"hero","x":5,"y":5}]
    r=point_edit_plan(els,[{"id":"title","kind":"text","text":"new"},
        {"id":"title","kind":"move","x":10,"y":20},
        {"id":"hero","kind":"rotate","rotation":370}])
    assert r["changed"]==["title","hero"]
    assert r["elements"][0]["text"]=="new" and r["elements"][0]["x"]==10
    assert r["elements"][1]["rotation"]==10.0
    assert els[0]["text"]=="old"  # authored copy untouched

def test_page_and_point_edit_reject_bad():
    from film_pipeline import page_film_plan, point_edit_plan
    for fn in (lambda: page_film_plan([]),
               lambda: page_film_plan([{"id":"a","file":"film.html","duration_s":1}]),
               lambda: page_film_plan([{"id":"a","file":"a.html","duration_s":0}]),
               lambda: page_film_plan([{"id":"a","file":"a.txt","duration_s":1}]),
               lambda: point_edit_plan([{"id":"a"}],[{"id":"b","kind":"move","x":1,"y":1}]),
               lambda: point_edit_plan([{"id":"a"}],[{"id":"a","kind":"scale","scale":0}]),
               lambda: point_edit_plan([{"id":"a"}],[{"id":"a","kind":"trim","start_s":2,"end_s":2}]),
               lambda: point_edit_plan([{"id":"a"}],[{"id":"a","kind":"regen"}])):
        try:
            fn(); raise AssertionError("bad page/point plan")
        except ValueError: pass


def test_motion_md_plan():
    from film_pipeline import motion_md_plan
    r=motion_md_plan([{"id":"s1","duration_s":2,"action":"open"},
                      {"id":"s2","duration_s":3,"transition":"fade"}],
                     brand_kit={"primary":"#7a1f2b","font":"Amiri"})
    assert r["ok"] and r["aspect"]=="9:16" and r["total_s"]==5.0
    assert r["brand_kit"]["font"]=="Amiri"
    assert [(x["start_s"],x["end_s"]) for x in r["shots"]]==[(0.0,2.0),(2.0,5.0)]

def test_revision_guard_plan():
    from film_pipeline import revision_guard_plan
    r=revision_guard_plan(7,[{"id":"a","base_revision":7},
                             {"id":"b","base_revision":5},
                             {"id":"c","base_revision":7}])
    assert r["admitted"]==["a","c"] and r["stale"]==["b"] and not r["ok"]
    assert r["next_revision"]==8
    assert revision_guard_plan(0,[{"id":"a","base_revision":0}])["ok"]

def test_motion_md_and_revision_reject_bad():
    from film_pipeline import motion_md_plan, revision_guard_plan
    for fn in (lambda: motion_md_plan([]),
               lambda: motion_md_plan([{"id":"a","duration_s":1,"transition":"fade"}]),
               lambda: motion_md_plan([{"id":"a","duration_s":0}]),
               lambda: motion_md_plan([{"id":"a","duration_s":1},{"id":"a","duration_s":1}]),
               lambda: motion_md_plan([{"id":"a","duration_s":1}],aspect="4:3"),
               lambda: motion_md_plan([{"id":"a","duration_s":1}],brand_kit={"x":""}),
               lambda: revision_guard_plan(3,[{"id":"a","base_revision":4}]),
               lambda: revision_guard_plan(3,[]),
               lambda: revision_guard_plan(-1,[{"id":"a","base_revision":0}])):
        try:
            fn(); raise AssertionError("bad motion/revision plan")
        except ValueError: pass


def test_stopmotion_capture_plan():
    from film_pipeline import stopmotion_capture_plan
    r=stopmotion_capture_plan(["capture"]*6+["undo","capture","export",
                                             "capture","capture"])
    assert r["films"]==1 and r["exported"][0]["frames"]==6
    assert r["exported"][0]["duration_s"]==0.6
    assert r["pending_frames"]==2 and r["undos"]==1
    assert r["onion_skin"]=="preview-only" and r["saved_frames_clean"]

def test_stopmotion_export_plan():
    from film_pipeline import stopmotion_export_plan
    r=stopmotion_export_plan(40)
    assert r["duration_s"]==4.0 and r["mp4"]["width"]==1280
    assert (r["gif"]["width"],r["gif"]["height"])==(640,360)
    assert stopmotion_export_plan(5,fps=5)["duration_s"]==1.0

def test_stopmotion_reject_bad():
    from film_pipeline import stopmotion_capture_plan, stopmotion_export_plan
    for fn in (lambda: stopmotion_capture_plan([]),
               lambda: stopmotion_capture_plan(["undo"]),
               lambda: stopmotion_capture_plan(["capture"]*4+["export"]),
               lambda: stopmotion_capture_plan(["snap"]),
               lambda: stopmotion_capture_plan(["capture"],fps=0),
               lambda: stopmotion_export_plan(4),
               lambda: stopmotion_export_plan(10,width=1279),
               lambda: stopmotion_export_plan(10,gif_scale=1.5)):
        try:
            fn(); raise AssertionError("bad stopmotion plan")
        except ValueError: pass


def test_style_template_plan_fills_slots():
    from film_pipeline import style_template_plan
    r=style_template_plan("paper-explainer",
        [{"id":"open","duration_s":3,"slots":["script","voiceover"]},
         {"id":"body","duration_s":7,"slots":["footage","captions"]}],
        {"script":"s.txt","voiceover":"v.wav","footage":"f.mp4",
         "captions":"c.srt"})
    assert r["ok"] and r["total_s"]==10.0
    assert [(x["start_s"],x["end_s"]) for x in r["scenes"]]==[(0.0,3.0),(3.0,10.0)]
    assert r["slots_filled"]==["captions","footage","script","voiceover"]

def test_editable_project_plan_bundle():
    from film_pipeline import editable_project_plan
    r=editable_project_plan("out/film.mp4","out/film.project",
                            ["assets/a.png","assets/b.wav"],
                            referenced=["assets/a.png"])
    assert r["editable"] and r["bundle"][0]=="out/film.mp4"
    assert r["bundle"][1]=="out/film.project" and len(r["bundle"])==4

def test_style_template_and_project_reject_bad():
    from film_pipeline import style_template_plan, editable_project_plan
    scenes=[{"id":"a","duration_s":2,"slots":["script"]}]
    for fn in (lambda: style_template_plan("",scenes,{"script":"x"}),
               lambda: style_template_plan("s",[],{}),
               lambda: style_template_plan("s",scenes,{}),
               lambda: style_template_plan("s",scenes,{"script":"x","music":"m"}),
               lambda: style_template_plan("s",scenes*2,{"script":"x"}),
               lambda: editable_project_plan("f.mov","f.project",[]),
               lambda: editable_project_plan("f.mp4","f.mp4",[]),
               lambda: editable_project_plan("f.mp4","f.project",["a.png","a.png"]),
               lambda: editable_project_plan("f.mp4","f.project",["a.png"],
                                             referenced=["b.png"])):
        try:
            fn(); raise AssertionError("bad template/project plan")
        except ValueError: pass



def test_canvas_workflow_plan_order():
    from film_pipeline import canvas_workflow_plan
    nodes=[{"id":"script","kind":"script"},{"id":"girl","kind":"character"},
           {"id":"board","kind":"storyboard"},{"id":"render","kind":"task"}]
    r=canvas_workflow_plan(nodes,[("script","board"),("girl","board"),
                                  ("board","render")])
    assert r["order"]==["script","girl","board","render"]
    assert r["counts"]=={"script":1,"character":1,"storyboard":1,"task":1}
    assert r["local_only"]

def test_canvas_summary_plan_ready_blocked():
    from film_pipeline import canvas_summary_plan
    nodes=[{"id":"script","kind":"script"},{"id":"board","kind":"storyboard"},
           {"id":"render","kind":"task"}]
    r=canvas_summary_plan(nodes,[("script","board"),("board","render")],
                          done=["script"])
    assert r["read_only"] and r["ready"]==["board"]
    assert r["blocked"]=={"render":["board"]} and not r["complete"]

def test_canvas_workflow_plans_reject_bad():
    from film_pipeline import canvas_workflow_plan, canvas_summary_plan
    nodes=[{"id":"a","kind":"script"},{"id":"b","kind":"task"}]
    for fn in (lambda: canvas_workflow_plan([],[]),
               lambda: canvas_workflow_plan(nodes*2,[]),
               lambda: canvas_workflow_plan([{"id":"a","kind":"generate"}],[]),
               lambda: canvas_workflow_plan(nodes,[("a","z")]),
               lambda: canvas_workflow_plan(nodes,[("a","a")]),
               lambda: canvas_workflow_plan(nodes,[("a","b"),("b","a")]),
               lambda: canvas_summary_plan(nodes,[],done=["z"]),
               lambda: canvas_summary_plan(nodes,[],done=["a","a"])):
        try:
            fn(); raise AssertionError("bad canvas plan")
        except ValueError: pass


def test_typed_port_plan_order():
    from film_pipeline import typed_port_plan
    nodes=[{"id":"draw","inputs":{},"outputs":{"img":"image"}},
           {"id":"voice","inputs":{},"outputs":{"snd":"audio"}},
           {"id":"cut","inputs":{"img":"image","snd":"audio","note":"text?"},
            "outputs":{"film":"video"}}]
    r=typed_port_plan(nodes,[("draw","img","cut","img"),("voice","snd","cut","snd")])
    assert r["order"]==["draw","voice","cut"]
    assert r["optional_unwired"]==["cut.note"]
    assert r["live_outputs"]["cut"]==["film"] and r["local_only"]

def test_bound_clip_regen_plan_selective():
    from film_pipeline import bound_clip_regen_plan
    clips=[{"id":"c1","workflow":"wf-a","params":["seed","palette"]},
           {"id":"c2","workflow":"wf-a","params":["palette"]},
           {"id":"c3","workflow":"wf-b","params":["seed"]}]
    r=bound_clip_regen_plan(clips,{"wf-a":["seed"]})
    assert [x["id"] for x in r["regenerate"]]==["c1"]
    assert r["keep"]==["c2","c3"] and r["keep_count"]==2

def test_typed_port_and_regen_reject_bad():
    from film_pipeline import typed_port_plan, bound_clip_regen_plan
    nodes=[{"id":"a","inputs":{},"outputs":{"img":"image"}},
           {"id":"b","inputs":{"snd":"audio"},"outputs":{}}]
    clips=[{"id":"c1","workflow":"wf","params":["seed"]}]
    for fn in (lambda: typed_port_plan([],[]),
               lambda: typed_port_plan(nodes,[("a","img","b","snd")]),
               lambda: typed_port_plan(nodes,[]),
               lambda: typed_port_plan(nodes,[("a","img","a","snd")]),
               lambda: typed_port_plan([{"id":"a","inputs":{},"outputs":{"x":"smell"}}],[]),
               lambda: bound_clip_regen_plan([],{}),
               lambda: bound_clip_regen_plan(clips*2,{}),
               lambda: bound_clip_regen_plan(clips,{"nope":["seed"]})):
        try:
            fn(); raise AssertionError("bad port/regen plan")
        except ValueError: pass


def test_line_shot_plan_counts():
    from film_pipeline import line_shot_plan
    r=line_shot_plan([{"id":"l1","words":6,"shots":[{"id":"s1","seconds":2.0},{"id":"s2","seconds":1.0}]},
                      {"id":"l2","words":4,"shots":[{"id":"s3","seconds":2.0}]}])
    assert r["line_count"]==2 and r["shot_count"]==3
    assert r["total_seconds"]==5.0 and r["lines"][0]["words_per_second"]==2.0

def test_safe_area_grip_plan_ok():
    from film_pipeline import safe_area_grip_plan
    els=[{"id":"h1","kind":"head","x":0.5,"y":0.3},
         {"id":"hand1","kind":"hand","x":0.6,"y":0.6},
         {"id":"cup","kind":"prop","x":0.61,"y":0.6}]
    r=safe_area_grip_plan(els,[("hand1","cup",40)],1080,1920)
    assert r["elements"]==3 and r["grips"][0]["distance_px"]==10.8

def test_line_shot_and_grip_reject_bad():
    from film_pipeline import line_shot_plan, safe_area_grip_plan
    els=[{"id":"hand1","kind":"hand","x":0.6,"y":0.6},
         {"id":"cup","kind":"prop","x":0.9,"y":0.6}]
    for fn in (lambda: line_shot_plan([]),
               lambda: line_shot_plan([{"id":"l1","words":3,"shots":[]}]),
               lambda: line_shot_plan([{"id":"l1","words":0,"shots":[{"id":"s1","seconds":1}]}]),
               lambda: line_shot_plan([{"id":"l1","words":3,"shots":[{"id":"s1","seconds":0}]}]),
               lambda: safe_area_grip_plan([{"id":"h","kind":"head","x":0.01,"y":0.5}],[],1080,1920),
               lambda: safe_area_grip_plan(els,[("hand1","cup",40)],1080,1920),
               lambda: safe_area_grip_plan(els,[("cup","hand1",9999)],1080,1920)):
        try:
            fn(); raise AssertionError("bad line/grip plan")
        except ValueError: pass



def test_voice_first_scene_plan_cuts():
    from film_pipeline import voice_first_scene_plan
    lines=[{"id":f"l{i}","seconds":3.5,"approved":True,"voiced":True} for i in range(6)]
    r=voice_first_scene_plan(lines)
    assert r["scene_count"]==6 and r["total_seconds"]==21.0 and r["voice_first"]
    assert r["scenes"][1]["start"]==3.5 and all(x["cut"]=="hard" for x in r["scenes"])

def test_paper_scrap_caption_plan_window():
    from film_pipeline import paper_scrap_caption_plan
    words=[{"text":w,"at":i*0.4} for i,w in enumerate("one scrap per word lands here now".split())]
    r=paper_scrap_caption_plan(words, max_visible=3)
    assert r["scrap_count"]==7
    assert r["scraps"][-1]["visible"]==["lands","here","now"]
    assert r["scraps"][2]["visible"]==["one","scrap","per"]

def test_voice_first_and_scrap_reject_bad():
    from film_pipeline import voice_first_scene_plan, paper_scrap_caption_plan
    good=[{"id":f"l{i}","seconds":3.5,"approved":True,"voiced":True} for i in range(6)]
    for fn in (lambda: voice_first_scene_plan([]),
               lambda: voice_first_scene_plan(good[:2]),
               lambda: voice_first_scene_plan([dict(good[0],voiced=False)]+good[1:]),
               lambda: voice_first_scene_plan([dict(good[0],seconds=0)]+good[1:]),
               lambda: paper_scrap_caption_plan([]),
               lambda: paper_scrap_caption_plan([{"text":"a","at":1},{"text":"b","at":1}]),
               lambda: paper_scrap_caption_plan([{"text":"","at":0}]),
               lambda: paper_scrap_caption_plan([{"text":"a","at":0}],max_visible=0)):
        try:
            fn(); raise AssertionError("bad voice/scrap plan")
        except ValueError: pass


def test_toon_shot_plan_sheet():
    from film_pipeline import toon_shot_plan
    base={"world":"town","subject_action":"runs","camera_move":"track",
          "layouts":["vertical","wide"],"tone_bands":["shadow","mid","lit"],
          "ink_outline":True}
    r=toon_shot_plan([dict(base,id="s1",seconds=2.0,spoken_number_or_name=True,callout="1925"),
                      dict(base,id="s2",seconds=3.0)])
    assert r["shot_count"]==2 and r["total_seconds"]==5.0
    assert r["still_sheet"]==[1.0,3.5]

def test_double_render_check_plan_mismatch():
    from film_pipeline import double_render_check_plan
    a=[{"id":"f1","hash":"aa"},{"id":"f2","hash":"bb"}]
    assert double_render_check_plan(a,list(a))["deterministic"]
    r=double_render_check_plan(a,[{"id":"f1","hash":"aa"},{"id":"f2","hash":"zz"}])
    assert not r["ok"] and r["mismatched"]==["f2"]

def test_toon_and_double_render_reject_bad():
    from film_pipeline import toon_shot_plan, double_render_check_plan
    base={"id":"s1","seconds":2.0,"world":"town","subject_action":"runs",
          "camera_move":"track","layouts":["vertical","wide"],
          "tone_bands":["shadow","mid","lit"],"ink_outline":True}
    for fn in (lambda: toon_shot_plan([]),
               lambda: toon_shot_plan([dict(base,camera_move="static")]),
               lambda: toon_shot_plan([dict(base,layouts=["wide"])]),
               lambda: toon_shot_plan([dict(base,spoken_number_or_name=True)]),
               lambda: toon_shot_plan([dict(base,tone_bands=["mid","lit"])]),
               lambda: toon_shot_plan([dict(base,ink_outline=False)]),
               lambda: double_render_check_plan([],[]),
               lambda: double_render_check_plan([{"id":"f1","hash":"a"}],[{"id":"f2","hash":"a"}]),
               lambda: double_render_check_plan([{"id":"f1","hash":""}],[{"id":"f1","hash":"a"}])):
        try:
            fn(); raise AssertionError("bad toon/double-render plan")
        except ValueError: pass



def test_spec_shot_plan_timeline():
    from film_pipeline import spec_shot_plan
    base={"background":"sky","hero":"box","lights":["key","rim","fill"],
          "hero_move":"float","camera_move":"push","layouts":["vertical","wide"],
          "key_words":["million"],"ui":[{"id":"win","at_word":"million"}]}
    r=spec_shot_plan([dict(base,id="s1",line="a million ticks",seconds=2.0),
                      dict(base,id="s2",line="million again here",seconds=3.0)],
                     claims=[{"text":"c","sources":["a","b"]}])
    assert r["shot_count"]==2 and r["total_seconds"]==5.0 and r["claim_count"]==1

def test_pixel_crisp_plan_overlap_and_group():
    from film_pipeline import pixel_crisp_plan
    els=[{"id":"bg","x":0,"y":0,"w":1080,"h":1920,"pixel_background":True,"source_w":270,"source_h":480},
         {"id":"a","x":10,"y":10,"w":200,"h":80,"text":"4 KB","font_size":16,"group":"vs"},
         {"id":"b","x":150,"y":10,"w":200,"h":80,"group":"vs"}]
    # bg overlaps UI by design layering -> reported; grouped pair exempt
    r=pixel_crisp_plan(els)
    assert r["unit_px"]==10.8 and ["a","b"] not in r["overlaps"]
    r2=pixel_crisp_plan(els[1:])
    assert r2["ok"] and r2["overlaps"]==[]

def test_spec_and_pixel_crisp_reject_bad():
    from film_pipeline import spec_shot_plan, pixel_crisp_plan
    base={"id":"s1","line":"a million ticks","seconds":2.0,"background":"sky","hero":"box",
          "lights":["key","rim","fill"],"hero_move":"float","camera_move":"push",
          "layouts":["vertical","wide"],"key_words":["million"],
          "ui":[{"id":"win","at_word":"million"}]}
    for fn in (lambda: spec_shot_plan([]),
               lambda: spec_shot_plan([dict(base,lights=["key"])]),
               lambda: spec_shot_plan([dict(base,camera_move="locked")]),
               lambda: spec_shot_plan([dict(base,ui=[{"id":"w","at_word":"absent"}])]),
               lambda: spec_shot_plan([base],claims=[{"text":"c","sources":["only"]}]),
               lambda: pixel_crisp_plan([]),
               lambda: pixel_crisp_plan([{"id":"a","x":0,"y":0,"w":100,"h":100,"font_size":12}]),
               lambda: pixel_crisp_plan([{"id":"a","x":0,"y":0,"w":100,"h":100,"pixel_background":True,"source_w":30,"source_h":25}]),
               lambda: pixel_crisp_plan([{"id":"a","x":1000,"y":0,"w":200,"h":100}])):
        try:
            fn(); raise AssertionError("bad spec/pixel plan")
        except ValueError: pass



def test_bench_shot_plan_split_on_word():
    from film_pipeline import bench_shot_plan
    base={"set":"bench","subject":"phone","camera_move":"rise",
          "layouts":["vertical","wide"]}
    r=bench_shot_plan([dict(base,id="l1",text="four satellites fix it",seconds=4.0,
                            glow_at_word="satellites",spoken_number_or_name=True,label="4"),
                       dict(base,id="l2",text="signals bounce here",seconds=2.0,
                            glow_at_word="bounce")],
                      splits=[{"line_id":"l1","at_word":"fix","id":"l1b","at":2.5}])
    assert r["line_count"]==2 and r["shot_count"]==3 and r["total_seconds"]==6.0
    assert [(x["id"],x["start"],x["end"]) for x in r["shots"]]==[("l1",0.0,2.5),("l1b",2.5,4.0),("l2",4.0,6.0)]

def test_glow_bloom_plan_rules():
    from film_pipeline import glow_bloom_plan
    els=[{"id":"ring","glow":True,"brightness":1.8,"depth":1.0},
         {"id":"mat","brightness":0.9,"depth":3.0},
         {"id":"stars","follows_camera":True,"update":"late"},
         {"id":"tag1","tag":True,"x":100,"y":200}]
    r=glow_bloom_plan(els)
    assert r["glowing"]==["ring"] and r["depth_spread"]==2.0

def test_bench_and_glow_reject_bad():
    from film_pipeline import bench_shot_plan, glow_bloom_plan
    base={"id":"l1","text":"four satellites","seconds":2.0,"set":"bench","subject":"phone",
          "glow_at_word":"satellites","camera_move":"rise","layouts":["vertical","wide"]}
    for fn in (lambda: bench_shot_plan([]),
               lambda: bench_shot_plan([dict(base,glow_at_word="absent")]),
               lambda: bench_shot_plan([dict(base,camera_move="static")]),
               lambda: bench_shot_plan([dict(base,spoken_number_or_name=True)]),
               lambda: bench_shot_plan([base],splits=[{"line_id":"l1","at_word":"four","id":"x","at":9}]),
               lambda: glow_bloom_plan([]),
               lambda: glow_bloom_plan([{"id":"a","glow":True,"brightness":1.0}]),
               lambda: glow_bloom_plan([{"id":"a","brightness":1.5}]),
               lambda: glow_bloom_plan([{"id":"a","shared_material":True}]),
               lambda: glow_bloom_plan([{"id":"a","follows_camera":True,"update":"early"}]),
               lambda: glow_bloom_plan([{"id":"a","tag":True,"x":1070,"y":10}]),
               lambda: glow_bloom_plan([{"id":"a","depth":1},{"id":"b","depth":1}])):
        try:
            fn(); raise AssertionError("bad bench/glow plan")
        except ValueError: pass




def test_board_beat_plan_voice_drives_clock():
    from film_pipeline import board_beat_plan
    r=board_beat_plan([
        {"id":"b1","say":"what is an agent","measured_seconds":2.0,
         "draw":[{"id":"title","from":0,"to":1}]},
        {"id":"b2","say":"it thinks then acts now","measured_seconds":4.0,
         "theme":"whiteboard","mode":"ui",
         "draw":[{"id":"oval","from":0,"to":0.4},{"id":"label","from":0.4,"to":1}]}],
        target_seconds=5.0)
    assert r["total_seconds"]==6.0 and r["word_count"]==9
    assert r["estimated_seconds"]==round(9/3+2*0.15+1.3,3)
    assert r["beats"][1]["segments"][0]=={"id":"oval","start":2.0,"end":3.6}
    assert r["contact_sheet"][-1]=={"id":"b2","at":6.0}

def test_board_variant_plan_one_voice_take():
    from film_pipeline import board_variant_plan
    r=board_variant_plan(["what is an agent","it thinks then acts"],
        [{"theme":"dark","aspect":"vertical"},{"theme":"light","aspect":"landscape"},
         {"theme":"dark","aspect":"landscape"},{"theme":"light","aspect":"vertical"}])
    assert r["variant_count"]==4 and r["voice_takes"]==1 and len(r["voice_cache_key"])==16
    r2=board_variant_plan(["what is an agent","it thinks then acts"],
        [{"theme":"dark","aspect":"vertical"}])
    assert r2["voice_cache_key"]==r["voice_cache_key"]

def test_board_plans_reject_bad():
    from film_pipeline import board_beat_plan, board_variant_plan
    base={"id":"b1","say":"hello world","measured_seconds":1.0,
          "draw":[{"id":"d","from":0,"to":1}]}
    for fn in (lambda: board_beat_plan([]),
               lambda: board_beat_plan([dict(base,measured_seconds=None)]),
               lambda: board_beat_plan([dict(base,mode="paid")]),
               lambda: board_beat_plan([dict(base,draw=[{"id":"d","from":0,"to":0.5}])]),
               lambda: board_beat_plan([dict(base,draw=[{"id":"d","from":0,"to":0.6},
                                                         {"id":"e","from":0.5,"to":1}])]),
               lambda: board_variant_plan(["look at the blackboard"],
                                           [{"theme":"dark","aspect":"vertical"}]),
               lambda: board_variant_plan(["hello"],[{"theme":"dark","aspect":"vertical"}],
                                           voice="paid"),
               lambda: board_variant_plan(["hello"],[{"theme":"dark","aspect":"vertical"},
                                                      {"theme":"dark","aspect":"vertical"}])):
        try:
            fn(); raise AssertionError("bad board plan")
        except ValueError: pass


def test_newsreel_plan_one_shot_per_line():
    from film_pipeline import newsreel_plan
    r=newsreel_plan([
        {"id":"title","text":"the flying machine","seconds":2.0,"kind":"title",
         "layouts":["vertical","wide"]},
        {"id":"grant","text":"a $50,000 grant fell short","spoken_text":"a fifty thousand dollar grant fell short",
         "seconds":4.0,"kind":"set","layouts":["vertical","landscape"],"claim":True,
         "sources":["museum","archive"]}],
        splits=[{"line_id":"grant","at_word":"fell","id":"grant_c","at":4.5}])
    assert r["line_count"]==2 and r["shot_count"]==3 and r["total_seconds"]==6.0
    assert r["announcer_band_hz"]==[150,7000] and r["projector_flutter_hz"]==24
    assert all(s["splice_frame"] for s in r["shots"]) and r["iris_open"] and r["iris_close"]

def test_film_stock_plan_stocks_and_overrides():
    from film_pipeline import film_stock_plan
    r=film_stock_plan("nitrate",overrides={"map":{"grain":0.4}})
    assert r["params"]["flicker"]>film_stock_plan("silver")["params"]["flicker"]
    assert film_stock_plan("clean")["params"]["grain"]<film_stock_plan("silver")["params"]["grain"]
    assert r["shot_overrides"]=={"map":{"grain":0.4}} and r["seeded_by_frame"]

def test_newsreel_and_stock_reject_bad():
    from film_pipeline import newsreel_plan, film_stock_plan
    base={"id":"l1","text":"hello world","seconds":2.0,"layouts":["vertical","wide"]}
    for fn in (lambda: newsreel_plan([]),
               lambda: newsreel_plan([base],music_db_below_voice=16),
               lambda: newsreel_plan([dict(base,text="in 1903 it flew")]),
               lambda: newsreel_plan([dict(base,claim=True,sources=["only"])]),
               lambda: newsreel_plan([dict(base,archive_footage=True)]),
               lambda: newsreel_plan([base],splits=[{"line_id":"l1","at_word":"absent","id":"x","at":1.0}]),
               lambda: film_stock_plan("kodachrome"),
               lambda: film_stock_plan(seeded_by_frame=False),
               lambda: film_stock_plan(subtitles_after_shader=False),
               lambda: film_stock_plan(max_sounds_per_point=3),
               lambda: film_stock_plan(overrides={"s":{"grain":2}}),
               lambda: film_stock_plan(overrides={"s":{"sparkle":0.5}})):
        try:
            fn(); raise AssertionError("bad newsreel/stock plan")
        except ValueError: pass


def test_paragraph_shot_plan_paragraph_is_shot():
    from film_pipeline import paragraph_shot_plan
    r=paragraph_shot_plan([
        {"id":"p1","sentences":[{"text":"agents plan","speech_frames":90},
                                {"text":"then act 42 times","speech_frames":80,
                                 "numbers":[{"value":42,"source_url":"https://example.org/a"}]}]},
        {"id":"p2","sentences":[{"text":"short","speech_frames":40}]}])
    assert r["shot_count"]==2 and r["shots"][0]["sentence_start_frames"]==[0,110]
    assert r["shots"][0]["duration_frames"]==226 and r["shots"][1]["start_frame"]==256
    assert r["needs_merge"]==["p2"] and r["total_frames"]==332
    assert r["film_to_speech_ratio"]>1 and r["narration_locked"]

def test_static_frame_budget_final_cut_decides():
    from film_pipeline import static_frame_budget_plan
    r=static_frame_budget_plan([
        {"id":"s1","frames":100,"group_static_frames":30,"final_static_frames":55,
         "small_area_motion_frames":10},
        {"id":"s2","frames":100,"group_static_frames":10,"final_static_frames":10}])
    assert r["group_over"]==[] and r["final_over"]==["s1"] and not r["ok"]
    assert r["group_pass_is_not_verdict"] and r["shots"][0]["small_area_motion_frames"]==10
    ok=static_frame_budget_plan([{"id":"s","frames":50,"group_static_frames":20,
                                  "final_static_frames":20}])
    assert ok["ok"]

def test_paragraph_and_static_reject_bad():
    from film_pipeline import paragraph_shot_plan, static_frame_budget_plan
    base=[{"id":"p1","sentences":[{"text":"hello","speech_frames":90}]}]
    for fn in (lambda: paragraph_shot_plan([]),
               lambda: paragraph_shot_plan(base,narration_locked=False),
               lambda: paragraph_shot_plan(base,hold_frames=10),
               lambda: paragraph_shot_plan([{"id":"p","sentences":[
                   {"text":"42 things","speech_frames":90,
                    "numbers":[{"value":42}]}]}]),
               lambda: paragraph_shot_plan([{"id":"p","sentences":[
                   {"text":"hi","speech_frames":0}]}]),
               lambda: static_frame_budget_plan([]),
               lambda: static_frame_budget_plan([{"id":"s","frames":10,
                   "final_static_frames":11}]),
               lambda: static_frame_budget_plan([{"id":"s","frames":10}],
                   max_static_ratio=1)):
        try:
            fn(); raise AssertionError("bad paragraph/static plan")
        except ValueError: pass


def test_word_cue_scene_plan_appears_on_word():
    from film_pipeline import word_cue_scene_plan
    r=word_cue_scene_plan(
        [{"text":"the","start":0.0,"end":0.3},
         {"text":"pen","start":0.3,"end":0.7},
         {"text":"draws","start":0.7,"end":1.2}],
        [{"id":"pen","kind":"drawing","word_index":1,"cue_word":"Pen"},
         {"id":"line","kind":"chart","word_index":2,"cue_word":"draws"}],
        look="chalk")
    assert r["cue_count"]==2 and r["cues"][0]["appear_at"]==0.3
    assert r["cues"][0]["camera"]=="push-in" and r["camera_pull_back_at_end"]
    assert r["narration_seconds"]==1.2 and not r["paid_routes"]

def test_agent_self_check_plan_gates_delivery():
    from film_pipeline import agent_self_check_plan
    bad=agent_self_check_plan(["s1","s2"],["s1"],
        [{"scene_id":"s2","kind":"overlap","element":"title"}],
        [{"word":"qalam"}],["s1","s2"])
    assert not bad["ok"] and bad["verdict"]=="fix-first"
    assert bad["missing_stills"]==["s2"] and bad["unresolved_speech"]==["qalam"]
    ok=agent_self_check_plan(["s1"],["s1"],
        [{"scene_id":"s1","kind":"clipped","element":"x","resolved":True}],
        [{"word":"qalam","resolved":True}],["s1"])
    assert ok["ok"] and ok["verdict"]=="pass" and not ok["watched_by_maker"]

def test_word_cue_and_self_check_reject_bad():
    from film_pipeline import word_cue_scene_plan, agent_self_check_plan
    words=[{"text":"hello","start":0.0,"end":0.5}]
    el=[{"id":"a","kind":"drawing","word_index":0,"cue_word":"hello"}]
    for fn in (lambda: word_cue_scene_plan([],el),
               lambda: word_cue_scene_plan(words,[]),
               lambda: word_cue_scene_plan(words,el,look="neon"),
               lambda: word_cue_scene_plan(words,[dict(el[0],cue_word="bye")]),
               lambda: word_cue_scene_plan(words,[dict(el[0],word_index=9)]),
               lambda: word_cue_scene_plan(
                   [{"text":"a","start":1.0,"end":0.5}],el),
               lambda: agent_self_check_plan([],[],[],[],[]),
               lambda: agent_self_check_plan(["s"],["nope"],[],[],["s"]),
               lambda: agent_self_check_plan(["s"],["s"],
                   [{"scene_id":"s","kind":"blur"}],[],["s"]),
               lambda: agent_self_check_plan(["s"],["s"],[],[{}],["s"])):
        try:
            fn(); raise AssertionError("bad word-cue/self-check plan")
        except ValueError: pass


def test_approval_gate_plan_two_human_checks():
    from film_pipeline import approval_gate_plan
    ok=approval_gate_plan(
        [{"name":"script","decision":"approved","approver":"owner","approved_hash":"h1"},
         {"name":"scenes","decision":"approved","approver":"owner","approved_hash":"h1"}],"h1")
    assert ok["render_allowed"] and ok["verdict"]=="render"
    stale=approval_gate_plan(
        [{"name":"script","decision":"approved","approver":"owner","approved_hash":"old"},
         {"name":"scenes","decision":"pending"}],"h1")
    assert not stale["render_allowed"] and stale["stale"]==["script"]
    assert stale["pending"]==["scenes"] and stale["verdict"]=="wait"
    no=approval_gate_plan(
        [{"name":"script","decision":"rejected"},
         {"name":"scenes","decision":"pending"}],"h1")
    assert no["verdict"]=="stop" and no["rejected"]==["script"]

def test_container_render_plan_pinned_offline():
    from film_pipeline import container_render_plan
    d="sha256:"+"a"*64
    r=container_render_plan("pen/render",d,2.1,"/work/in","/work/out")
    assert r["image"]=="pen/render@"+d and r["network"]=="none"
    assert r["width"]==1080 and r["height"]==1920 and r["input_read_only"]
    assert "/work/in:/in:ro" in r["command"] and not r["paid_routes"]

def test_approval_and_container_reject_bad():
    from film_pipeline import approval_gate_plan, container_render_plan
    d="sha256:"+"a"*64
    for fn in (lambda: approval_gate_plan([{"name":"a","decision":"pending"}],"h"),
               lambda: approval_gate_plan(
                   [{"name":"a","decision":"approved","approved_hash":"h"},
                    {"name":"b","decision":"pending"}],"h"),
               lambda: approval_gate_plan(
                   [{"name":"a","decision":"maybe"},
                    {"name":"b","decision":"pending"}],"h"),
               lambda: container_render_plan("pen/render:latest",d,2.1,"/i","/o"),
               lambda: container_render_plan("pen/render","latest",2.1,"/i","/o"),
               lambda: container_render_plan("pen/render",d,9.9,"/i","/o"),
               lambda: container_render_plan("pen/render",d,2.1,"/i","/i"),
               lambda: container_render_plan("pen/render",d,2.1,"/i","/o",network="host"),
               lambda: container_render_plan("pen/render",d,2.1,"rel","/o")):
        try:
            fn(); raise AssertionError("bad approval/container plan")
        except ValueError: pass


def test_vector_scene_record_plan_tiles_timeline():
    from film_pipeline import vector_scene_record_plan
    r=vector_scene_record_plan([
        {"id":"hook","seconds":2.0,"elements":[{"kind":"text"},{"kind":"path"}]},
        {"id":"demo","seconds":3.5,"elements":[{"kind":"chart"}]}])
    assert r["total_seconds"]==5.5 and r["total_frames"]==165
    assert r["scenes"][1]["start_s"]==2.0 and r["vector_only"]
    assert not r["paid_routes"]

def test_free_tts_voice_plan_account_free():
    from film_pipeline import free_tts_voice_plan
    r=free_tts_voice_plan(["one two three four five","six seven"],"ar-EG-voice")
    assert r["lines"][0]["seconds"]==2.0 and r["lines"][1]["start_s"]==2.0
    assert r["total_seconds"]==2.8 and not r["account_required"]
    assert not r["api_key_required"] and not r["paid_routes"]

def test_vector_and_tts_reject_bad():
    from film_pipeline import vector_scene_record_plan, free_tts_voice_plan
    for fn in (lambda: vector_scene_record_plan([]),
               lambda: vector_scene_record_plan([{"id":"a","seconds":1,"elements":[{"kind":"photo"}]}]),
               lambda: vector_scene_record_plan([{"id":"a","seconds":0,"elements":[{"kind":"text"}]}]),
               lambda: vector_scene_record_plan([{"id":"a","seconds":1,"elements":[{"kind":"text"}]},{"id":"a","seconds":1,"elements":[{"kind":"text"}]}]),
               lambda: vector_scene_record_plan([{"id":"a","seconds":1,"elements":[{"kind":"text"}]}],width=1081),
               lambda: free_tts_voice_plan(["hi"],"v",provider="paid-api"),
               lambda: free_tts_voice_plan([""],"v"),
               lambda: free_tts_voice_plan(["hi"],"")):
        try:
            fn(); raise AssertionError("bad vector/tts plan")
        except ValueError: pass


def test_source_to_video_plan_keeps_provenance():
    from film_pipeline import source_to_video_plan
    r=source_to_video_plan("github_repo","owner/repo",[
        {"id":"intro","seconds":2.0,"basis":"repo description"},
        {"id":"tour","seconds":4.0,"basis":"README structure"}],
        template_id="repo-tour")
    assert r["total_seconds"]==6.0 and r["frames"][1]["start_s"]==2.0
    assert r["provenance_kept"] and not r["paid_routes"]

def test_pluggable_render_engine_plan_no_fee():
    from film_pipeline import pluggable_render_engine_plan
    r=pluggable_render_engine_plan("chromium-record",soundtrack="local-generated")
    assert r["output"]=="mp4" and r["per_render_fee"]==0
    assert r["local_only"] and not r["paid_routes"]

def test_source_and_engine_reject_bad():
    from film_pipeline import source_to_video_plan, pluggable_render_engine_plan
    f=[{"id":"a","seconds":1,"basis":"x"}]
    for fn in (lambda: source_to_video_plan("article_url","not-a-url",f),
               lambda: source_to_video_plan("github_repo","https://x/y",f),
               lambda: source_to_video_plan("prompt","hi",[]),
               lambda: source_to_video_plan("prompt","hi",[{"id":"a","seconds":1}]),
               lambda: source_to_video_plan("prompt","",f),
               lambda: pluggable_render_engine_plan("cloud-render"),
               lambda: pluggable_render_engine_plan("ffmpeg-frames",width=1081),
               lambda: pluggable_render_engine_plan("ffmpeg-frames",fps=12),
               lambda: pluggable_render_engine_plan("ffmpeg-frames",soundtrack="paid-api")):
        try:
            fn(); raise AssertionError("bad source/engine plan")
        except ValueError: pass


def test_word_timeline_spine_plan_drives_all():
    from film_pipeline import word_timeline_spine_plan
    r=word_timeline_spine_plan([
        {"scene":"s1","say":"hello pen","start":0,"end":1.0,"mouth":"open",
         "words":[{"w":"hello","start":0,"end":0.5},{"w":"pen","start":0.5,"end":1.0}]},
        {"scene":"s2","say":"draws film","start":1.0,"end":2.0,"mouth":"wide",
         "words":[{"w":"draws","start":1.0,"end":1.5},{"w":"film","start":1.5,"end":2.0}]}])
    assert r["total_seconds"]==2.0 and r["voice_swap_realigns"]
    assert "mouth_shapes" in r["drives"] and not r["paid_routes"]

def test_quality_rubric_plan_gates_delivery():
    from film_pipeline import quality_rubric_plan
    good={"fact_checked":5,"captions_synced":5,"visuals":4,"mix":4,"platform_copy":4}
    assert quality_rubric_plan(good)["verdict"]=="deliver"
    weak=dict(good, mix=2)
    r=quality_rubric_plan(weak)
    assert r["verdict"]=="fix-first" and r["weakest"]=="mix"
    assert quality_rubric_plan(good,loudness_lufs=-20)["verdict"]=="fix-first"

def test_spine_and_rubric_reject_bad():
    from film_pipeline import word_timeline_spine_plan, quality_rubric_plan
    base={"scene":"s1","say":"hello pen","start":0,"end":1.0,"mouth":"open",
          "words":[{"w":"hello","start":0,"end":0.5},{"w":"pen","start":0.5,"end":1.0}]}
    good={"fact_checked":5,"captions_synced":5,"visuals":4,"mix":4,"platform_copy":4}
    for fn in (lambda: word_timeline_spine_plan([]),
               lambda: word_timeline_spine_plan([dict(base,say="other words")]),
               lambda: word_timeline_spine_plan([dict(base,mouth="")]),
               lambda: word_timeline_spine_plan([base,dict(base,scene="s2",start=2.0,end=3.0)]),
               lambda: quality_rubric_plan({"fact_checked":5}),
               lambda: quality_rubric_plan(dict(good,extra=5)),
               lambda: quality_rubric_plan(dict(good,mix=9))):
        try:
            fn(); raise AssertionError("bad spine/rubric plan")
        except ValueError: pass


def _word_timeline_spine():
    """A two-scene spine shared by the word-timeline reel tests."""
    from film_pipeline import word_timeline_spine_plan

    return word_timeline_spine_plan([
        {"scene": "s1", "say": "hello pen", "start": 0, "end": 1.0,
         "mouth": "open",
         "words": [{"w": "hello", "start": 0, "end": 0.5},
                   {"w": "pen", "start": 0.5, "end": 1.0}]},
        {"scene": "s2", "say": "draws film", "start": 1.0, "end": 2.0,
         "mouth": "wide",
         "words": [{"w": "draws", "start": 1.0, "end": 1.5},
                   {"w": "film", "start": 1.5, "end": 2.0}]}])


def test_word_timeline_reel_renders_and_hashes():
    """A word-timeline spine renders to a verified 9:16 MP4.

    The frame hash is stable at one instant and changes with the
    sounding word and the scene, and the render report carries a
    64-hex sha256, the word and scene counts and the determinism
    proof; verify_delivery confirms the exact duration, size and
    clean decode.
    """
    import os
    import tempfile

    from film_pipeline import (render_word_timeline_reel,
                               verify_delivery,
                               word_timeline_frame_hash,
                               word_timeline_reel_plan)

    plan = word_timeline_reel_plan(
        _word_timeline_spine(),
        cues=[{"scene": "s1", "word_index": 1, "label": "pen cue"}])
    assert plan["ok"], plan["errors"]
    assert plan["word_count"] == 4 and plan["scene_count"] == 2
    assert word_timeline_frame_hash(plan, 0.75) \
        == word_timeline_frame_hash(plan, 0.75)
    assert word_timeline_frame_hash(plan, 0.75) \
        != word_timeline_frame_hash(plan, 1.25)
    assert word_timeline_frame_hash(plan, 0.25) \
        != word_timeline_frame_hash(plan, 0.75)
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "word_timeline")
        rep = render_word_timeline_reel(plan, out_dir)
        assert rep["ok"] and rep["frames"] == 48, rep
        assert rep["duration"] == 2.0 and rep["fps"] == 24
        assert rep["width"] == 540 and rep["height"] == 960
        assert rep["deterministic"] is True
        assert rep["cues"] == 1 and rep["word_count"] == 4
        assert len(rep["sha256"]) == 64
        assert os.path.getsize(rep["out_mp4"]) > 1000
        check = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 2.0, "width": 540, "height": 960,
             "fps": 24, "expect_audio": False})
        assert check["ok"], check


def test_word_timeline_reel_refuses_tampered_plan():
    """A render refuses a spine, word list or cue edited after planning.

    The plan is recomputed from its own inputs before any frame
    is encoded, so editing one word timing, one flat word entry
    or one cue label after planning is caught and refused.
    """
    import copy

    from film_pipeline import (render_word_timeline_reel,
                               word_timeline_reel_plan)

    plan = word_timeline_reel_plan(
        _word_timeline_spine(),
        cues=[{"scene": "s1", "word_index": 1, "label": "pen cue"}])
    assert plan["ok"], plan["errors"]
    tampered_word = copy.deepcopy(plan)
    tampered_word["words"][0]["end"] = 0.6
    try:
        render_word_timeline_reel(tampered_word, "/tmp/nope-wt")
        raise AssertionError("tampered flat word rendered")
    except ValueError:
        pass
    tampered_cue = copy.deepcopy(plan)
    tampered_cue["cues"][0]["label"] = "other cue"
    try:
        render_word_timeline_reel(tampered_cue, "/tmp/nope-wt")
        raise AssertionError("tampered cue rendered")
    except ValueError:
        pass
    tampered_scene = copy.deepcopy(plan)
    tampered_scene["scenes"][0]["words"][0]["end"] = 0.6
    try:
        render_word_timeline_reel(tampered_scene, "/tmp/nope-wt")
        raise AssertionError("tampered scene word rendered")
    except ValueError:
        pass


def test_check_word_alignment_measures_error():
    """Alignment is scored against the explainer-video bar.

    Nine of ten words inside 0.04 s with a 0.02 s median matches
    the bar; one word 0.20 s late drops the match rate to 0.90
    and the verdict to below-bar, naming the worst word; a
    measured word that spells a different word is refused.
    """
    from film_pipeline import check_word_alignment

    spine = _word_timeline_spine()
    close = [{"w": "hello", "start": 0.01, "end": 0.51},
             {"w": "pen", "start": 0.53, "end": 1.02},
             {"w": "draws", "start": 0.98, "end": 1.49},
             {"w": "film", "start": 1.52, "end": 2.01}]
    good = check_word_alignment(spine, close)
    assert good["verdict"] == "matches-bar", good
    assert good["match_rate"] == 1.0
    assert good["median_abs_start_error_s"] == 0.02
    late = [dict(w) for w in close]
    late[3]["start"] = 1.70
    bad = check_word_alignment(spine, late)
    assert bad["verdict"] == "below-bar", bad
    assert bad["match_rate"] == 0.75
    assert bad["worst"]["w"] == "film"
    assert bad["worst"]["start_error_s"] == 0.2
    wrong = [dict(w) for w in close]
    wrong[0]["w"] = "hallo"
    try:
        check_word_alignment(spine, wrong)
        raise AssertionError("mismatched word aligned")
    except ValueError:
        pass


def test_svg_frame_tree_plan_cpu_and_gpu():
    from film_pipeline import svg_frame_tree_plan
    frames=[{"index":0,"nodes":[{"kind":"shape"},{"kind":"text"}]},
            {"index":1,"nodes":[{"kind":"path"}]}]
    r=svg_frame_tree_plan(frames)
    assert r["frame_count"]==2 and not r["preview_scrub"]
    g=svg_frame_tree_plan([{"index":0,"nodes":[{"kind":"shader"}]}],backend="gpu")
    assert g["preview_scrub"] and g["pure_function_of_frame"]

def test_frame_encode_handoff_plan_sequential():
    from film_pipeline import frame_encode_handoff_plan
    r=frame_encode_handoff_plan(48,fps=24)
    assert r["duration_seconds"]==2.0 and r["handoff"]=="sequential-no-gaps"
    assert not r["paid_routes"]

def test_svg_and_handoff_reject_bad():
    from film_pipeline import svg_frame_tree_plan, frame_encode_handoff_plan
    for fn in (lambda: svg_frame_tree_plan([]),
               lambda: svg_frame_tree_plan([{"index":1,"nodes":[{"kind":"shape"}]}]),
               lambda: svg_frame_tree_plan([{"index":0,"nodes":[{"kind":"shader"}]}]),
               lambda: svg_frame_tree_plan([{"index":0,"nodes":[{"kind":"video"}]}]),
               lambda: frame_encode_handoff_plan(0),
               lambda: frame_encode_handoff_plan(10,width=1081),
               lambda: frame_encode_handoff_plan(10,encoder="cloud")):
        try:
            fn(); raise AssertionError("bad svg/handoff plan")
        except ValueError: pass




def test_perception_tool_plan_eyes_ears_no_creative_gate():
    from film_pipeline import perception_tool_plan
    r=perception_tool_plan([
        {"name":"watch","kind":"eyes","est_seconds":5},
        {"name":"listen","kind":"ears","est_seconds":30},
        {"name":"render","kind":"hands","est_seconds":60}])
    assert r["creative_decisions"]=="director-only"
    assert r["tools"][0]["returns_inline"] and not r["tools"][0]["detach"]
    assert r["tools"][1]["detach"] and r["tools"][1]["poll_status"]

def test_technical_qa_gate_plan_blocks_faults():
    from film_pipeline import technical_qa_gate_plan
    good=technical_qa_gate_plan(1080,1920,30,-14.1,-1.8,
        audio_seconds=10.0,video_seconds=10.05)
    assert good["verdict"]=="export" and good["limiter_after_loudnorm"]
    # loudness passes but true peak fails: still blocked
    bad=technical_qa_gate_plan(1080,1920,30,-14.1,-0.28,black_gaps=1)
    assert bad["verdict"]=="blocked"
    assert "true_peak" in bad["faults"] and "black_gaps" in bad["faults"]

def test_perception_and_qa_reject_bad():
    from film_pipeline import perception_tool_plan, technical_qa_gate_plan
    for fn in (lambda: perception_tool_plan([]),
               lambda: perception_tool_plan([{"name":"w","kind":"eyes"}]),
               lambda: perception_tool_plan(
                   [{"name":"w","kind":"eyes"},{"name":"l","kind":"ears"}],
                   creative_gates=["story_score"]),
               lambda: perception_tool_plan(
                   [{"name":"w","kind":"taste"},{"name":"l","kind":"ears"}])):
        try:
            fn(); raise AssertionError("bad perception plan")
        except ValueError: pass
    r=technical_qa_gate_plan(720,1280,12,-20,0.0,frozen_frames=3,
        audio_seconds=9,video_seconds=10)
    assert set(r["faults"])=={"resolution","fps","loudness",
        "true_peak","frozen_frames","audio_length"}


def test_code_first_composition_plan_layers():
    from film_pipeline import code_first_composition_plan
    r=code_first_composition_plan([
        {"name":"bg","domain":"composite","keyframes":[0,2]},
        {"name":"title","domain":"type","keyframes":[0.5,1.5]},
        {"name":"hero","domain":"scene3d","keyframes":[0,3]},
        {"name":"music","domain":"audio"}],
        renderer="local-webgpu")
    assert r["deterministic"] and not r["browser_required"]
    assert r["layers"][1]["keyframe_count"]==2

def test_typed_effect_signal_plan_bounds():
    from film_pipeline import typed_effect_signal_plan
    r=typed_effect_signal_plan([{"name":"grade","uniforms":[
        {"name":"exposure","driver":"static","min":-2,"max":2,"value":0.5},
        {"name":"glow","driver":"audio","min":0,"max":1},
        {"name":"blur","driver":"keyframe","min":0,"max":10,"values":[0,4]}]}])
    assert r["bounds_checked_before_render"]
    assert r["effects"][0]["uniforms"][2]["values"]==[0.0,4.0]

def test_composition_and_effects_reject_bad():
    from film_pipeline import (code_first_composition_plan,
                               typed_effect_signal_plan)
    for fn in (lambda: code_first_composition_plan([]),
               lambda: code_first_composition_plan(
                   [{"name":"a","domain":"composite","keyframes":[1,0]}]),
               lambda: code_first_composition_plan(
                   [{"name":"a","domain":"type"}]),
               lambda: code_first_composition_plan(
                   [{"name":"a","domain":"motion","keyframes":[0]}],
                   ai_gateway=True),
               lambda: code_first_composition_plan(
                   [{"name":"a","domain":"motion","keyframes":[0]}],
                   renderer="cloud"),
               lambda: typed_effect_signal_plan([]),
               lambda: typed_effect_signal_plan([{"name":"e","uniforms":[
                   {"name":"x","driver":"static","min":0,"max":1,"value":2}]}]),
               lambda: typed_effect_signal_plan([{"name":"e","uniforms":[
                   {"name":"x","driver":"magic","min":0,"max":1}]}])):
        try:
            fn(); raise AssertionError("bad composition/effect plan")
        except ValueError: pass


def test_composition_registry_plan_tiles():
    from film_pipeline import composition_registry_plan
    r=composition_registry_plan([{"id":"MyCustomVideo",
        "component":"MyCustomVideo","duration_frames":350,"fps":30,
        "width":1920,"height":1080,"sequences":[
            {"name":"title","from_frame":0,"duration_frames":150},
            {"name":"chart","from_frame":150,"duration_frames":200}]}])
    assert r["compositions"][0]["duration_seconds"]==round(350/30,3)
    assert not r["paid_routes"]

def test_slide_deck_video_plan_notes_timing():
    from film_pipeline import slide_deck_video_plan
    r=slide_deck_video_plan([
        {"title":"Intro","speaker_notes":"one two three four five"},
        {"title":"Next","speaker_notes":"six seven eight nine ten"}])
    assert r["total_seconds"]==4.0 and r["scenes"][1]["start"]==2.0
    assert not r["broll_scraping"] and r["scenes"][0]["word_aligned"]

def test_registry_and_deck_reject_bad():
    from film_pipeline import (composition_registry_plan,
                               slide_deck_video_plan)
    base={"id":"a","component":"A","duration_frames":10,"fps":30,
          "width":1080,"height":1920,"sequences":[
              {"name":"s","from_frame":0,"duration_frames":10}]}
    gap=dict(base,sequences=[{"name":"s","from_frame":1,
                              "duration_frames":9}])
    odd=dict(base,width=1081)
    for fn in (lambda: composition_registry_plan([]),
               lambda: composition_registry_plan([base,base]),
               lambda: composition_registry_plan([gap]),
               lambda: composition_registry_plan([odd]),
               lambda: slide_deck_video_plan([]),
               lambda: slide_deck_video_plan([{"title":"x"}]),
               lambda: slide_deck_video_plan(
                   [{"title":"x","speaker_notes":"hi"}],
                   voice="google-cloud-tts"),
               lambda: slide_deck_video_plan(
                   [{"title":"x","speaker_notes":"hi"}],
                   aligner="cloud")):
        try:
            fn(); raise AssertionError("bad registry/deck plan")
        except ValueError: pass


def test_film_folder_plan_tracks_resolve():
    from film_pipeline import film_folder_plan
    r=film_folder_plan(
        [{"kind":"motion","clips":[{"ref":"intro","start":0,"duration":2}]},
         {"kind":"audio","clips":[{"ref":"music","start":0,"duration":3}]}],
        [{"id":"intro","pure_function_of_time":True}],
        [{"id":"music","path":"assets/music.wav"}])
    assert r["total_seconds"]==3.0 and r["reviewable_as_diff"]

def test_engine_clock_plan_preview_equals_render():
    from film_pipeline import engine_clock_plan
    r=engine_clock_plan([{"id":"intro","pure_function_of_time":True}])
    assert r["preview_equals_render"] and r["preview_read_only"]
    assert r["scenes"][0]["clock"]=="engine"

def test_folder_and_clock_reject_bad():
    from film_pipeline import film_folder_plan, engine_clock_plan
    sc=[{"id":"a","pure_function_of_time":True}]
    for fn in (lambda: film_folder_plan([],sc),
               lambda: film_folder_plan([{"kind":"motion","clips":[
                   {"ref":"x","start":0,"duration":1}]}],sc),
               lambda: film_folder_plan([{"kind":"motion","clips":[
                   {"ref":"a","start":0,"duration":2},
                   {"ref":"a","start":1,"duration":2}]}],sc),
               lambda: film_folder_plan([{"kind":"audio","clips":[
                   {"ref":"m","start":0,"duration":1}]}],sc,
                   [{"id":"m","path":"https://example.com/m.wav"}]),
               lambda: engine_clock_plan([]),
               lambda: engine_clock_plan([{"id":"a","pure_function_of_time":True,
                                           "own_timer":True}]),
               lambda: engine_clock_plan(sc,preview_read_only=False),
               lambda: engine_clock_plan(sc,fps=12)):
        try:
            fn(); raise AssertionError("bad folder/clock plan")
        except ValueError: pass

def test_wireframe_reveal_plan_draws_lands_holds():
    from film_pipeline import wireframe_reveal_plan
    r=wireframe_reveal_plan([
        {"id":"nav","x":0,"y":0,"w":1920,"h":80},
        {"id":"card","x":100,"y":200,"w":600,"h":400}])
    assert r["total_seconds"]==8.0 and r["total_frames"]==480
    assert r["elements"][0]["land_start"]>=r["elements"][0]["draw_end"]
    assert r["hold_start"]==5.0 and r["deterministic"]

def test_reveal_source_plan_screenshot_rebuilt():
    from film_pipeline import reveal_source_plan
    r=reveal_source_plan("screenshot","refs/ui.png",rebuilt_as_html=True)
    assert r["editable_elements"] and not r["paid_routes"]
    r2=reveal_source_plan("html_spec","ui.html")
    assert r2["rebuilt_as_html"]

def test_reveal_plans_reject_bad():
    from film_pipeline import wireframe_reveal_plan, reveal_source_plan
    el=[{"id":"a","x":0,"y":0,"w":10,"h":10}]
    for fn in (lambda: wireframe_reveal_plan([]),
               lambda: wireframe_reveal_plan(el+el),
               lambda: wireframe_reveal_plan(
                   [{"id":"a","x":1900,"y":0,"w":100,"h":10}]),
               lambda: wireframe_reveal_plan(el,hold_seconds=0.5),
               lambda: wireframe_reveal_plan(el,width=1921),
               lambda: reveal_source_plan("screenshot","ui.png"),
               lambda: reveal_source_plan("design_frame","https://x/y"),
               lambda: reveal_source_plan("video","ui.mp4")):
        try:
            fn(); raise AssertionError("bad reveal plan")
        except ValueError: pass


def _wireframe_elements():
    return [
        {"id": "header", "x": 40, "y": 60, "w": 460, "h": 90,
         "label": "Chat", "fill": [232, 236, 244]},
        {"id": "bubble", "x": 40, "y": 170, "w": 360, "h": 150,
         "label": "Hello", "fill": [255, 176, 92]},
        {"id": "input", "x": 40, "y": 700, "w": 340, "h": 80,
         "label": "Type", "fill": [232, 236, 244]},
        {"id": "send", "x": 400, "y": 700, "w": 100, "h": 80,
         "label": "Send", "kind": "button", "fill": [120, 180, 220]},
        {"id": "progress", "x": 40, "y": 820, "w": 460, "h": 30,
         "kind": "progress", "fill": [150, 220, 170]},
    ]

def test_wireframe_reveal_renders_deterministic():
    import os
    import tempfile
    from film_pipeline import (render_wireframe_reveal,
                               verify_delivery,
                               wireframe_reveal_plan)
    plan = wireframe_reveal_plan(
        _wireframe_elements(), fps=24, width=540, height=960,
        draw_seconds=1.5, land_seconds=1.0, hold_seconds=1.5)
    assert plan["total_seconds"] == 4.0 and plan["total_frames"] == 96
    out = tempfile.mkdtemp()
    first = render_wireframe_reveal(plan, out, overwrite=True)
    second = render_wireframe_reveal(plan, out, overwrite=True)
    assert first["sha256"] == second["sha256"]
    assert first["deterministic"] and first["frames"] == 96
    assert first["element_count"] == 5
    delivery = verify_delivery(
        first["out_mp4"],
        {"duration_s": 4.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert delivery["ok"], delivery

def test_wireframe_reveal_phases_draw_land_hold():
    from film_pipeline import (draw_wireframe_reveal_frame,
                               wireframe_reveal_frame_hash,
                               wireframe_reveal_plan)
    plan = wireframe_reveal_plan(
        _wireframe_elements(), fps=24, width=540, height=960,
        draw_seconds=1.5, land_seconds=1.0, hold_seconds=1.5)
    assert wireframe_reveal_frame_hash(plan, 2.0) \
        == wireframe_reveal_frame_hash(plan, 2.0)
    assert wireframe_reveal_frame_hash(plan, 0.2) \
        != wireframe_reveal_frame_hash(plan, 3.9)
    # At t=0 nothing has drawn yet: the bubble centre is ground.
    early = draw_wireframe_reveal_frame(plan, 0.0)
    assert early.getpixel((270, 450)) == (14, 18, 26)
    # At t=0.2 the header outline is halfway round its
    # perimeter, so its top edge already carries the wire colour.
    drawing = draw_wireframe_reveal_frame(plan, 0.2)
    assert any(drawing.getpixel((x, 60)) == (200, 210, 225)
               for x in range(60, 480, 10))
    # In the hold every element is solid glass in its own fill;
    # the bubble is sampled off-centre so its label cannot
    # cover the pixel.
    held = draw_wireframe_reveal_frame(plan, 3.9)
    assert held.getpixel((60, 180)) == (255, 176, 92)
    assert held.getpixel((60, 90)) == (232, 236, 244)

def test_wireframe_reveal_refuses_tampered_plan():
    import copy
    import tempfile
    from film_pipeline import (render_wireframe_reveal,
                               wireframe_reveal_plan)
    plan = wireframe_reveal_plan(
        _wireframe_elements(), fps=24, width=540, height=960,
        draw_seconds=1.5, land_seconds=1.0, hold_seconds=1.5)
    out = tempfile.mkdtemp()
    bad = copy.deepcopy(plan)
    bad["elements"][0]["draw_end"] += 1.0
    try:
        render_wireframe_reveal(bad, out)
        raise AssertionError("tampered element list rendered")
    except ValueError:
        pass
    bad2 = copy.deepcopy(plan)
    bad2["fingerprint"] = "0" * 64
    try:
        render_wireframe_reveal(bad2, out)
        raise AssertionError("tampered fingerprint rendered")
    except ValueError:
        pass
    for fn in (lambda: wireframe_reveal_plan(
                   [{"id": "a", "x": 0, "y": 0, "w": 10, "h": 10,
                     "kind": "spin"}]),
               lambda: wireframe_reveal_plan(
                   [{"id": "a", "x": 0, "y": 0, "w": 10, "h": 10,
                     "fill": (300, 0, 0)}]),
               lambda: wireframe_reveal_plan(
                   [{"id": "a", "x": 0, "y": 0, "w": 10, "h": 10,
                     "fill": "red"}])):
        try:
            fn()
            raise AssertionError("bad reveal element accepted")
        except ValueError:
            pass


def test_seek_scene_plan_frame_perfect():
    from film_pipeline import seek_scene_plan
    r=seek_scene_plan([
        {"id":"a","page":"a.html","duration":2,"seekable":True,
         "assets":["logo.png","data:image/png;base64,AA"]},
        {"id":"b","page":"b.html","duration":1.5,"seekable":True}],
        fps=30,motion_blur_samples=4)
    assert r["total_frames"]==105 and r["total_seeks"]==420
    assert r["scenes"][1]["start"]==2.0 and r["offline"]

def test_code_soundtrack_plan_cues():
    from film_pipeline import code_soundtrack_plan
    r=code_soundtrack_plan([
        {"kind":"chord","at":1,"duration":2,"freq_hz":220,"gain_db":-14},
        {"kind":"noise","at":0,"duration":0.5}],total_seconds=4)
    assert [c["kind"] for c in r["cues"]]==["noise","chord"]
    assert r["total_samples"]==192000 and r["code_generated"]

def test_seek_and_soundtrack_reject_bad():
    from film_pipeline import seek_scene_plan, code_soundtrack_plan
    sc=[{"id":"a","page":"a.html","duration":1,"seekable":True}]
    for fn in (lambda: seek_scene_plan([]),
               lambda: seek_scene_plan(sc+sc),
               lambda: seek_scene_plan([{**sc[0],"seekable":False}]),
               lambda: seek_scene_plan([{**sc[0],"page":"https://x/a.html"}]),
               lambda: seek_scene_plan([{**sc[0],"assets":["https://x/a.png"]}]),
               lambda: seek_scene_plan(sc,motion_blur_samples=99),
               lambda: seek_scene_plan(sc,width=1081),
               lambda: code_soundtrack_plan([],4),
               lambda: code_soundtrack_plan(
                   [{"kind":"sample","at":0,"duration":1}],4),
               lambda: code_soundtrack_plan(
                   [{"kind":"tone","at":3.5,"duration":1,"freq_hz":440}],4),
               lambda: code_soundtrack_plan(
                   [{"kind":"tone","at":0,"duration":1,"freq_hz":5}],4),
               lambda: code_soundtrack_plan(
                   [{"kind":"noise","at":0,"duration":1,"gain_db":3}],4)):
        try:
            fn(); raise AssertionError("bad seek/soundtrack plan")
        except ValueError: pass




def test_shared_world_plan_modes():
    from film_pipeline import shared_world_plan
    segs=[{"id":"a","duration":2},{"id":"b","duration":1.5}]
    r=shared_world_plan(segs,seed=7)
    assert r["total_frames"]==105 and r["cuts"]==0
    assert r["segments"][1]["first_frame"]==60
    r2=shared_world_plan(segs,mode="separate_scenes",beat_seconds=0.5)
    assert r2["cuts"]==1 and r2["deterministic"]

def test_determinism_source_scan_plan():
    from film_pipeline import determinism_source_scan_plan
    good=determinism_source_scan_plan(
        ["const rng = seededRng(seed);","draw(frame, rng(), width);"])
    assert good["ok"] and good["lines_scanned"]==2
    bad=determinism_source_scan_plan(
        ["draw(Math.random());","load('https://x/a.png');"])
    assert not bad["ok"] and len(bad["violations"])==2
    assert bad["violations"][0]=={"line":1,"token":"Math.random"}

def test_shared_world_and_scan_reject_bad():
    from film_pipeline import shared_world_plan, determinism_source_scan_plan
    segs=[{"id":"a","duration":1}]
    for fn in (lambda: shared_world_plan([]),
               lambda: shared_world_plan(segs,mode="mixed"),
               lambda: shared_world_plan(segs,seed=-1),
               lambda: shared_world_plan(segs,width=1081),
               lambda: shared_world_plan(segs,mode="separate_scenes"),
               lambda: shared_world_plan(
                   [{"id":"a","duration":0.7}],
                   mode="separate_scenes",beat_seconds=0.5),
               lambda: shared_world_plan(segs+segs),
               lambda: determinism_source_scan_plan([])):
        try:
            fn(); raise AssertionError("bad shared-world/scan plan")
        except ValueError: pass



def test_data_block_variant_plan():
    from film_pipeline import data_block_variant_plan
    r=data_block_variant_plan(
        {"brand":"shop","headline":"Sale","count":42},
        [{"id":"reel","aspect":"9:16"},
         {"id":"wide","aspect":"16:9","brand":"other"}])
    assert r["variant_count"]==2 and r["counters_follow_data"]
    assert r["variants"][0]["brand"]=="shop"
    assert r["variants"][1]["width"]==1920
    assert r["variants"][0]["min_text_px"]==28

def test_finish_package_plan():
    from film_pipeline import finish_package_plan
    r=finish_package_plan(12,fps=60,poster_at=2)
    assert r["captured_frames"]==721 and r["delivered_frames"]==720
    assert r["preview_silent"] and r["poster_frame"]==120
    assert r["outputs"]["film"]=="film.mp4"

def test_data_block_and_finish_reject_bad():
    from film_pipeline import data_block_variant_plan, finish_package_plan
    for fn in (lambda: data_block_variant_plan({},[{"id":"a","aspect":"9:16"}]),
               lambda: data_block_variant_plan({"x":1},[]),
               lambda: data_block_variant_plan({"x":1},[{"id":"a","aspect":"3:2"}]),
               lambda: data_block_variant_plan({"x":""},[{"id":"a","aspect":"9:16"}]),
               lambda: finish_package_plan(0),
               lambda: finish_package_plan(5,fps=48),
               lambda: finish_package_plan(5,score_source="paid-api"),
               lambda: finish_package_plan(5,poster_at=5)):
        try:
            fn(); raise AssertionError("bad data-block/finish plan")
        except ValueError: pass



def test_reel_script_lint_plan():
    from film_pipeline import reel_script_lint_plan
    good=reel_script_lint_plan(
        [{"id":"a","start":0,"end":2,"effect":"ink","text":"hi"},
         {"id":"b","start":2,"end":4,"effect":"zoom"}],
        catalog=("ink","zoom"))
    assert good["ok"] and good["next_step"]=="preview_frames"
    assert good["formats_checked"]==["16:9","9:16"]
    bad=reel_script_lint_plan(
        [{"id":"a","start":3,"end":2,"effect":"nope"}],
        catalog=("ink",))
    assert not bad["ok"] and bad["next_step"]=="fix_and_relint"
    assert {d["code"] for d in bad["diagnostics"]}=={
        "bad_timing","unknown_effect"}
    assert all(d["fix"] for d in bad["diagnostics"])

def test_baked_physics_plan():
    from film_pipeline import baked_physics_plan
    r=baked_physics_plan(
        [{"id":"ball","mode":"drop","y":4.9,"duration":2}],fps=30)
    assert r["bodies"][0]["landing_seconds"]==1.0
    assert r["bodies"][0]["landing_frame"]==30
    assert r["bodies"][0]["keyframes"]==61 and r["bodies"][0]["settles"]
    assert r["baked_keyframes"] and not r["runtime_solver"]

def test_reel_lint_and_baked_reject_bad():
    from film_pipeline import reel_script_lint_plan, baked_physics_plan
    for fn in (lambda: reel_script_lint_plan([]),
               lambda: reel_script_lint_plan(
                   [{"id":"a","start":0,"end":1}],formats=("3:2",)),
               lambda: reel_script_lint_plan(
                   [{"id":"a","start":0,"end":1}],
                   formats=("9:16","9:16")),
               lambda: baked_physics_plan([]),
               lambda: baked_physics_plan(
                   [{"id":"a","y":1,"duration":1}],fps=48),
               lambda: baked_physics_plan(
                   [{"id":"a","mode":"fly","y":1,"duration":1}]),
               lambda: baked_physics_plan(
                   [{"id":"a","y":-1,"duration":1}]),
               lambda: baked_physics_plan(
                   [{"id":"a","y":1,"duration":0}]),
               lambda: baked_physics_plan(
                   [{"id":"a","y":1,"duration":1},
                    {"id":"a","y":2,"duration":1}])):
        try:
            fn(); raise AssertionError("bad reel-lint/baked plan")
        except ValueError: pass

def test_custom_renderer_plan():
    from film_pipeline import custom_renderer_plan
    r=custom_renderer_plan(
        [{"id":"a","renderer":"numpy","duration":2,
          "pure_function_of_frame":True},
         {"id":"b","renderer":"glsl","duration":1.5,
          "pure_function_of_frame":True,"cpu_fallback":True}],fps=30)
    assert r["total_frames"]==105 and r["scenes"][1]["start_frame"]==60
    assert r["tools"]==["ffmpeg","ffprobe"] and not r["gpu_required"]

def test_clock_synced_audio_plan():
    from film_pipeline import clock_synced_audio_plan
    r=clock_synced_audio_plan(
        [{"id":"hit","kind":"tone","at":0.5,"duration":0.25,"freq":440},
         {"id":"wash","kind":"noise","at":1,"duration":1}],
        duration=3,fps=30)
    assert r["cues"][0]["start_sample"]==24000
    assert r["cues"][0]["start_frame"]==15 and r["channels"]==2
    assert r["total_samples"]==144000 and r["synthesized_only"]

def test_custom_and_clock_reject_bad():
    from film_pipeline import custom_renderer_plan, clock_synced_audio_plan
    base={"id":"a","renderer":"python","duration":1,
          "pure_function_of_frame":True}
    for fn in (lambda: custom_renderer_plan([]),
               lambda: custom_renderer_plan([base],fps=48),
               lambda: custom_renderer_plan([base],width=1079),
               lambda: custom_renderer_plan(
                   [{**base,"renderer":"remotion"}]),
               lambda: custom_renderer_plan(
                   [{**base,"renderer":"glsl"}]),
               lambda: custom_renderer_plan(
                   [{**base,"pure_function_of_frame":False}]),
               lambda: custom_renderer_plan([{**base,"duration":0}]),
               lambda: clock_synced_audio_plan([],3),
               lambda: clock_synced_audio_plan(
                   [{"id":"a","kind":"sample","at":0,"duration":1}],3),
               lambda: clock_synced_audio_plan(
                   [{"id":"a","kind":"tone","at":2.5,"duration":1,
                     "freq":440}],3),
               lambda: clock_synced_audio_plan(
                   [{"id":"a","kind":"tone","at":0,"duration":1,
                     "freq":5}],3),
               lambda: clock_synced_audio_plan(
                   [{"id":"a","kind":"noise","at":0,"duration":1}],3,
                   sample_rate=22050)):
        try:
            fn(); raise AssertionError("bad custom/clock plan")
        except ValueError: pass


def test_board_camera_plan():
    from film_pipeline import board_camera_plan
    r=board_camera_plan(
        [{"id":"p1","kind":"photo","x":0.1,"y":0.1,"w":0.3,"h":0.3},
         {"id":"m1","kind":"map","x":0.6,"y":0.5,"w":0.3,"h":0.4}],
        [{"item":"p1","word":"harbour","at":1.0},
         {"item":"m1","word":"route","at":3.5}],
        duration=6,fps=30)
    assert r["cuts"]==0 and r["total_frames"]==180
    assert r["hits"][1]["at_frame"]==105 and r["retimes_with_voice"]

def test_licence_credit_plan():
    from film_pipeline import licence_credit_plan
    r=licence_credit_plan(
        [{"id":"a","licence":"cc-by","credit":"A. Photog","source":"commons"},
         {"id":"b","licence":"public-domain","credit":"Archive","source":"commons"}])
    assert r["asset_count"]==2 and r["overridden"]==[]
    assert r["credits_file"]=="credits.md"
    r2=licence_credit_plan(
        [{"id":"c","licence":"all-rights-reserved","credit":"X","source":"own"}],
        allow_override=True)
    assert r2["overridden"]==["c"]

def test_board_and_licence_reject_bad():
    from film_pipeline import board_camera_plan, licence_credit_plan
    item={"id":"p","kind":"photo","x":0,"y":0,"w":0.5,"h":0.5}
    hit={"item":"p","word":"w","at":1}
    for fn in (lambda: board_camera_plan([], [hit], 6),
               lambda: board_camera_plan([item], [], 6),
               lambda: board_camera_plan([{**item,"kind":"video"}], [hit], 6),
               lambda: board_camera_plan([{**item,"x":0.8}], [hit], 6),
               lambda: board_camera_plan([item], [{**hit,"item":"zz"}], 6),
               lambda: board_camera_plan([item], [{**hit,"word":""}], 6),
               lambda: board_camera_plan([item], [hit, dict(hit)], 6),
               lambda: board_camera_plan([item], [{**hit,"at":6}], 6),
               lambda: licence_credit_plan([]),
               lambda: licence_credit_plan(
                   [{"id":"a","licence":"cc-by-nc","credit":"c","source":"s"}]),
               lambda: licence_credit_plan(
                   [{"id":"a","licence":"cc0","credit":"","source":"s"}]),
               lambda: licence_credit_plan(
                   [{"id":"a","licence":"","credit":"c","source":"s"}])):
        try:
            fn(); raise AssertionError("bad board/licence plan")
        except ValueError: pass


def test_measured_sentence_cue_plan():
    from film_pipeline import measured_sentence_cue_plan
    r=measured_sentence_cue_plan(
        [{"text":"First line.","samples":24000},
         {"text":"Second line.","samples":48000}],
        sample_rate=24000,pause_seconds=0.18)
    assert r["cue_count"]==2 and r["drift_seconds"]==0.0
    assert r["cues"][1]["start_seconds"]==1.18
    assert r["duration_seconds"]==3.18 and r["granularity"]=="sentence"

def test_preupload_qa_gate_plan():
    from film_pipeline import preupload_qa_gate_plan
    good={"longest_silence_seconds":0.2,"longest_freeze_seconds":0.5,
          "longest_black_seconds":0.1,"captions_in_safe_zone":True}
    assert preupload_qa_gate_plan(good)["verdict"]=="pass"
    bad={**good,"longest_silence_seconds":0.9,"captions_in_safe_zone":False}
    r=preupload_qa_gate_plan(bad)
    assert r["verdict"]=="fix-first" and len(r["failures"])==2

def test_measured_and_qa_reject_bad():
    from film_pipeline import measured_sentence_cue_plan, preupload_qa_gate_plan
    good={"longest_silence_seconds":0.2,"longest_freeze_seconds":0.5,
          "longest_black_seconds":0.1,"captions_in_safe_zone":True}
    for fn in (lambda: measured_sentence_cue_plan([]),
               lambda: measured_sentence_cue_plan([{"text":"","samples":10}]),
               lambda: measured_sentence_cue_plan([{"text":"x","samples":0}]),
               lambda: measured_sentence_cue_plan(
                   [{"text":"x","samples":10}],sample_rate=12345),
               lambda: measured_sentence_cue_plan(
                   [{"text":"x","samples":10}],pause_seconds=3),
               lambda: preupload_qa_gate_plan({}),
               lambda: preupload_qa_gate_plan(
                   {**good,"longest_freeze_seconds":-1}),
               lambda: preupload_qa_gate_plan(good,max_silence=0)):
        try:
            fn(); raise AssertionError("bad measured/qa plan")
        except ValueError: pass


def test_motion_card_beat_plan():
    from film_pipeline import motion_card_beat_plan
    r=motion_card_beat_plan(
        [{"headline":"Hook","badge":"1/2","duration_seconds":2},
         {"headline":"Payoff","badge":"2/2","duration_seconds":2}])
    assert r["card_count"]==2 and r["duration_seconds"]==4
    assert r["cards"][-1]["progress_end"]==1.0
    assert r["transition"]=="xfade" and r["stock_fetch"] is False

def test_thumbnail_ab_plan():
    from film_pipeline import thumbnail_ab_plan
    r=thumbnail_ab_plan([{"text":"Before","bytes":900000},
                         {"text":"After","bytes":1200000}])
    assert r["variant_count"]==2
    assert r["variants"][0]["headroom_bytes"]==1100000

def test_motion_card_and_thumbnail_reject_bad():
    from film_pipeline import motion_card_beat_plan, thumbnail_ab_plan
    beat={"headline":"H","badge":"B","duration_seconds":2}
    for fn in (lambda: motion_card_beat_plan([]),
               lambda: motion_card_beat_plan([{**beat,"headline":""}]),
               lambda: motion_card_beat_plan([{**beat,"duration_seconds":0.2}]),
               lambda: motion_card_beat_plan([beat],loudness_lufs=-3),
               lambda: motion_card_beat_plan([beat],pad_duck_db=0),
               lambda: thumbnail_ab_plan([{"text":"A","bytes":10}]),
               lambda: thumbnail_ab_plan([{"text":"A","bytes":10},
                                          {"text":"a","bytes":10}]),
               lambda: thumbnail_ab_plan([{"text":"A","bytes":3000000},
                                          {"text":"B","bytes":10}])):
        try:
            fn(); raise AssertionError("bad card/thumbnail plan")
        except ValueError: pass


def test_lyric_gap_coverage_plan():
    from film_pipeline import lyric_gap_coverage_plan
    r=lyric_gap_coverage_plan(
        [{"text":"second","start_seconds":6,"end_seconds":9},
         {"text":"first","start_seconds":2,"end_seconds":5}],10)
    assert [x["text"] for x in r["lines"]]==["first","second"]
    assert [g["kind"] for g in r["gaps"]]==["intro","interlude","outro"]
    assert r["coverage"]==1.0 and r["master_song_untouched"] is True

def test_lyric_text_safety_plan():
    from film_pipeline import lyric_text_safety_plan
    assert lyric_text_safety_plan(["a b","c"],["a b","c"])["ok"] is True
    r=lyric_text_safety_plan(["a b"],["a x"])
    assert r["ok"] is False and r["mismatches"][0]["first_diff_at"]==2

def test_lyric_plans_reject_bad():
    from film_pipeline import lyric_gap_coverage_plan, lyric_text_safety_plan
    line={"text":"x","start_seconds":1,"end_seconds":3}
    for fn in (lambda: lyric_gap_coverage_plan([],10),
               lambda: lyric_gap_coverage_plan([line],0),
               lambda: lyric_gap_coverage_plan([{**line,"text":" "}],10),
               lambda: lyric_gap_coverage_plan([{**line,"end_seconds":11}],10),
               lambda: lyric_gap_coverage_plan(
                   [line,{**line,"start_seconds":2,"end_seconds":4}],10),
               lambda: lyric_text_safety_plan([],[]),
               lambda: lyric_text_safety_plan(["a"],["a","b"])):
        try:
            fn(); raise AssertionError("bad lyric plan")
        except ValueError: pass


def _gap_song_lines():
    return [
        {"text": "وحبك قد عنيا", "start_seconds": 2.0, "end_seconds": 5.0},
        {"text": "حتى أكتر منها شوية", "start_seconds": 5.8,
         "end_seconds": 8.8},
        {"text": "واسألها انت وحلفها", "start_seconds": 10.8,
         "end_seconds": 13.8},
        {"text": "على طول هتقولك هي", "start_seconds": 23.8,
         "end_seconds": 26.8},
        {"text": "انت وبس اللي حبيبي", "start_seconds": 29.8,
         "end_seconds": 32.8},
        {"text": "من وجودك", "start_seconds": 35.8, "end_seconds": 38.8},
    ]


def _gap_song_long_fields():
    return [None, None, None,
            {"inherited_question": "هل تصدقها حين تحلف؟",
             "audible_drivers": ["عود", "إيقاع خفيف"],
             "cue_times": [15.0, 18.5, 21.0],
             "visual_mechanism": "غرفة مصغرة تتبدل إضاءتها مع كل إيقاع",
             "motif_reuse": "الوردة الحمراء تعود في كل مشهد"},
            {"inherited_question": "من هو حبيبها الوحيد؟",
             "audible_drivers": ["صوت المغني وحده"],
             "cue_times": [28.0],
             "visual_mechanism": "اقتراب بطيء من الوجهين",
             "motif_reuse": "الوشاح القرمزي"},
            {"inherited_question": "هل يبقى معها؟",
             "audible_drivers": ["وتر أخير"],
             "cue_times": [34.0],
             "visual_mechanism": "الكاميرا تدور حولهما",
             "motif_reuse": "الوشاح القرمزي"},
            None]


def _gap_song_plan():
    from film_pipeline import gap_treatment_plan, lyric_gap_coverage_plan
    coverage = lyric_gap_coverage_plan(_gap_song_lines(), 40)
    return gap_treatment_plan(coverage,
                              treatments=_gap_song_long_fields())


def test_classify_lyric_gap_boundaries():
    from film_pipeline import (GAP_FINISH_TECHNIQUES,
                               GAP_LONG_REQUIRED_FIELDS, GAP_MINI_PHASES,
                               classify_lyric_gap)
    assert classify_lyric_gap(0.8)["class"] == "finish-in-shot"
    assert classify_lyric_gap(1.49)["class"] == "finish-in-shot"
    assert classify_lyric_gap(1.5)["class"] == "compact-answer"
    assert classify_lyric_gap(2.99)["class"] == "compact-answer"
    assert classify_lyric_gap(3.0)["class"] == "mini-shot"
    assert classify_lyric_gap(8.0)["class"] == "mini-shot"
    assert classify_lyric_gap(8.01)["class"] == "multi-shot"
    assert classify_lyric_gap(12.0, "outro")["class"] == "closure"
    assert classify_lyric_gap(0.4, "outro")["class"] == "closure"
    assert classify_lyric_gap(2.0, "intro")["class"] == "compact-answer"
    assert classify_lyric_gap(1.0)["techniques"] == GAP_FINISH_TECHNIQUES
    assert classify_lyric_gap(1.0)["new_scene"] is False
    assert classify_lyric_gap(5.0)["phases"] == GAP_MINI_PHASES
    assert classify_lyric_gap(9.0)["phases"] == \
        GAP_MINI_PHASES + ("layout-refresh",)
    assert classify_lyric_gap(5.0)["new_scene"] is True
    assert classify_lyric_gap(5.0)["required_fields"] == \
        GAP_LONG_REQUIRED_FIELDS
    assert classify_lyric_gap(1.0)["required_fields"] == ()
    for fn in (lambda: classify_lyric_gap(-1),
               lambda: classify_lyric_gap(1, "bridge")):
        try:
            fn(); raise AssertionError("bad lyric gap")
        except ValueError:
            pass


def test_gap_treatment_plan_happy():
    from film_pipeline import gap_treatment_check
    plan = _gap_song_plan()
    assert plan["ok"] is True and plan["violations"] == []
    assert [t["class"] for t in plan["treatments"]] == [
        "compact-answer", "finish-in-shot", "compact-answer", "multi-shot",
        "mini-shot", "mini-shot", "closure"]
    assert plan["coverage"] == 1.0 and plan["gap_count"] == 7
    assert gap_treatment_check(plan) == []


def test_gap_treatment_plan_missing_long_fields():
    from film_pipeline import gap_treatment_check, gap_treatment_plan, \
        lyric_gap_coverage_plan
    coverage = lyric_gap_coverage_plan(_gap_song_lines(), 40)
    plan = gap_treatment_plan(coverage)
    assert plan["ok"] is False
    missing = [v for v in plan["violations"]
               if "motif_reuse" in v["message"]]
    assert len(missing) == 3
    assert sorted(v["gap_index"] for v in missing) == [3, 4, 5]
    assert len(plan["violations"]) == 15
    assert gap_treatment_check(plan)


def test_gap_treatment_plan_rejects_bad_inputs():
    from film_pipeline import gap_treatment_plan, lyric_gap_coverage_plan
    coverage = lyric_gap_coverage_plan(_gap_song_lines(), 40)
    for fn in (lambda: gap_treatment_plan({}),
               lambda: gap_treatment_plan(coverage, fps=0),
               lambda: gap_treatment_plan(coverage, treatments=[None]),
               lambda: gap_treatment_plan(coverage, treatments=["x"] * 7)):
        try:
            fn(); raise AssertionError("bad gap treatment plan")
        except ValueError:
            pass


def test_gap_treatment_check_cue_times_and_class():
    import copy
    from film_pipeline import gap_treatment_check
    plan = _gap_song_plan()
    bad = copy.deepcopy(plan)
    bad["treatments"][3]["cue_times"] = [25.0]
    violations = gap_treatment_check(bad)
    assert any("cue time" in v["message"] for v in violations)
    bad = copy.deepcopy(plan)
    bad["treatments"][3]["class"] = "mini-shot"
    violations = gap_treatment_check(bad)
    assert any("does not match duration" in v["message"]
               for v in violations)


def test_gap_treatment_check_tiling_half_frame():
    import copy
    from film_pipeline import gap_treatment_check
    plan = _gap_song_plan()
    # A 0.01 s hole is inside the half-frame tolerance at 30 fps.
    small = copy.deepcopy(plan)
    small["treatments"][2]["end_seconds"] = 10.79
    small["treatments"][2]["duration_seconds"] = 1.99
    small["lines"][2]["start_seconds"] = 10.8
    assert not [v for v in gap_treatment_check(small)
                if "hole" in v["message"]]
    # A 0.1 s hole is outside it.
    big = copy.deepcopy(plan)
    big["treatments"][2]["end_seconds"] = 10.7
    big["treatments"][2]["duration_seconds"] = 1.9
    violations = gap_treatment_check(big)
    assert any("hole" in v["message"] for v in violations)
    assert any(v["gap_index"] == -1 for v in violations)


def test_lyric_scene_anchor_plan():
    from film_pipeline import lyric_scene_anchor_plan
    words=[{"text":"light","start_seconds":0.5},
           {"text":"light","start_seconds":4.51},
           {"text":"home","start_seconds":8.0}]
    r=lyric_scene_anchor_plan(words,[
        {"scene":"open","word":"light","occurrence":0},
        {"scene":"return","word":"light","occurrence":1}],120)
    assert [c["cut_seconds"] for c in r["scenes"]]==[0.5,4.5]
    assert r["scenes"][1]["beat_index"]==9

def test_chunked_render_stream_plan():
    from film_pipeline import chunked_render_stream_plan
    r=chunked_render_stream_plan(20,workers=2,chunk_frames=8,
        frame_bytes=100,ram_budget_bytes=1000,spill_budget_bytes=1000)
    assert [(c["worker"],c["start_frame"],c["end_frame"])
            for c in r["chunks"]]==[(0,0,8),(1,8,16),(0,16,20)]
    assert r["max_buffered_frames"]==16
    assert r["ram_bytes"]==1000 and r["spill_bytes"]==600

def test_anchor_and_chunk_reject_bad():
    from film_pipeline import (lyric_scene_anchor_plan,
                               chunked_render_stream_plan)
    words=[{"text":"a","start_seconds":1.0}]
    for fn in (lambda: lyric_scene_anchor_plan(words,[],120),
               lambda: lyric_scene_anchor_plan(
                   words,[{"scene":"s","word":"b"}],120),
               lambda: lyric_scene_anchor_plan(
                   words,[{"scene":"s","word":"a","occurrence":1}],120),
               lambda: lyric_scene_anchor_plan(
                   words,[{"scene":"s","word":"a"}],0),
               lambda: chunked_render_stream_plan(0),
               lambda: chunked_render_stream_plan(10,workers=0),
               lambda: chunked_render_stream_plan(
                   100,frame_bytes=1000,ram_budget_bytes=10)):
        try:
            fn(); raise AssertionError("bad anchor/chunk plan")
        except ValueError: pass


def test_layered_text_crisp_plan():
    from film_pipeline import layered_text_crisp_plan
    layers=[{"kind":k,"name":k+"-1"} for k in
            ("scene","text","foreground","post")]
    r=layered_text_crisp_plan(layers,[
        {"name":"grain","targets":["scene"],"scene_only":True},
        {"name":"bloom","targets":["scene","foreground"]}])
    assert r["text_crisp"] is True and r["effect_count"]==2
    assert r["layer_order"]==["scene","text","foreground","post"]

def test_vertical_relayout_plan():
    from film_pipeline import vertical_relayout_plan
    r=vertical_relayout_plan([
        {"text":"a","start_seconds":0,"end_seconds":2,
         "vertical_width_px":900,"vertical_font_px":64},
        {"text":"b","start_seconds":2,"end_seconds":4,
         "vertical_width_px":800,"vertical_font_px":48}])
    assert r["crop"] is False and r["shared_timing"] is True
    assert r["vertical"]==[1080,1920] and r["line_count"]==2

def test_layered_and_relayout_reject_bad():
    from film_pipeline import (layered_text_crisp_plan,
                               vertical_relayout_plan)
    layers=[{"kind":k,"name":k} for k in
            ("scene","text","foreground","post")]
    line={"text":"a","start_seconds":0,"end_seconds":2,
          "vertical_width_px":900,"vertical_font_px":64}
    for fn in (lambda: layered_text_crisp_plan(layers[::-1],[]),
               lambda: layered_text_crisp_plan(layers,[
                   {"name":"g","targets":["text"],"scene_only":True}]),
               lambda: layered_text_crisp_plan(layers,[
                   {"name":"g","targets":["nope"]}]),
               lambda: vertical_relayout_plan([line],method="crop"),
               lambda: vertical_relayout_plan(
                   [{**line,"vertical_width_px":2000}]),
               lambda: vertical_relayout_plan(
                   [{**line,"vertical_font_px":12}]),
               lambda: vertical_relayout_plan([])):
        try:
            fn(); raise AssertionError("bad layered/relayout plan")
        except ValueError: pass


def test_style_catalog_lookup_plan():
    from film_pipeline import style_catalog_lookup_plan
    cat=[{"id":"C1","series":"ink","tags":["ink","wash"],"has_still":True},
         {"id":"A1","series":"type","tags":["type"],"has_still":False},
         {"id":"C2","series":"ink","tags":["ink"],"has_still":True}]
    r=style_catalog_lookup_plan(cat,["ink","wash"],"C1",max_results=2)
    assert [x["id"] for x in r["results"]]==["C1","C2"]
    assert r["bodies_loaded"]==["C1"] and r["catalog_size"]==3

def test_render_at_export_plan():
    from film_pipeline import render_at_export_plan
    r=render_at_export_plan(12,fps=30)
    assert r["frame_count"]==360 and r["last_frame_seconds"]==round(359/30,6)
    assert r["live_timers"] is False and r["crf"]==18

def test_catalog_and_render_at_reject_bad():
    from film_pipeline import (style_catalog_lookup_plan,
                               render_at_export_plan)
    cat=[{"id":"C1","series":"ink","tags":["ink"]}]
    for fn in (lambda: style_catalog_lookup_plan(cat,["ink"],"ZZ"),
               lambda: style_catalog_lookup_plan(
                   [{**cat[0],"body_loaded":True}],["ink"],"C1"),
               lambda: style_catalog_lookup_plan(cat,[],"C1"),
               lambda: render_at_export_plan(0),
               lambda: render_at_export_plan(5,live_timers=True),
               lambda: render_at_export_plan(5,export_mode=False),
               lambda: render_at_export_plan(5,server_host="0.0.0.0"),
               lambda: render_at_export_plan(5,width=1919)):
        try:
            fn(); raise AssertionError("bad catalog/renderAt plan")
        except ValueError: pass


def test_shape_morph_transition_plan():
    from film_pipeline import shape_morph_transition_plan
    r=shape_morph_transition_plan([
        {"from_world":"sea","to_world":"sky","object_from":"boat",
         "object_to":"plane","start_seconds":2,"duration_seconds":0.9},
        {"from_world":"sky","to_world":"city","object_from":"plane",
         "object_to":"train","start_seconds":5,"duration_seconds":0.6}])
    assert r["transition_count"]==2
    assert [p["phase"] for p in r["transitions"][0]["phases"]]==[
        "close_in","morph","open_out"]
    assert sum(p["frames"] for p in r["transitions"][0]["phases"])==27

def test_payoff_silence_plan():
    from film_pipeline import payoff_silence_plan
    secs=[{"name":"intro","start_seconds":0,"end_seconds":4.6,"lufs":-20},
          {"name":"silence","start_seconds":4.6,"end_seconds":5.0,"lufs":-60},
          {"name":"payoff","start_seconds":5.0,"end_seconds":8,"lufs":-14},
          {"name":"outro","start_seconds":8,"end_seconds":10,"lufs":-18}]
    r=payoff_silence_plan(10,5.0,secs)
    assert r["silence_start_seconds"]==4.6 and r["loudest_section"]=="payoff"

def test_morph_and_payoff_reject_bad():
    from film_pipeline import (shape_morph_transition_plan,
                               payoff_silence_plan)
    secs=[{"name":"a","start_seconds":0,"end_seconds":10,"lufs":-14}]
    for fn in (lambda: shape_morph_transition_plan([]),
               lambda: shape_morph_transition_plan([
                   {"from_world":"x","to_world":"x","object_from":"a",
                    "object_to":"b","start_seconds":0,
                    "duration_seconds":1}]),
               lambda: shape_morph_transition_plan([
                   {"from_world":"x","to_world":"y","object_from":"a",
                    "object_to":"b","start_seconds":0,
                    "duration_seconds":0.1}]),
               lambda: payoff_silence_plan(10,5.0,secs),
               lambda: payoff_silence_plan(10,0.2,secs),
               lambda: payoff_silence_plan(10,5.0,[])):
        try:
            fn(); raise AssertionError("bad morph/payoff plan")
        except ValueError: pass



def test_directional_sprite_bake_plan():
    from film_pipeline import directional_sprite_bake_plan
    r=directional_sprite_bake_plan(8,8,128,1.0)
    assert r["cell_count"]==64 and r["sheet_width_px"]==1024
    assert [d["name"] for d in r["directions"]]==[
        "s","se","e","ne","n","nw","w","sw"]
    assert r["sample_times_seconds"][-1]==0.875  # endpoint skipped
    assert r["in_place"] and r["endpoint_skipped_for_loop"]

def test_framing_lock_plan():
    from film_pipeline import framing_lock_plan
    r=framing_lock_plan([[-0.5,0,0.5,1.8],[-0.7,0,0.6,1.6]],128)
    assert r["union_bbox"]==[-0.7,0.0,0.6,1.8]
    assert r["fitted_height_px"]==128.0
    assert r["pivot_pixel"]==[64.0,128.0]
    assert r["one_scale_for_all_frames"]

def test_sprite_bake_and_framing_reject_bad():
    from film_pipeline import (directional_sprite_bake_plan,
                               framing_lock_plan)
    for fn in (lambda: directional_sprite_bake_plan(7),
               lambda: directional_sprite_bake_plan(32,8),  # 256>192
               lambda: directional_sprite_bake_plan(
                   keep_position_tracks=True),
               lambda: directional_sprite_bake_plan(cell_px=100),
               lambda: framing_lock_plan([]),
               lambda: framing_lock_plan([[0,0,0,1]]),
               lambda: framing_lock_plan([[0,0,1,1]],
                                         lighting_lock="none"),
               lambda: framing_lock_plan([[0,0,1,1]],
                                         preview_first=False)):
        try:
            fn(); raise AssertionError("bad sprite bake plan")
        except ValueError: pass



def test_storyboard_sheet_plan():
    from film_pipeline import storyboard_sheet_plan
    r=storyboard_sheet_plan(12,[
        {"start_seconds":0,"end_seconds":5,"transcript":"hello",
         "audio_cue":"speech"},
        {"start_seconds":5,"end_seconds":9,"transcript":"",
         "audio_cue":"music"},
        {"start_seconds":9,"end_seconds":12,"transcript":"bye",
         "audio_cue":"speech"}],columns=2)
    assert r["cell_count"]==3 and r["rows"]==2
    assert [c["cell"] for c in r["cells"]]==[1,2,3]
    assert r["cells"][1]["mid_seconds"]==7.0
    assert r["one_image"] and r["numbered"]

def test_storyboard_zoom_plan():
    from film_pipeline import storyboard_zoom_plan
    r=storyboard_zoom_plan(12,5,9,[5.5,6.5,8.0],
                           transcript="singing",audio_cue="speech")
    assert r["frame_count"]==3 and r["window_seconds"]==4.0
    assert r["frames"][0]["offset_seconds"]==0.5

def test_storyboard_sheet_and_zoom_reject_bad():
    from film_pipeline import (storyboard_sheet_plan,
                               storyboard_zoom_plan)
    scene={"start_seconds":0,"end_seconds":5,"transcript":"",
           "audio_cue":"speech"}
    for fn in (lambda: storyboard_sheet_plan(12,[]),
               lambda: storyboard_sheet_plan(12,[scene]),
               lambda: storyboard_sheet_plan(4,[{**scene,
                   "transcript":"x"}]),
               lambda: storyboard_sheet_plan(12,[{**scene,
                   "transcript":"x","audio_cue":"loud"}]),
               lambda: storyboard_zoom_plan(12,9,5,[6]),
               lambda: storyboard_zoom_plan(12,5,9,[4.0]),
               lambda: storyboard_zoom_plan(12,5,9,[6,6]),
               lambda: storyboard_zoom_plan(12,5,9,[6],
                   transcript="",audio_cue="speech")):
        try:
            fn(); raise AssertionError("bad storyboard plan")
        except ValueError: pass


def test_zero_asset_film_plan():
    from film_pipeline import zero_asset_film_plan
    shots=[{"name":f"s{i}","beats":4,"shot_type":"wide"}
           for i in range(16)]
    r=zero_asset_film_plan("butterfly",shots)
    assert r["total_seconds"]==32.0 and r["total_frames"]==768
    assert r["shots"][1]["start_frame"]==48
    assert r["zero_media_assets"] and r["shot_count"]==16

def test_reference_film_target_plan():
    from film_pipeline import reference_film_target_plan
    ref={"shots":17,"duration_seconds":32,"bpm":120,"fps":24,
         "width":1080,"height":1920}
    r=reference_film_target_plan({**ref,"shots":16},ref)
    assert r["within_target"] and r["mismatches"]==[]
    r2=reference_film_target_plan({**ref,"fps":30},ref)
    assert not r2["within_target"] and r2["mismatches"]==["fps"]

def test_zero_asset_and_reference_reject_bad():
    from film_pipeline import (zero_asset_film_plan,
                               reference_film_target_plan)
    shot={"name":"a","beats":8,"shot_type":"wide"}
    ref={"shots":17,"duration_seconds":32,"bpm":120,"fps":24,
         "width":1080,"height":1920}
    for fn in (lambda: zero_asset_film_plan("x",[shot]*4,
                   media_assets=["a.png"]),
               lambda: zero_asset_film_plan("x",[shot]*4,
                   mode="retro"),
               lambda: zero_asset_film_plan("x",[shot]*4,
                   planning_docs=("a","b")),
               lambda: zero_asset_film_plan("x",[shot]*4,
                   mode="photo_doodle"),
               lambda: zero_asset_film_plan("x",
                   [{**shot,"beats":0.3}]*40),
               lambda: zero_asset_film_plan("x",[shot]*4,
                   outputs=("mp4",)),
               lambda: reference_film_target_plan({"shots":1},ref),
               lambda: reference_film_target_plan(ref,ref,
                   bpm_tolerance=1.5)):
        try:
            fn(); raise AssertionError("bad procedural film plan")
        except ValueError: pass



def test_axis_camera_plan():
    from film_pipeline import axis_camera_plan
    r=axis_camera_plan((0,0),(10,0),[
        {"name":"wide","position":(5,-8)},
        {"name":"close","position":(2,-3)},
        {"name":"reverse","position":(5,8),
         "intentional_crossing":True}])
    assert r["stays_on_axis_side"] and r["axis_crossings"]==[]
    assert r["allowed_crossings"]==["reverse"]
    assert r["cameras"][0]["compass"]=="N"
    r2=axis_camera_plan((0,0),(10,0),[
        {"name":"a","position":(5,-8)},
        {"name":"b","position":(5,8)}])
    assert r2["axis_crossings"]==["b"] and not r2["stays_on_axis_side"]

def test_continuity_reference_plan():
    from film_pipeline import continuity_reference_plan
    refs={"girl":"refs/girl.png","boy":"refs/boy.png",
          "street":"refs/street.png"}
    r=continuity_reference_plan([
        {"name":"s1","entities":["girl","street"]},
        {"name":"s2","entities":["girl","boy"],
         "reference_overrides":{"boy":"refs/boy-coat.png"},
         "intentional_change":["boy"]}],refs)
    assert r["consistent"] and len(r["intentional_changes"])==1
    r2=continuity_reference_plan([
        {"name":"s1","entities":["girl","cat"],
         "reference_overrides":{"girl":"refs/other.png"}}],refs)
    assert not r2["consistent"] and len(r2["missing"])==1
    assert len(r2["mismatches"])==1

def test_axis_and_continuity_reject_bad():
    from film_pipeline import (axis_camera_plan,
                               continuity_reference_plan)
    cam={"name":"a","position":(5,-8)}
    for fn in (lambda: axis_camera_plan((0,0),(0,0),[cam]),
               lambda: axis_camera_plan((0,0),(10,0),
                   [{"name":"on","position":(5,0)}]),
               lambda: axis_camera_plan((0,0),(10,0),[cam,cam]),
               lambda: axis_camera_plan((0,0),(10,0),[cam],
                   fov_degrees=200),
               lambda: continuity_reference_plan([],{"a":"x.png"}),
               lambda: continuity_reference_plan(
                   [{"name":"s","entities":["a"]}],
                   {"a":"https://example.com/a.png"}),
               lambda: continuity_reference_plan(
                   [{"name":"s","entities":["a"],
                     "reference_overrides":{"b":"y.png"}}],
                   {"a":"x.png"})):
        try:
            fn(); raise AssertionError("bad axis/continuity plan")
        except ValueError: pass


def test_shot_sheet_plan():
    from film_pipeline import shot_sheet_plan
    r=shot_sheet_plan("roof rain",[
        {"name":"hold","seconds":3,"drawings":3,
         "hexes":["#101828"],"fast_elements":["rain"]},
        {"name":"sakuga","seconds":2,"drawings":24,"sakuga":True,
         "hexes":["#101828","#e8dcc3"],"dialogue":"stay"},
        {"name":"end","seconds":3,"drawings":2,
         "hexes":["#e8dcc3"]}],
        ["#101828","#E8DCC3"],dialogue="stay")
    assert r["total_seconds"]==8 and r["sakuga_shot"]=="sakuga"
    assert r["shots"][1]["start"]==3 and not r["video_model"]

def test_film_manifest_timeline_plan():
    from film_pipeline import film_manifest_timeline_plan
    r=film_manifest_timeline_plan([
        {"name":"a","seconds":30,"source":"scenes/a.html"},
        {"name":"b","seconds":30,"source":"scenes/b.html"}])
    assert r["total_frames"]==1440 and r["total_seconds"]==60
    assert r["scenes"][1]["start_frame"]==720 and r["silent_output"]
    assert r["stages"]==["demo","preview","render","assemble"]

def test_shot_sheet_and_manifest_reject_bad():
    from film_pipeline import (shot_sheet_plan,
                               film_manifest_timeline_plan)
    base=[{"name":"a","seconds":8,"drawings":3,"sakuga":True,
           "hexes":["#101828"]}]
    for fn in (lambda: shot_sheet_plan("x",base,["#101828"],
                   aspect="4:3"),
               lambda: shot_sheet_plan("x",[
                   dict(base[0],seconds=7)],["#101828"]),
               lambda: shot_sheet_plan("x",[
                   dict(base[0],hexes=["#ffffff"])],["#101828"]),
               lambda: shot_sheet_plan("x",[
                   dict(base[0],dialogue="changed")],
                   ["#101828"],dialogue="stay"),
               lambda: shot_sheet_plan("x",[
                   {"name":"a","seconds":4,"drawings":9,
                    "hexes":["#101828"]},
                   {"name":"b","seconds":4,"sakuga":True,
                    "hexes":["#101828"]}],["#101828"]),
               lambda: film_manifest_timeline_plan([]),
               lambda: film_manifest_timeline_plan([
                   {"name":"a","seconds":1,
                    "source":"https://example.com/a.html"}]),
               lambda: film_manifest_timeline_plan([
                   {"name":"a","seconds":0.1,
                    "source":"scenes/a.html"}])):
        try:
            fn(); raise AssertionError("bad shot sheet/manifest")
        except ValueError: pass


def test_clip_candidate_plan():
    from film_pipeline import clip_candidate_plan
    s=[{"start":i*10,"end":i*10+9,"text":f"s{i}.",
        "score":(5 if i in (2,3) else 1),"hook":i==2}
       for i in range(8)]
    r=clip_candidate_plan(s,min_seconds=20,max_seconds=30,top_n=2)
    assert r["clip_count"]==2 and r["whole_sentences_only"]
    assert any(c["first"]==2 and c["hook_first"] for c in r["clips"])
    assert all(20<=c["seconds"]<=30 for c in r["clips"])
    assert r["clips"][0]["file"]=="clip_01.mp4"
    a,b=r["clips"]; assert a["end"]<=b["start"] or b["end"]<=a["start"]

def test_vertical_clip_layout_plan():
    from film_pipeline import vertical_clip_layout_plan
    r=vertical_clip_layout_plan("auto",1920,1080)
    assert (r["width"],r["height"],r["layout"])==(1080,1920,"crop")
    assert r["crop"]["width"]==607 and r["caption_words_max"]==3
    f=vertical_clip_layout_plan("face",1920,1080,face_center_x=100)
    assert f["crop"]["x"]==0
    assert vertical_clip_layout_plan("blur")["background"]=="blurred_source_fill"
    assert vertical_clip_layout_plan("audiogram")["waveform"]

def test_clip_and_layout_reject_bad():
    from film_pipeline import (clip_candidate_plan,
                               vertical_clip_layout_plan)
    s=[{"start":0,"end":9,"text":"a."}]
    for fn in (lambda: clip_candidate_plan([]),
               lambda: clip_candidate_plan(s,min_seconds=20),
               lambda: clip_candidate_plan(s,min_seconds=30,max_seconds=20),
               lambda: clip_candidate_plan(
                   [{"start":5,"end":5,"text":"x."}]),
               lambda: vertical_clip_layout_plan("zoom"),
               lambda: vertical_clip_layout_plan("face"),
               lambda: vertical_clip_layout_plan("crop",caption_words=4),
               lambda: vertical_clip_layout_plan(
                   "face",face_center_x=9999)):
        try:
            fn(); raise AssertionError("bad clip/layout plan")
        except ValueError: pass


def test_retime_segment_plan():
    from film_pipeline import retime_segment_plan
    r=retime_segment_plan([
        {"mode":"normal","source_start":0,"source_end":4,"speed":2},
        {"mode":"freeze","source_start":4,"freeze_seconds":1.5},
        {"mode":"ramp","source_start":4,"source_end":10,
         "speed_start":1,"speed_end":3},
        {"mode":"reverse","source_start":10,"source_end":13,"speed":1.5}])
    assert [x["output_seconds"] for x in r["segments"]]==[2.0,1.5,3.0,2.0]
    assert r["output_seconds"]==8.5 and r["output_frames"]==255
    assert r["segments"][3]["reverse"] and r["ramp_model"]=="mean_speed"

def test_pip_chroma_plan():
    from film_pipeline import pip_chroma_plan
    r=pip_chroma_plan([
        {"name":"face","kind":"pip","x":700,"y":1400,"width":320,
         "height":400,"z":2},
        {"name":"hero","kind":"chroma","x":0,"y":0,"width":1080,
         "height":1200,"z":1,"key_colour":"#00B140","similarity":0.2}])
    assert [o["name"] for o in r["overlays"]]==["hero","face"]
    assert r["overlays"][0]["key_colour"]=="#00b140"
    assert 0<r["overlays"][1]["area_fraction"]<0.1

def test_retime_and_pip_reject_bad():
    from film_pipeline import retime_segment_plan, pip_chroma_plan
    for fn in (lambda: retime_segment_plan([]),
               lambda: retime_segment_plan([{"mode":"warp",
                   "source_start":0,"source_end":1}]),
               lambda: retime_segment_plan([{"mode":"freeze",
                   "source_start":0}]),
               lambda: retime_segment_plan([{"mode":"ramp",
                   "source_start":0,"source_end":2,
                   "speed_start":1,"speed_end":1}]),
               lambda: retime_segment_plan([{"mode":"normal",
                   "source_start":2,"source_end":1}]),
               lambda: pip_chroma_plan([]),
               lambda: pip_chroma_plan([{"name":"a","x":900,"y":0,
                   "width":400,"height":400,"z":1}]),
               lambda: pip_chroma_plan([{"name":"a","kind":"chroma",
                   "x":0,"y":0,"width":100,"height":100,"z":1}]),
               lambda: pip_chroma_plan([
                   {"name":"a","x":0,"y":0,"width":100,"height":100,"z":1},
                   {"name":"b","x":0,"y":0,"width":100,"height":100,"z":1}])):
        try:
            fn(); raise AssertionError("bad retime/pip plan")
        except ValueError: pass



def test_editable_code_artifact_plan():
    from film_pipeline import editable_code_artifact_plan
    r=editable_code_artifact_plan([
        {"name":"open","duration_seconds":3,"params":{"bg":"#111111"}},
        {"name":"close","duration_seconds":2,"params":{"bg":"#222222"}}],
        tweaks=[{"scene":"open","param":"bg","value":"#333333"}])
    assert r["total_seconds"]==5 and r["regenerated_scenes"]==0
    assert r["scenes"][0]["version"]==2 and r["scenes"][1]["version"]==1
    assert r["scenes"][0]["params"]["bg"]=="#333333"

def test_rerender_variant_plan():
    from film_pipeline import rerender_variant_plan
    r=rerender_variant_plan(6,[
        {"name":"master","fps":30,"width":1080,"height":1920},
        {"name":"smooth","fps":60,"width":1080,"height":1920},
        {"name":"comp","fps":24,"width":1080,"height":1920,"alpha":True}])
    assert [v["frames"] for v in r["variants"]]==[180,360,144]
    assert r["variants"][2]["background"]=="transparent"
    assert not r["content_reapproved"]

def test_editable_and_rerender_reject_bad():
    from film_pipeline import (editable_code_artifact_plan,
                               rerender_variant_plan)
    for fn in (lambda: editable_code_artifact_plan([]),
               lambda: editable_code_artifact_plan(
                   [{"name":"a","duration_seconds":1,"params":{}}],
                   tweaks=[{"scene":"a","param":"x","value":1}]),
               lambda: editable_code_artifact_plan(
                   [{"name":"a","duration_seconds":0}]),
               lambda: rerender_variant_plan(0,[{"name":"a","fps":30,
                   "width":100,"height":100}]),
               lambda: rerender_variant_plan(1.5,[{"name":"a","fps":25,
                   "width":100,"height":100}]),
               lambda: rerender_variant_plan(2,[{"name":"a","fps":30,
                   "width":101,"height":100}]),
               lambda: rerender_variant_plan(2,[])):
        try:
            fn(); raise AssertionError("bad editable/rerender plan")
        except ValueError: pass



def test_beat_map_still_plan():
    from film_pipeline import beat_map_still_plan
    r=beat_map_still_plan([{"name":"hook","duration_seconds":2},
        {"name":"payoff","duration_seconds":1}],fps=30)
    assert r["total_seconds"]==3 and r["total_frames"]==90
    assert r["still_frames"]==[30,75] and r["render_gated_on_stills"]
    assert all(b["cut_on_beat"] for b in r["beats"])

def test_sfx_peak_align_plan():
    from film_pipeline import sfx_peak_align_plan
    r=sfx_peak_align_plan([{"name":"whoosh","hit_seconds":2.0,
        "peak_offset_seconds":0.25},{"name":"hit","hit_seconds":1.0,
        "peak_offset_seconds":0.0}])
    assert [c["name"] for c in r["cues"]]==["hit","whoosh"]
    assert r["cues"][1]["start_seconds"]==1.75
    assert r["cues"][1]["start_sample"]==84000
    assert r["cues"][1]["hit_sample"]==96000 and r["peak_aligned"]

def test_beat_map_and_sfx_reject_bad():
    from film_pipeline import beat_map_still_plan, sfx_peak_align_plan
    for fn in (lambda: beat_map_still_plan([]),
               lambda: beat_map_still_plan(
                   [{"name":"a","duration_seconds":0}]),
               lambda: beat_map_still_plan(
                   [{"name":"a","duration_seconds":0.05}],fps=30),
               lambda: beat_map_still_plan(
                   [{"name":"a","duration_seconds":1}],fps=0),
               lambda: sfx_peak_align_plan([]),
               lambda: sfx_peak_align_plan(
                   [{"name":"a","hit_seconds":0.1,
                     "peak_offset_seconds":0.5}]),
               lambda: sfx_peak_align_plan(
                   [{"name":"a","hit_seconds":-1,
                     "peak_offset_seconds":0}]),
               lambda: sfx_peak_align_plan(
                   [{"name":"a","hit_seconds":1,
                     "peak_offset_seconds":0}],sample_rate=0)):
        try:
            fn(); raise AssertionError("bad beat-map/sfx plan")
        except ValueError: pass

def test_ffmpeg_tool_contract_plan():
    from film_pipeline import ffmpeg_tool_contract_plan
    r=ffmpeg_tool_contract_plan([
        {"name":"cut","inputs":["source","range"],"outputs":["clip"],
         "checks":["duration","streams"]},
        {"name":"captions","inputs":["clip","cues"],"outputs":["captioned"],
         "checks":["safe_area"]}])
    assert r["tool_count"]==2 and r["machine_readable"]
    assert r["contract_version"]==1 and r["local_only"]
    assert all(t["local_only"] for t in r["tools"])

def test_edit_review_sheet_plan():
    from film_pipeline import edit_review_sheet_plan
    r=edit_review_sheet_plan(["a.mp4"],[
        {"name":"cut","duration_seconds":2,
         "checks":[{"name":"duration","passed":True}]},
        {"name":"caption","duration_seconds":1,
         "checks":[{"name":"safe_area","passed":False}]}])
    assert r["total_seconds"]==3 and r["steps"][1]["start_seconds"]==2
    assert r["result"]["safe_area"]=={"x":64,"y":64,"width":952,"height":1792}
    assert r["failed_checks"]==["caption:safe_area"]
    assert r["delivery_blocked"] and not r["ok"]

def test_ffmpeg_contract_and_review_reject_bad():
    from film_pipeline import ffmpeg_tool_contract_plan, edit_review_sheet_plan
    tool={"name":"cut","inputs":["a"],"outputs":["b"],"checks":["c"]}
    for fn in (lambda: ffmpeg_tool_contract_plan([]),
               lambda: ffmpeg_tool_contract_plan([tool,tool]),
               lambda: ffmpeg_tool_contract_plan([{**tool,"api_key":True}]),
               lambda: ffmpeg_tool_contract_plan([{**tool,"checks":[]}]),
               lambda: ffmpeg_tool_contract_plan([tool],contract_version=0),
               lambda: edit_review_sheet_plan([],[{"name":"a",
                   "duration_seconds":1,"checks":[{"name":"c","passed":True}]}]),
               lambda: edit_review_sheet_plan(["a"],[]),
               lambda: edit_review_sheet_plan(["a"],[{"name":"a",
                   "duration_seconds":1,"checks":[]}]),
               lambda: edit_review_sheet_plan(["a"],[{"name":"a",
                   "duration_seconds":1,"checks":[{"name":"c","passed":"yes"}]}]),
               lambda: edit_review_sheet_plan(["a"],[{"name":"a",
                   "duration_seconds":1,"checks":[{"name":"c","passed":True}]}],
                   safe_margin_px=600)):
        try:
            fn(); raise AssertionError("bad contract/review plan")
        except ValueError: pass


def test_role_layer_edit_plan():
    from film_pipeline import role_layer_edit_plan
    r=role_layer_edit_plan([
        {"role":"intent","tool":"notes"},
        {"role":"mechanical","tool":"ffmpeg"},
        {"role":"visual","tool":"code"}])
    assert [s["role"] for s in r["stages"]]==["intent","mechanical","visual"]
    assert r["local_only"] and not r["paid_routes"] and r["source_kept"]

def test_notes_driven_edit_plan():
    from film_pipeline import notes_driven_edit_plan
    r=notes_driven_edit_plan([{"id":"n1"},{"id":"n2"}],[
        {"action":"cut intro","note_id":"n1"},
        {"action":"caption hook","note_id":"n2"}])
    assert r["decision_count"]==2 and r["notes_unchanged"]
    assert all(d["traced"] for d in r["decisions"])

def test_role_notes_reject_bad():
    from film_pipeline import role_layer_edit_plan, notes_driven_edit_plan
    good=[{"role":"intent","tool":"notes"},
          {"role":"mechanical","tool":"ffmpeg"},
          {"role":"visual","tool":"code"}]
    for fn in (lambda: role_layer_edit_plan([]),
               lambda: role_layer_edit_plan(good[::-1]),
               lambda: role_layer_edit_plan(
                   [{**good[0],"tool":"ffmpeg"}]+good[1:]),
               lambda: role_layer_edit_plan(
                   good[:2]+[{**good[2],"upload":True}]),
               lambda: notes_driven_edit_plan([],[{"action":"x","note_id":"n"}]),
               lambda: notes_driven_edit_plan([{"id":"n"},{"id":"n"}],
                   [{"action":"x","note_id":"n"}]),
               lambda: notes_driven_edit_plan([{"id":"n"}],
                   [{"action":"x","note_id":"missing"}]),
               lambda: notes_driven_edit_plan([{"id":"n"}],[])):
        try:
            fn(); raise AssertionError("bad role/notes plan")
        except ValueError: pass


def test_tile_repeat_plan():
    from film_pipeline import tile_repeat_plan
    r=tile_repeat_plan(128,96,32,32)
    assert r["repeats_x"]==4 and r["repeats_y"]==3 and r["tile_count"]==12
    assert r["seamless"] and len(r["neighbour_offsets"])==9
    assert [0,0] in r["neighbour_offsets"] and r["wrap_modulo"]==[32,32]

def test_sprite_sheet_export_plan():
    from film_pipeline import sprite_sheet_export_plan
    r=sprite_sheet_export_plan(
        [{"name":"idle","hold_frames":2},{"name":"step"},{"name":"land"}],
        64,64,columns=2,fps=12,padding=2)
    assert r["rows"]==2 and r["sheet_width"]==134 and r["sheet_height"]==134
    assert r["frames"][2]["x"]==2 and r["frames"][2]["y"]==68
    assert r["total_hold_frames"]==4 and r["duration_seconds"]==round(4/12,6)
    assert r["frames"][1]["sequence_name"]=="frame_0001.png"

def test_tile_sprite_reject_bad():
    from film_pipeline import tile_repeat_plan, sprite_sheet_export_plan
    for fn in (lambda: tile_repeat_plan(100,96,32,32),
               lambda: tile_repeat_plan(64,64,128,32),
               lambda: tile_repeat_plan(0,64,32,32),
               lambda: sprite_sheet_export_plan([],64,64,2),
               lambda: sprite_sheet_export_plan([{"name":""}],64,64,2),
               lambda: sprite_sheet_export_plan(
                   [{"name":"a","hold_frames":0}],64,64,2),
               lambda: sprite_sheet_export_plan([{"name":"a"}],64,64,0),
               lambda: sprite_sheet_export_plan([{"name":"a"}],64,64,2,fps=0)):
        try:
            fn(); raise AssertionError("bad tile/sprite plan")
        except ValueError: pass


def test_edit_lease_plan():
    from film_pipeline import edit_lease_plan
    r=edit_lease_plan("agent",10,20,[{"id":"c1","at":10},{"id":"c2","at":19.5}],base_revision=3)
    assert [c["revision"] for c in r["commands"]]==[4,5]
    assert r["final_revision"]==5 and r["single_holder"] and r["local_only"]

def test_dry_run_edit_plan():
    from film_pipeline import dry_run_edit_plan
    r=dry_run_edit_plan(2,[{"id":"a","expected_revision":2,"dry_run":True,"undo":True},
                           {"id":"b","expected_revision":3,"dry_run":True,"undo":True}])
    assert r["final_revision"]==4 and r["preview_before_apply"]
    assert all(not s["mutated_during_preview"] and s["undo"] for s in r["steps"])

def test_lease_dry_run_reject_bad():
    from film_pipeline import edit_lease_plan, dry_run_edit_plan
    for fn in (lambda: edit_lease_plan("",0,1,[{"id":"a","at":0}]),
               lambda: edit_lease_plan("a",5,5,[{"id":"x","at":5}]),
               lambda: edit_lease_plan("a",0,10,[{"id":"x","at":10}]),
               lambda: edit_lease_plan("a",0,10,[{"id":"x","at":1,"holder":"b"}]),
               lambda: edit_lease_plan("a",0,10,[]),
               lambda: dry_run_edit_plan(0,[]),
               lambda: dry_run_edit_plan(0,[{"id":"x","expected_revision":1,"dry_run":True,"undo":True}]),
               lambda: dry_run_edit_plan(0,[{"id":"x","expected_revision":0,"undo":True}]),
               lambda: dry_run_edit_plan(0,[{"id":"x","expected_revision":0,"dry_run":True}])):
        try:
            fn(); raise AssertionError("bad lease/dry-run plan")
        except ValueError: pass


def test_ik_pose_frame_plan():
    from film_pipeline import ik_pose_frame_plan
    r=ik_pose_frame_plan(
        [{"joints":{"hip":[0,10],"knee":[0,0],"foot":[10,0]}},
         {"joints":{"hip":[6,8],"knee":[0,0],"foot":[10,0]}}],
        [{"a":"hip","b":"knee","length":10},{"a":"knee","b":"foot","length":10}],
        pinned=["foot"])
    assert r["frame_count"]==2 and r["lengths_preserved"] and r["pinned"]==["foot"]
    assert r["frames"][0]["onion_next"]==1 and r["frames"][1]["onion_prev"]==0
    assert r["frames"][1]["onion_next"] is None

def test_legacy_project_import_plan():
    from film_pipeline import legacy_project_import_plan
    r=legacy_project_import_plan([{"name":"fight.piv","figures":2,"frames":48},
                                  {"name":"walk.STK","figures":1,"frames":24}])
    assert r["file_count"]==2 and r["total_frames"]==72 and r["total_figures"]==3
    assert r["formats"]==["piv","stk"] and r["local_only"]

def test_ik_legacy_reject_bad():
    from film_pipeline import ik_pose_frame_plan, legacy_project_import_plan
    segs=[{"a":"hip","b":"knee","length":10}]
    for fn in (lambda: ik_pose_frame_plan([{"joints":{"hip":[0,10],"knee":[0,0]}}],segs),
               lambda: ik_pose_frame_plan(
                   [{"joints":{"hip":[0,10],"knee":[0,0]}},
                    {"joints":{"hip":[0,9],"knee":[0,0]}}],segs),
               lambda: ik_pose_frame_plan(
                   [{"joints":{"hip":[0,10],"knee":[0,0]}},
                    {"joints":{"hip":[6,8],"knee":[1,0]}}],segs,pinned=["knee"]),
               lambda: legacy_project_import_plan([]),
               lambda: legacy_project_import_plan([{"name":"x.mp4"}]),
               lambda: legacy_project_import_plan([{"name":"https://e/x.piv"}]),
               lambda: legacy_project_import_plan([{"name":"a.piv"},{"name":"a.piv"}])):
        try:
            fn(); raise AssertionError("bad ik/legacy plan")
        except ValueError: pass


def test_whiteboard_drawon_plan():
    from film_pipeline import whiteboard_drawon_plan
    r=whiteboard_drawon_plan([
        {"id":"a","duration":4,"elements":[{"id":"sun","entrance":"draw","at":0,"seconds":2}],
         "voiceover":{"trim_in":1,"trim_out":4}},
        {"id":"b","duration":2,"transition":"crossfade","transition_seconds":0.5,
         "elements":[{"id":"txt","entrance":"pop","at":0.5,"seconds":0.5}]}])
    assert r["total_seconds"]==6 and r["width"]==1080 and r["scene_count"]==2
    assert r["scenes"][1]["start"]==4 and r["scenes"][0]["elements"][0]["stroke_by_stroke"]

def test_project_recovery_plan():
    from film_pipeline import project_recovery_plan
    r=project_recovery_plan(
        [{"id":"s1","revision":3,"at":10},{"id":"s2","revision":5,"at":20,"valid":False},
         {"id":"s3","revision":4,"at":15}],2,4,
        template_insert={"template":"title","new_scene_id":"scene-9"},
        existing_scene_ids=["scene-1"])
    assert r["recovery"]["id"]=="s3" and r["unsaved_changes"] and r["close_requires_prompt"]
    assert r["template_insert"]["overwrites"] is False

def test_whiteboard_recovery_reject_bad():
    from film_pipeline import whiteboard_drawon_plan, project_recovery_plan
    for fn in (lambda: whiteboard_drawon_plan([]),
               lambda: whiteboard_drawon_plan([{"id":"a","duration":2,"elements":[{"id":"e","entrance":"spin","seconds":1}]}]),
               lambda: whiteboard_drawon_plan([{"id":"a","duration":2,"elements":[{"id":"e","at":1.5,"seconds":1}]}]),
               lambda: whiteboard_drawon_plan([{"id":"a","duration":2,"transition":"cut","transition_seconds":1,"elements":[{"id":"e","seconds":1}]}]),
               lambda: project_recovery_plan([],3,2),
               lambda: project_recovery_plan([{"id":"s","revision":1,"at":0},{"id":"s","revision":2,"at":1}],0,0),
               lambda: project_recovery_plan([],0,0,template_insert={"template":"t","new_scene_id":"x"},existing_scene_ids=["x"])):
        try:
            fn(); raise AssertionError("bad whiteboard/recovery plan")
        except ValueError: pass


def test_subtitle_cue_qc_plan():
    from film_pipeline import subtitle_cue_qc_plan
    r=subtitle_cue_qc_plan([
        {"id":"a","text":"hello world","start":0,"end":2,
         "words":[{"word":"hello","start":0,"end":1}]},
        {"id":"b","text":"x"*50,"start":1.5,"end":2.0}])
    assert r["cue_count"]==2 and r["cues"][0]["warnings"]==[]
    assert set(r["cues"][1]["warnings"])>={"too_fast","too_short","overlap"}
    assert r["warned_cues"]==["b"] and r["word_timings_in_json"]

def test_local_transcribe_model_plan():
    from film_pipeline import local_transcribe_model_plan
    r=local_transcribe_model_plan([
        {"name":"tiny","ram_gb":1,"quality":1},
        {"name":"large","ram_gb":6,"quality":5},
        {"name":"huge","ram_gb":20,"quality":9}],8,downloaded=["tiny"])
    assert r["chosen"]=="large" and r["chosen_mark"]=="runs_well"
    assert r["models"][2]["mark"]=="not_recommended"
    assert r["offline_after_download"] and not r["telemetry"]
    assert not r["transcript_in_logs"]

def test_subtitle_transcribe_reject_bad():
    from film_pipeline import subtitle_cue_qc_plan, local_transcribe_model_plan
    for fn in (lambda: subtitle_cue_qc_plan([]),
               lambda: subtitle_cue_qc_plan([{"id":"a","text":"x","start":2,"end":1}]),
               lambda: subtitle_cue_qc_plan([{"id":"a","text":"x","start":0,"end":1,
                   "words":[{"word":"x","start":0,"end":2}]}]),
               lambda: subtitle_cue_qc_plan([{"id":"a","text":"x","start":0,"end":1}],exports=["pdf"]),
               lambda: local_transcribe_model_plan([],8),
               lambda: local_transcribe_model_plan([{"name":"m","ram_gb":99,"quality":1}],8),
               lambda: local_transcribe_model_plan([{"name":"m","ram_gb":1,"quality":1}],0)):
        try:
            fn(); raise AssertionError("bad subtitle/transcribe plan")
        except ValueError: pass


def test_repeated_take_cut_plan():
    from film_pipeline import repeated_take_cut_plan
    words=[{"word":w,"start":i*0.5,"end":i*0.5+0.4} for i,w in enumerate(
        "hello brave world hello brave world again".split())]
    words[-1]={"word":"again","start":5.0,"end":5.4}
    r=repeated_take_cut_plan(words)
    assert r["kept_words"]==["hello","brave","world","again"]
    assert {c["kind"] for c in r["cuts"]}>={"repeated_take","silence"}
    assert r["undoable_steps"]==r["cut_count"] and not r["generative_routes"]

def test_nle_handoff_plan():
    from film_pipeline import nle_handoff_plan
    clips=[{"id":"a","source":"talk.mp4","source_start":2,"source_end":5},
           {"id":"b","source":"talk.mp4","source_start":8,"source_end":9}]
    caps=[{"text":"hi","start":0,"end":1}]
    r=nle_handoff_plan(clips,captions=caps)
    assert r["version"]=="1.10" and r["total_seconds"]==4
    assert r["clips"][1]["timeline_start"]==3 and r["captions_embedded"]
    x=nle_handoff_plan(clips,export_format="xmeml",captions=caps)
    assert x["caption_sidecar"]=="captions.srt" and x["opens_in"]==["Premiere Pro"]

def test_repeated_handoff_reject_bad():
    from film_pipeline import repeated_take_cut_plan, nle_handoff_plan
    for fn in (lambda: repeated_take_cut_plan([]),
               lambda: repeated_take_cut_plan(
                   [{"word":"a","start":0,"end":1},{"word":"b","start":0.5,"end":1.5}]),
               lambda: nle_handoff_plan([]),
               lambda: nle_handoff_plan(
                   [{"id":"a","source":"https://x/v.mp4","source_start":0,"source_end":1}]),
               lambda: nle_handoff_plan(
                   [{"id":"a","source":"v.mp4","source_start":0,"source_end":1}],
                   export_format="edl"),
               lambda: nle_handoff_plan(
                   [{"id":"a","source":"v.mp4","source_start":0,"source_end":1}],
                   captions=[{"text":"x","start":0,"end":2}])):
        try:
            fn(); raise AssertionError("bad repeated/handoff plan")
        except ValueError: pass


def test_highlight_score_plan():
    from film_pipeline import highlight_score_plan
    r=highlight_score_plan([
        {"id":"a","start":0,"end":30,"hook":9,"flow":8,"value":8},
        {"id":"b","start":10,"end":40,"hook":10,"flow":10,"value":10},
        {"id":"c","start":100,"end":105,"hook":10,"flow":10,"value":10},
        {"id":"d","start":200,"end":240,"hook":5,"flow":5,"value":5}],
        max_clips=2)
    assert [c["id"] for c in r["clips"]]==["b","d"]
    assert {x["id"]:x["reason"] for x in r["skipped"]}=={"a":"overlap","c":"duration"}
    assert r["clips"][0]["aspect"]=="9:16" and r["transcription"]=="local"

def test_conversational_edit_plan():
    from film_pipeline import conversational_edit_plan
    r=conversational_edit_plan("clip2",[
        {"tool":"zoom","at_seconds":5},
        {"tool":"music","asset":"assets/track.mp3","licence":"CC-BY",
         "credit":"Kevin MacLeod"},
        {"tool":"captions","params":{"size":"bigger"}}],
        style_preset={"name":"kinetic","captions":1,"pace":1,"zoom":1},
        duration_seconds=30)
    assert r["step_count"]==3 and r["undo"]=="whole_plan" and r["undo_steps"]==1
    assert r["style_preset"]["applied_together"]==["captions","pace","zoom"]
    assert r["credits"]==["Kevin MacLeod"] and not r["network_routes"]

def test_highlight_chat_reject_bad():
    from film_pipeline import highlight_score_plan, conversational_edit_plan
    for fn in (lambda: highlight_score_plan([]),
               lambda: highlight_score_plan([{"id":"a","start":0,"end":30,"hook":11,"flow":1,"value":1}]),
               lambda: highlight_score_plan([{"id":"a","start":0,"end":5,"hook":1,"flow":1,"value":1}]),
               lambda: conversational_edit_plan("",[{"tool":"zoom"}]),
               lambda: conversational_edit_plan("c",[{"tool":"generate"}]),
               lambda: conversational_edit_plan("c",[{"tool":"broll","asset":"https://x/v.mp4"}]),
               lambda: conversational_edit_plan("c",[{"tool":"music","asset":"m.mp3","licence":"CC-BY"}]),
               lambda: conversational_edit_plan("c",[{"tool":"zoom","at_seconds":99}],duration_seconds=30)):
        try:
            fn(); raise AssertionError("bad highlight/chat plan")
        except ValueError: pass


def test_acoustic_filler_cut_plan():
    from film_pipeline import acoustic_filler_cut_plan
    r=acoustic_filler_cut_plan([
        {"start":2.0,"end":2.4,"confidence":0.9},
        {"start":2.45,"end":2.7,"confidence":0.85},
        {"start":5.0,"end":5.3,"confidence":0.4},
        {"start":8.0,"end":8.5,"confidence":0.95,"intentional":True}])
    assert r["cut_count"]==1 and r["cuts"][0]["start"]==1.95
    assert r["cuts"][0]["end"]==2.75 and r["removed_seconds"]==0.8
    assert [k["reason"] for k in r["kept"]]==["low_confidence","intentional"]
    assert r["detection"]=="local_acoustic" and not r["network_routes"]

def test_camera_color_match_plan():
    from film_pipeline import camera_color_match_plan
    r=camera_color_match_plan([
        {"id":"a","mean_luma":0.5,"mean_rgb":[0.5,0.5,0.5]},
        {"id":"b","mean_luma":0.4,"mean_rgb":[0.4,0.5,0.6]},
        {"id":"c","mean_luma":0.1,"mean_rgb":[0.1,0.1,0.1]}],
        reference_id="a",style_look="warm")
    by={c["id"]:c for c in r["cameras"]}
    assert r["reference"]=="a" and by["a"]["gain"]==1.0
    assert by["b"]["gain"]==1.25 and by["b"]["within_bound"]
    assert r["flagged"]==["c"] and by["c"]["gain"]==1.25
    assert r["style_look"]=="warm" and r["look_applied_after_match"]

def test_filler_color_reject_bad():
    from film_pipeline import acoustic_filler_cut_plan, camera_color_match_plan
    for fn in (lambda: acoustic_filler_cut_plan([]),
               lambda: acoustic_filler_cut_plan([{"start":2,"end":1,"confidence":0.9}]),
               lambda: acoustic_filler_cut_plan([{"start":1,"end":2,"confidence":2}]),
               lambda: camera_color_match_plan([{"id":"a","mean_luma":0.5,"mean_rgb":[0.5]*3}]),
               lambda: camera_color_match_plan([
                   {"id":"a","mean_luma":0.5,"mean_rgb":[0.5]*3},
                   {"id":"a","mean_luma":0.4,"mean_rgb":[0.4]*3}]),
               lambda: camera_color_match_plan([
                   {"id":"a","mean_luma":0.5,"mean_rgb":[0.5]*3},
                   {"id":"b","mean_luma":0.4,"mean_rgb":[0.4]*3}],
                   reference_id="z")):
        try:
            fn(); raise AssertionError("bad filler/color plan")
        except ValueError: pass



def test_style_rules_plan():
    from film_pipeline import style_rules_plan
    r=style_rules_plan({"caption_size":42,"pace":"calm","zoom":1.0},
        preset={"pace":"fast","zoom":1.2},
        user_rules={"caption_size":56,"pace":"calm"})
    assert r["resolved"]=={"caption_size":56,"pace":"calm","zoom":1.2}
    assert r["sources"]["caption_size"]=="user"
    assert r["sources"]["zoom"]=="preset"
    assert [o["key"] for o in r["overridden"]]==["pace","zoom","caption_size","pace"]
    assert r["user_keys"]==["caption_size","pace"] and not r["network_routes"]

def test_inbox_drop_plan():
    from film_pipeline import inbox_drop_plan
    r=inbox_drop_plan(["talk.mp4","song.mp3","cover.png","notes.txt","clip.mov"],
        existing_outputs=["talk-edited.mp4"])
    assert r["job_count"]==2
    assert r["jobs"][0]["output"]=="talk-edited-2.mp4"
    assert r["jobs"][1]["output"]=="clip-edited.mp4"
    assert [s["kind"] for s in r["supporting"]]==["audio","image"]
    assert r["skipped"]==[{"file":"notes.txt","reason":"unsupported"}]
    assert not r["overwrite"] and r["local_only"]

def test_style_inbox_reject_bad():
    from film_pipeline import style_rules_plan, inbox_drop_plan
    for fn in (lambda: style_rules_plan({}),
               lambda: style_rules_plan({"a":1},user_rules={"bad-key":2}),
               lambda: style_rules_plan({"a":1},user_rules={"a":[1]}),
               lambda: style_rules_plan({"a":1},preset="fast"),
               lambda: inbox_drop_plan([]),
               lambda: inbox_drop_plan(["https://x/v.mp4"]),
               lambda: inbox_drop_plan(["/tmp/v.mp4"]),
               lambda: inbox_drop_plan(["a.mp4","a.mp4"]),
               lambda: inbox_drop_plan(["song.mp3"])):
        try:
            fn(); raise AssertionError("bad style/inbox plan")
        except ValueError: pass



def test_best_take_selection_plan():
    from film_pipeline import best_take_selection_plan
    r=best_take_selection_plan([
        {"id":"s1","takes":[
            {"id":"a","start":0,"end":4,"completeness":0.8,"fillers":0,"pauses":0},
            {"id":"b","start":5,"end":8,"completeness":1.0,"fillers":2,"pauses":1},
            {"id":"c","start":9,"end":12,"completeness":1.0,"fillers":0,"pauses":1}]},
        {"id":"s2","takes":[
            {"id":"d","start":20,"end":22.5,"completeness":1.0,"fillers":0,"pauses":0}]}])
    assert [k["take"] for k in r["kept"]]==["c","d"]
    assert r["kept"][1]["output_start"]==3.0 and r["total_seconds"]==5.5
    assert [d["take"] for d in r["discarded"]]==["b","a"]
    assert not r["network_routes"]

def test_face_safe_caption_plan():
    from film_pipeline import face_safe_caption_plan
    r=face_safe_caption_plan([
        {"id":"top","face":{"x":340,"y":200,"w":400,"h":500}},
        {"id":"low","face":{"x":340,"y":1200,"w":400,"h":500}},
        {"id":"huge","face":{"x":140,"y":100,"w":800,"h":1720}}])
    by={p["segment"]:p for p in r["placed"]}
    assert by["top"]["side"]=="below_face" and by["top"]["y"]==724.0
    assert by["low"]["side"]=="above_face" and by["low"]["y"]==1036.0
    assert r["blocked"]==["huge"] and not r["ok"]
    assert all(not p["covers_face"] for p in r["placed"])

def test_take_caption_reject_bad():
    from film_pipeline import best_take_selection_plan, face_safe_caption_plan
    for fn in (lambda: best_take_selection_plan([]),
               lambda: best_take_selection_plan([{"id":"s","takes":[]}]),
               lambda: best_take_selection_plan([{"id":"s","takes":[
                   {"id":"a","start":2,"end":1,"completeness":1,"fillers":0,"pauses":0}]}]),
               lambda: best_take_selection_plan([{"id":"s","takes":[
                   {"id":"a","start":0,"end":1,"completeness":2,"fillers":0,"pauses":0}]}]),
               lambda: face_safe_caption_plan([]),
               lambda: face_safe_caption_plan([
                   {"id":"a","face":{"x":900,"y":0,"w":400,"h":400}}]),
               lambda: face_safe_caption_plan([
                   {"id":"a","face":{"x":0,"y":0,"w":100,"h":100}},
                   {"id":"a","face":{"x":0,"y":0,"w":100,"h":100}}])):
        try:
            fn(); raise AssertionError("bad take/caption plan")
        except ValueError: pass


def test_boundary_snap_plan():
    from film_pipeline import boundary_snap_plan
    r=boundary_snap_plan([1.05,3.5,9.0],
        [{"start":0.0,"end":1.0},{"start":1.2,"end":2.0},
         {"start":3.0,"end":3.8}])
    assert [s["snapped"] for s in r["snapped"]]==[1.0,3.8]
    assert r["unsnapped"]==[9.0] and not r["ok"]
    assert all(not s["mid_word"] for s in r["snapped"])

def test_cursor_track_reframe_plan():
    from film_pipeline import cursor_track_reframe_plan
    r=cursor_track_reframe_plan(
        [{"t":0,"x":100,"y":540},{"t":1,"x":1800,"y":540},{"t":2,"x":1820,"y":540}])
    assert r["frame_count"]==3
    assert r["frames"][0]["x"]==0.0
    assert r["frames"][0]["width"]==607.5 and r["frames"][0]["height"]==1080.0
    assert r["frames"][1]["x"]<r["frames"][2]["x"]<=1920-607.5
    assert r["ok"] and not r["network_routes"]

def test_snap_cursor_reject_bad():
    from film_pipeline import boundary_snap_plan, cursor_track_reframe_plan
    for fn in (lambda: boundary_snap_plan([],[{"start":0,"end":1}]),
               lambda: boundary_snap_plan([1],[]),
               lambda: boundary_snap_plan([1],[{"start":2,"end":1}]),
               lambda: boundary_snap_plan([-1],[{"start":0,"end":1}]),
               lambda: cursor_track_reframe_plan([]),
               lambda: cursor_track_reframe_plan([{"t":0,"x":9999,"y":0}]),
               lambda: cursor_track_reframe_plan(
                   [{"t":1,"x":0,"y":0},{"t":1,"x":1,"y":1}]),
               lambda: cursor_track_reframe_plan(
                   [{"t":0,"x":0,"y":0}],smoothing=0)):
        try:
            fn(); raise AssertionError("bad snap/cursor plan")
        except ValueError: pass


def test_visual_recipe_registry_plan():
    from film_pipeline import visual_recipe_registry_plan
    r=visual_recipe_registry_plan(
        [{"name":"ink_reveal","version":2,"media":"whiteboard"},
         {"name":"ink_reveal","version":3,"media":"whiteboard"}],
        [{"id":"s1","recipe":"ink_reveal","version":2},
         {"id":"s2","recipe":"ink_reveal","version":9}])
    assert r["pinned"][0]["version"]==2 and r["unknown"]==["s2"]
    assert not r["ok"] and r["recipe_count"]==2

def test_scene_asset_pair_plan():
    from film_pipeline import scene_asset_pair_plan
    r=scene_asset_pair_plan([
        {"id":"s1","colour":"a.png","line_art":"a_line.png",
         "line_derived_from":"a.png","line_method":"local_extract"},
        {"id":"s2","colour":"b.png","line_art":"b_line.png",
         "line_derived_from":"other.png","line_method":"hand_drawn"}])
    assert r["pair_count"]==1 and r["mismatched"]==["s2"] and not r["ok"]

def test_recipe_pair_reject_bad():
    from film_pipeline import visual_recipe_registry_plan, scene_asset_pair_plan
    for fn in (lambda: visual_recipe_registry_plan([],[{"id":"s"}]),
               lambda: visual_recipe_registry_plan(
                   [{"name":"x","version":0,"media":"m"}],[{"id":"s"}]),
               lambda: visual_recipe_registry_plan(
                   [{"name":"x","version":1,"media":"m"},
                    {"name":"x","version":1,"media":"m"}],[{"id":"s"}]),
               lambda: scene_asset_pair_plan([]),
               lambda: scene_asset_pair_plan(
                   [{"id":"s","colour":"a","line_art":"b",
                     "line_derived_from":"a","line_method":"generated"}]),
               lambda: scene_asset_pair_plan(
                   [{"id":"s","colour":"","line_art":"b",
                     "line_derived_from":"","line_method":"hand_drawn"}])):
        try:
            fn(); raise AssertionError("bad recipe/pair plan")
        except ValueError: pass


def test_ink_component_order_plan():
    from film_pipeline import ink_component_order_plan
    r=ink_component_order_plan([
        {"id":"label","kind":"text","area":100,"parent":"box","reading_order":1},
        {"id":"dot","kind":"dot","area":4,"parent":"box","glyph":"label"},
        {"id":"box","kind":"container","area":10000},
        {"id":"shape","kind":"shape","area":2500,"parent":"box"}],duration=8)
    assert r["order"]==["box","shape","label","dot"]
    assert r["slots"][0]["start"]==0 and r["slots"][-1]["end"]==8
    assert all(a["end"]==b["start"] for a,b in zip(r["slots"],r["slots"][1:]))

def test_stroke_reveal_time_plan():
    from film_pipeline import stroke_reveal_time_plan
    r=stroke_reveal_time_plan([
        {"id":"v","kind":"outline","region":"a","pixels":400,"endpoints":2},
        {"id":"ring","kind":"outline","region":"b","pixels":900,"closed":True},
        {"id":"big","kind":"fill","region":"b","pixels":40000},
        {"id":"word","kind":"text","region":"c","pixels":100}],total_frames=240)
    modes=[w["mode"] for w in r["windows"]]
    assert modes==["endpoint_skeleton","travelling_front","bristled_brush","word_write"]
    assert r["windows"][1]["fronts"]==1
    assert r["windows"][0]["start_frame"]==0 and r["windows"][-1]["end_frame"]==240

def test_ink_stroke_reject_bad():
    from film_pipeline import ink_component_order_plan, stroke_reveal_time_plan
    for fn in (lambda: ink_component_order_plan([]),
               lambda: ink_component_order_plan(
                   [{"id":"d","kind":"dot","area":1}]),
               lambda: ink_component_order_plan(
                   [{"id":"a","kind":"shape","area":1,"parent":"b"},
                    {"id":"b","kind":"shape","area":1,"parent":"a"}]),
               lambda: stroke_reveal_time_plan([]),
               lambda: stroke_reveal_time_plan(
                   [{"id":"f","kind":"fill","region":"x","pixels":10}]),
               lambda: stroke_reveal_time_plan(
                   [{"id":"o","kind":"outline","region":"x","pixels":10,
                     "closed":True,"endpoints":1}]),
               lambda: stroke_reveal_time_plan(
                   [{"id":"o","kind":"outline","region":"x","pixels":10}])):
        try:
            fn(); raise AssertionError("bad ink/stroke plan")
        except ValueError: pass


def _drawon_fixture(tmp):
    from PIL import Image, ImageDraw
    img=Image.new("RGB",(160,120),(255,255,255)); d=ImageDraw.Draw(img)
    d.ellipse([110,10,145,45],outline=(200,120,20),width=4)
    d.rectangle([20,55,90,105],outline=(30,30,90),width=4)
    d.line([10,112,150,112],fill=(30,30,90),width=4)
    p=tmp+"/in.png"; img.save(p); return p

def test_render_whiteboard_drawon_mp4():
    import hashlib, os, tempfile
    from film_pipeline import render_whiteboard_drawon
    with tempfile.TemporaryDirectory() as tmp:
        src=_drawon_fixture(tmp); out=tmp+"/out.mp4"
        r=render_whiteboard_drawon(src,out,duration=1.0,fps=10,
                                   hold_seconds=0.5)
        assert r["ok"] and r["frames"]==15 and r["component_count"]>=3
        assert r["ink_pixels"]>200 and os.path.getsize(out)>1000
        assert hashlib.sha256(open(out,"rb").read()).hexdigest()==r["sha256"]
        assert r["components"][0]["start"]==0
        assert r["components"][-1]["end"]==1.0

def test_render_whiteboard_drawon_final_frame():
    import subprocess, tempfile
    import numpy as np
    from PIL import Image
    from film_pipeline import render_whiteboard_drawon
    with tempfile.TemporaryDirectory() as tmp:
        src=_drawon_fixture(tmp); out=tmp+"/out.mp4"
        r=render_whiteboard_drawon(src,out,duration=1.0,fps=10,
                                   hold_seconds=0.5)
        last=tmp+"/last.png"
        subprocess.run(["ffmpeg","-y","-v","error","-sseof","-0.2",
                        "-i",out,"-frames:v","1",last],check=True)
        ink=int((np.asarray(Image.open(last).convert("RGB"))
                 .min(axis=2)<180).sum())
        assert ink>=0.9*r["ink_pixels"], (ink,r["ink_pixels"])

def test_render_whiteboard_drawon_reject_bad():
    import tempfile
    from PIL import Image
    from film_pipeline import render_whiteboard_drawon
    with tempfile.TemporaryDirectory() as tmp:
        src=_drawon_fixture(tmp); out=tmp+"/out.mp4"
        render_whiteboard_drawon(src,out,duration=0.5,fps=10,
                                 hold_seconds=0)
        blank=tmp+"/blank.png"
        Image.new("RGB",(80,60),(255,255,255)).save(blank)
        for fn in (lambda: render_whiteboard_drawon(
                       tmp+"/missing.png",tmp+"/x.mp4"),
                   lambda: render_whiteboard_drawon(blank,tmp+"/x.mp4"),
                   lambda: render_whiteboard_drawon(src,out),
                   lambda: render_whiteboard_drawon(
                       src,tmp+"/x.mp4",fps=0),
                   lambda: render_whiteboard_drawon(
                       src,tmp+"/x.mp4",duration=0),
                   lambda: render_whiteboard_drawon(
                       src,tmp+"/x.mp4",ink_threshold=255)):
            try:
                fn(); raise AssertionError("bad draw-on render")
            except ValueError: pass


def _scene_json_project():
    return {
        "width": 120, "height": 80, "background": [245, 235, 215],
        "scenes": [
            {"id": "title", "start": 0.0, "end": 1.0, "elements": [
                {"kind": "ellipse", "x": 45, "y": 10, "w": 30, "h": 30,
                 "fill": [200, 120, 20]},
                {"kind": "text", "x": 10, "y": 55, "text": "SUN",
                 "size": 20, "fill": [30, 30, 90]},
            ]},
            {"id": "hill", "start": 1.0, "end": 2.0, "elements": [
                {"kind": "rect", "x": 0, "y": 60, "w": 120, "h": 20,
                 "fill": [40, 110, 50]},
                {"kind": "line", "x1": 0, "y1": 60, "x2": 120, "y2": 60,
                 "fill": [160, 40, 40], "width": 3},
            ]},
        ],
    }


def test_scene_json_validate_rejects_bad():
    from film_pipeline import validate_scene_json
    good = _scene_json_project()
    assert validate_scene_json(good) == []
    bad_kind = _scene_json_project()
    bad_kind["scenes"][0]["elements"][0]["kind"] = "circle"
    bad_window = _scene_json_project()
    bad_window["scenes"][0]["end"] = 0.0
    bad_colour = _scene_json_project()
    bad_colour["background"] = "red"
    bad_missing = _scene_json_project()
    del bad_missing["scenes"][1]["elements"][0]["w"]
    bad_escape = _scene_json_project()
    bad_escape["scenes"][0]["elements"][0]["end"] = 1.5
    bad_dup = _scene_json_project()
    bad_dup["scenes"][1]["id"] = "title"
    bad_empty = {"width": 120, "height": 80,
                 "background": [0, 0, 0], "scenes": []}
    for bad in (bad_kind, bad_window, bad_colour, bad_missing,
                bad_escape, bad_dup, bad_empty, [], "nope", None):
        assert validate_scene_json(bad), bad


def test_draw_scene_frame_deterministic():
    import numpy as np
    from film_pipeline import draw_scene_frame
    project = _scene_json_project()
    bg = np.array([245, 235, 215], dtype=np.uint8)
    first = draw_scene_frame(project, 0.5)
    again = draw_scene_frame(project, 0.5)
    assert first.tobytes() == again.tobytes()
    assert first.shape == (80, 120, 3)
    # Sun ellipse is visible mid-scene-1, gone in scene 2.
    assert tuple(first[25, 60]) == (200, 120, 20)
    second = draw_scene_frame(project, 1.5)
    assert tuple(second[25, 60]) == tuple(bg)
    # Hill rect is absent before its scene, present inside it.
    assert tuple(first[70, 60]) == tuple(bg)
    assert tuple(second[70, 60]) == (40, 110, 50)


def test_render_scene_json_mp4():
    import hashlib, os, subprocess, tempfile
    import numpy as np
    from PIL import Image
    from film_pipeline import render_scene_json
    with tempfile.TemporaryDirectory() as tmp:
        out = tmp + "/scene.mp4"
        r = render_scene_json(_scene_json_project(), out,
                              fps=10)
        assert r["ok"] and r["frames"] == 20 and r["scenes"] == 2
        assert r["elements"] == 4 and r["deterministic"] is True
        assert r["duration"] == 2.0 and os.path.getsize(out) > 1000
        assert hashlib.sha256(open(out, "rb").read()).hexdigest() \
            == r["sha256"]
        last = tmp + "/last.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-sseof", "-0.2",
                        "-i", out, "-frames:v", "1", last], check=True)
        arr = np.asarray(Image.open(last).convert("RGB")).astype(int)
        # yuv420p round-trip shifts colours slightly: match with tolerance.
        green = int((np.abs(arr - np.array([40, 110, 50])).max(axis=2)
                     <= 12).sum())
        assert green >= 2000, green


def test_procedural_foley_plan_events():
    from film_pipeline import procedural_foley_plan
    r = procedural_foley_plan([
        {"kind": "sketch", "start_seconds": 0.0, "duration_seconds": 1.1},
        {"kind": "erase", "start_seconds": 1.1, "duration_seconds": 0.8},
        {"kind": "page_turn", "start_seconds": 1.9, "duration_seconds": 0.6},
    ])
    assert r["ok"] and r["event_count"] == 3
    assert [e["sound"] for e in r["events"]] == [
        "chalk", "eraser_wipe", "paper_turn"]
    assert r["events"][0]["end_seconds"] == 1.1
    assert r["events"][2]["end_seconds"] == 2.5
    assert r["duration_seconds"] == 2.5
    assert r["loudness_lufs"] == -14.0 and r["true_peak_dbfs"] == -1.5
    assert r["music_duck_db"] == -12.0 and r["synthesised"] is True
    assert r["stock_sfx"] is False and r["local_only"] is True


def test_procedural_foley_plan_rejects_bad():
    from film_pipeline import procedural_foley_plan
    bad = [
        lambda: procedural_foley_plan([]),
        lambda: procedural_foley_plan([
            {"kind": "sing", "start_seconds": 0, "duration_seconds": 1}]),
        lambda: procedural_foley_plan([
            {"kind": "sketch", "start_seconds": 0, "duration_seconds": 1},
            {"kind": "erase", "start_seconds": 0.5, "duration_seconds": 1}]),
        lambda: procedural_foley_plan([
            {"kind": "sketch", "start_seconds": 0, "duration_seconds": 0}]),
        lambda: procedural_foley_plan([
            {"kind": "sketch", "start_seconds": 0, "duration_seconds": 1}],
            loudness_lufs=-8.0),
        lambda: procedural_foley_plan([
            {"kind": "sketch", "start_seconds": 0, "duration_seconds": 1}],
            true_peak_dbfs=1.0),
    ]
    for fn in bad:
        try:
            fn()
        except ValueError:
            continue
        raise AssertionError("bad foley plan accepted")


def test_eraser_correction_plan_replaces_in_place():
    from film_pipeline import eraser_correction_plan
    draft = {"text": "Draft: linear only?", "x": 80, "y": 215,
             "width": 400, "height": 40}
    fixed = {"text": "Non-linear activation!", "x": 80, "y": 215,
             "width": 420, "height": 40}
    r = eraser_correction_plan(draft, fixed)
    assert r["ok"] and r["overlap"] == 1.0
    assert [s["action"] for s in r["steps"]] == ["erase", "redraw"]
    assert r["steps"][0]["end_seconds"] == 0.8
    assert r["steps"][1]["start_seconds"] == 0.8
    assert r["steps"][1]["end_seconds"] == 1.4
    assert r["steps"][0]["glow_hint"] is True
    assert r["duration_seconds"] == 1.4
    bad = [
        lambda: eraser_correction_plan(draft, draft),
        lambda: eraser_correction_plan(
            draft, {"text": "Elsewhere", "x": 900, "y": 900,
                    "width": 400, "height": 40}),
        lambda: eraser_correction_plan(draft, fixed, erase_seconds=0.1),
        lambda: eraser_correction_plan(
            {"text": "", "x": 80, "y": 215, "width": 400, "height": 40},
            fixed),
    ]
    for fn in bad:
        try:
            fn()
        except ValueError:
            continue
        raise AssertionError("bad correction plan accepted")


def test_paper_collage_layer_plan_orders_and_validates():
    from film_pipeline import paper_collage_layer_plan
    layers = [
        {"name": "sun", "z": 2, "depth": 0.9,
         "box": [380, 80, 120, 120], "fill": "#C87820",
         "enter_seconds": 1.0},
        {"name": "sky", "z": 0, "depth": 0.1,
         "box": [0, 0, 540, 960], "fill": "#F5EBD7"},
        {"name": "hill", "z": 1, "depth": 0.5,
         "box": [0, 640, 540, 320], "fill": "#286E32",
         "exit_seconds": 3.0},
    ]
    r = paper_collage_layer_plan(layers, width=540, height=960)
    assert r["ok"] and r["layer_count"] == 3
    assert [item["name"] for item in r["layers"]] == ["sky", "hill", "sun"]
    assert r["depth_min"] == 0.1 and r["depth_max"] == 0.9
    assert r["duration_seconds"] == 3.0
    assert r["local_only"] is True and r["paid_routes"] is False
    bad = [
        lambda: paper_collage_layer_plan([]),
        lambda: paper_collage_layer_plan([
            {"name": "a", "z": 0, "depth": 0.1,
             "box": [0, 0, 10, 10], "fill": "#FFFFFF"},
            {"name": "b", "z": 0, "depth": 0.5,
             "box": [0, 0, 10, 10], "fill": "#FFFFFF"}]),
        lambda: paper_collage_layer_plan([
            {"name": "a", "z": 0, "depth": 0.5,
             "box": [0, 0, 10, 10], "fill": "#FFFFFF"},
            {"name": "b", "z": 1, "depth": 0.5,
             "box": [0, 0, 10, 10], "fill": "#FFFFFF"}]),
        lambda: paper_collage_layer_plan([
            {"name": "a", "z": 0, "depth": 0.1,
             "box": [530, 0, 20, 10], "fill": "#FFFFFF"}], width=540,
            height=960),
        lambda: paper_collage_layer_plan([
            {"name": "a", "z": 0, "depth": 0.1,
             "box": [0, 0, 10, 10], "fill": "red"}]),
        lambda: paper_collage_layer_plan([
            {"name": "a", "z": 0, "depth": 0.1,
             "box": [0, 0, 10, 10], "fill": "#FFFFFF",
             "enter_seconds": 2.0, "exit_seconds": 1.0}]),
    ]
    for fn in bad:
        try:
            fn()
        except ValueError:
            continue
        raise AssertionError("bad collage layer plan accepted")


def test_checkpoint_resume_plan_prefix_and_block():
    from film_pipeline import checkpoint_resume_plan
    stages = [
        {"name": "style", "gate": "style_sample"},
        {"name": "board", "gate": "storyboard"},
        {"name": "render", "gate": None},
        {"name": "export", "gate": "preview"},
    ]
    r = checkpoint_resume_plan(stages, completed=("style",),
                               approved_gates=("style_sample", "storyboard"))
    assert r["ok"] and r["resume_from"] == "board"
    assert r["skip"] == ["style"] and r["rerun"] is None
    assert r["blocked"] == ["render", "export"]
    assert r["waiting_approval"] == ["export"]
    r = checkpoint_resume_plan(stages, completed=("style",),
                               failed_stage="board",
                               approved_gates=("style_sample",))
    assert r["resume_from"] == "board" and r["rerun"] == "board"
    assert r["blocked"] == ["render", "export"]
    r = checkpoint_resume_plan(stages, completed=("style",))
    assert r["resume_from"] is None
    assert r["waiting_approval"] == ["board", "export"]
    assert r["blocked"] == ["render", "export"]
    r = checkpoint_resume_plan(
        stages, completed=("style", "board", "render", "export"),
        approved_gates=("style_sample", "storyboard", "preview"))
    assert r["done"] is True and r["resume_from"] is None
    bad = [
        lambda: checkpoint_resume_plan(stages, completed=("board",)),
        lambda: checkpoint_resume_plan(stages, completed=("render",),
                                       failed_stage="style"),
        lambda: checkpoint_resume_plan(stages, completed=("style",),
                                       failed_stage="render"),
        lambda: checkpoint_resume_plan([]),
        lambda: checkpoint_resume_plan([
            {"name": "style", "gate": "style_sample"},
            {"name": "style", "gate": None}]),
    ]
    for fn in bad:
        try:
            fn()
        except ValueError:
            continue
        raise AssertionError("bad resume plan accepted")


def test_render_paper_collage_scene_mp4():
    import hashlib
    import os
    import tempfile

    from film_pipeline import (draw_paper_collage_frame,
                               render_paper_collage_scene)
    scene = {
        "width": 540, "height": 960, "background": "#F5EBD7",
        "duration": 2.0,
        "layers": [
            {"name": "sky", "z": 0, "depth": 0.1,
             "box": [0, 0, 540, 960], "fill": "#E8D9B0"},
            {"name": "hill", "z": 1, "depth": 0.5,
             "box": [0, 640, 540, 320], "fill": "#286E32"},
            {"name": "sun", "z": 2, "depth": 0.9,
             "box": [380, 80, 120, 120], "fill": "#C87820"},
        ],
    }
    frame = draw_paper_collage_frame(scene, 1.0)
    assert frame.shape == (960, 540, 3)
    assert draw_paper_collage_frame(scene, 1.0).tobytes() == frame.tobytes()
    # Sun layer centre must read as the sun fill, not the background.
    assert tuple(int(v) for v in frame[140, 440]) == (200, 120, 32)
    # Sky layer covers the whole canvas, so the corner reads sky fill.
    assert tuple(int(v) for v in frame[10, 10]) == (232, 217, 176)
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "collage.mp4")
        report = render_paper_collage_scene(scene, out, fps=24)
        assert report["ok"] and report["frames"] == 48
        assert report["layers"] == 3 and report["deterministic"] is True
        assert len(report["sha256"]) == 64 and os.path.exists(out)
        assert os.path.getsize(out) > 1000
        digest = hashlib.sha256(open(out, "rb").read()).hexdigest()
        assert digest == report["sha256"]
        try:
            render_paper_collage_scene(scene, out, fps=24)
        except ValueError:
            pass
        else:
            raise AssertionError("overwrite without flag accepted")


def _diary_master(width=120, height=180, text_band=40):
    import numpy as np

    from PIL import Image, ImageDraw

    img = Image.new("RGB", (width, height), (245, 235, 215))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, width, text_band], fill=(245, 235, 215))
    draw.rectangle([10, 10, 50, 30], fill=(30, 30, 90))
    draw.rectangle([0, text_band, width, height], fill=(40, 110, 50))
    draw.ellipse([70, text_band + 20, 110, text_band + 60],
                 fill=(200, 120, 20))
    return np.array(img)


def test_diary_page_reveal_plan():
    from film_pipeline import diary_page_reveal_plan

    plan = diary_page_reveal_plan(540, 960, 140, 1.0, 1.0, 1.0,
                                  style_id="HS-128")
    assert plan["ok"] and plan["duration"] == 3.0
    assert plan["phases"] == ("text", "grayscale", "colour")
    assert plan["style_id"] == "HS-128"
    bad = [
        lambda: diary_page_reveal_plan(0, 960, 140, 1.0, 1.0, 1.0),
        lambda: diary_page_reveal_plan(540, 960, 960, 1.0, 1.0, 1.0),
        lambda: diary_page_reveal_plan(540, 960, 140, 0.0, 1.0, 1.0),
        lambda: diary_page_reveal_plan(540, 960, 140, 1.0, -1.0, 1.0),
        lambda: diary_page_reveal_plan(540, 960, 140, 1.0, 1.0, 1.0,
                                       style_id="  "),
    ]
    for fn in bad:
        try:
            fn()
        except ValueError:
            continue
        raise AssertionError("bad diary reveal plan accepted")


def test_page_flip_plan():
    from film_pipeline import page_flip_plan

    plan = page_flip_plan(["p01.png", "p02.png", "p03.png"], 3.0, 0.6)
    assert plan["ok"] and plan["page_count"] == 3
    assert plan["duration"] == 9.0 and plan["curl_from"] == "bottom-right"
    bad = [
        lambda: page_flip_plan(["only-one.png"], 3.0, 0.6),
        lambda: page_flip_plan(["a.png", "a.png"], 3.0, 0.6),
        lambda: page_flip_plan(["a.png", "b.png"], 3.0, 3.0),
        lambda: page_flip_plan(["a.png", "b.png"], 3.0, 0.0),
        lambda: page_flip_plan(["a.png", ""], 3.0, 0.6),
    ]
    for fn in bad:
        try:
            fn()
        except ValueError:
            continue
        raise AssertionError("bad page flip plan accepted")


def test_render_diary_page_reveal_mp4():
    import hashlib
    import os
    import tempfile

    from film_pipeline import (diary_page_reveal_plan,
                               draw_diary_reveal_frame,
                               render_diary_page_reveal)
    from PIL import Image

    master = _diary_master()
    plan = diary_page_reveal_plan(120, 180, 40, 1.0, 1.0, 1.0)
    # Text phase: art region still blank cream paper.
    early = draw_diary_reveal_frame(master, 0.2, plan)
    assert tuple(int(v) for v in early[100, 60]) == (245, 235, 215)
    # Text band: wiped left part shows the master, right part paper.
    assert tuple(int(v) for v in early[20, 15]) == (30, 30, 90)
    assert tuple(int(v) for v in early[20, 110]) == (245, 235, 215)
    # End of the grayscale phase: art is exactly the local gray of
    # the master green (40, 110, 50) -> luminance 82.
    gray_frame = draw_diary_reveal_frame(master, 2.0, plan)
    assert tuple(int(v) for v in gray_frame[100, 60]) == (82, 82, 82)
    # End of the reveal: full master colour back.
    final = draw_diary_reveal_frame(master, 3.0, plan)
    assert tuple(int(v) for v in final[100, 60]) == (40, 110, 50)
    assert draw_diary_reveal_frame(master, 1.5, plan).tobytes() == \
        draw_diary_reveal_frame(master, 1.5, plan).tobytes()
    with tempfile.TemporaryDirectory() as tmp:
        master_png = os.path.join(tmp, "master.png")
        Image.fromarray(master).save(master_png)
        out = os.path.join(tmp, "reveal.mp4")
        report = render_diary_page_reveal(
            master_png, out, fps=24, text_band_height=40,
            text_seconds=1.0, grayscale_seconds=1.0,
            colour_seconds=1.0, style_id="HS-128")
        assert report["ok"] and report["frames"] == 72
        assert report["deterministic"] is True
        assert report["style_id"] == "HS-128"
        assert len(report["sha256"]) == 64 and os.path.exists(out)
        assert os.path.getsize(out) > 1000
        digest = hashlib.sha256(open(out, "rb").read()).hexdigest()
        assert digest == report["sha256"]
        try:
            render_diary_page_reveal(master_png, out, fps=24,
                                     text_band_height=40)
        except ValueError:
            pass
        else:
            raise AssertionError("overwrite without flag accepted")


def _thread():
    return {"title": "A tiny cat sits by the window daily",
            "subreddit": "cats", "author": "window_watcher",
            "upvotes": 1234,
            "comments": [
                {"author": "sunbeam_fan",
                 "text": "The cat naps in the sun and dreams of birds",
                 "upvotes": 87},
                {"author": "night_owl",
                 "text": "Mine does the same every afternoon",
                 "upvotes": 12}]}


def test_thread_video_plan():
    from film_pipeline import thread_video_plan

    plan = thread_video_plan(_thread(), wpm=120.0)
    # Title: 8 words -> 8/120*60 + 0.8 = 4.8 s (over the 1.5 s floor).
    # Comment 1: 10 words -> 10/120*60 + 0.4 = 5.4 s.
    # Comment 2: 6 words -> 6/120*60 + 0.4 = 3.4 s.
    assert plan["segments"][0]["kind"] == "title"
    assert plan["segments"][0]["start"] == 0.0
    assert plan["segments"][0]["duration"] == 4.8
    assert plan["segments"][1]["start"] == 4.8
    assert plan["segments"][1]["duration"] == 5.4
    assert plan["segments"][2]["start"] == 10.2
    assert plan["segments"][2]["duration"] == 3.4
    assert plan["duration"] == 13.6
    assert plan["subreddit"] == "cats"
    assert plan["local_only"] is True
    # Short text still gets the floor, never zero.
    short = thread_video_plan({"title": "Hi", "subreddit": "x",
                               "author": "y", "comments": []}, wpm=1000.0)
    assert short["segments"][0]["duration"] == 1.5
    assert short["duration"] == 1.5
    for bad in ({"title": "", "subreddit": "x", "author": "y"},
                {"title": "T", "subreddit": "", "author": "y"},
                {"title": "T", "subreddit": "x", "author": "y",
                 "comments": [{"author": "a", "text": ""}]},
                {"title": "T", "subreddit": "x", "author": "y",
                 "comments": [{"author": "", "text": "hi"}]},
                {"title": "word " * 61, "subreddit": "x",
                 "author": "y"}):
        try:
            thread_video_plan(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"bad thread accepted: {bad}")
    try:
        thread_video_plan(_thread(), wpm=0)
    except ValueError:
        pass
    else:
        raise AssertionError("wpm 0 accepted")


def test_draw_thread_frame():
    import numpy as np

    from film_pipeline import draw_thread_frame, thread_video_plan

    thread = _thread()
    plan = thread_video_plan(thread, wpm=120.0)
    # Title card is active at t=0.5 (slide finished at 0.35 s); a point
    # in its top padding, above the meta line, is the card fill.
    frame = draw_thread_frame(thread, 0.5, plan)
    assert tuple(int(v) for v in frame[99, 400]) == (34, 34, 44)
    # Header bar is the header colour.
    assert tuple(int(v) for v in frame[10, 400]) == (22, 22, 30)
    # Early in the segment the card is still sliding in from below,
    # so the same pixel is backdrop, not card.
    assert tuple(int(v) for v in draw_thread_frame(thread, 0.05, plan)[
        99, 400]) != (34, 34, 44)
    # Comment 1 is active at t=6.0 (title ends 4.8, comment runs
    # 4.8-10.2); its card sits in the slot, and the header is repainted
    # over the scrolled-up title card.
    assert tuple(int(v) for v in draw_thread_frame(thread, 6.0, plan)[
        99, 400]) == (34, 34, 44)
    assert tuple(int(v) for v in draw_thread_frame(thread, 6.0, plan)[
        10, 400]) == (22, 22, 30)
    # Determinism: same (thread, t, plan) draws identical bytes.
    assert draw_thread_frame(thread, 2.5, plan).tobytes() == \
        draw_thread_frame(thread, 2.5, plan).tobytes()
    # The frame moves with time (slide + drifting light).
    assert not np.array_equal(draw_thread_frame(thread, 0.1, plan),
                              draw_thread_frame(thread, 0.5, plan))
    try:
        draw_thread_frame(thread, 99.0, plan)
    except ValueError:
        pass
    else:
        raise AssertionError("t outside duration accepted")


def test_render_thread_video():
    import hashlib
    import os
    import tempfile

    from PIL import Image  # noqa: F401  (kept for parity with the suite)

    from film_pipeline import render_thread_video

    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "thread.mp4")
        report = render_thread_video(
            _thread(), out, fps=24, width=270, height=480, wpm=600.0,
            min_segment_seconds=1.0)
        # Title 8 words: max(1.0, 0.8+0.8)=1.6; c1 10 words:
        # max(1.0, 1.0+0.4)=1.4; c2 6 words: max(1.0, 0.6+0.4)=1.0.
        assert report["ok"] and report["segments"] == 3
        assert report["duration"] == 4.0
        assert report["frames"] == 96
        assert report["deterministic"] is True
        assert report["subreddit"] == "cats"
        assert report["local_only"] is True
        assert len(report["sha256"]) == 64 and os.path.exists(out)
        assert os.path.getsize(out) > 1000
        digest = hashlib.sha256(open(out, "rb").read()).hexdigest()
        assert digest == report["sha256"]
        try:
            render_thread_video(_thread(), out, fps=24, width=270,
                                height=480, wpm=600.0,
                                min_segment_seconds=1.0)
        except ValueError:
            pass
        else:
            raise AssertionError("overwrite without flag accepted")


def _motion_ir():
    return {
        "width": 540, "height": 960, "background": "#F5EBD7",
        "duration": 2.0,
        "tracks": [
            {"id": "panel", "kind": "rect", "fill": "#1E78C8",
             "keyframes": [
                 {"t": 0.0, "x": 40, "y": 400, "w": 200, "h": 120,
                  "opacity": 1.0, "scale": 1.0},
                 {"t": 2.0, "x": 40, "y": 400, "w": 200, "h": 120,
                  "opacity": 1.0, "scale": 1.0}]},
            {"id": "title", "kind": "text", "fill": "#202020",
             "text": "MOTION IR", "size": 64,
             "keyframes": [{"t": 0.0, "x": 60, "y": 120, "opacity": 1.0},
                           {"t": 2.0, "x": 60, "y": 120, "opacity": 1.0}]},
            {"id": "cam", "kind": "camera",
             "keyframes": [{"t": 0.0, "cx": 270, "cy": 480, "zoom": 1.0},
                           {"t": 2.0, "cx": 270, "cy": 480, "zoom": 1.0}]},
            {"id": "cursor", "kind": "pointer",
             "keyframes": [{"t": 0.0, "x": 60, "y": 800},
                           {"t": 1.0, "x": 140, "y": 480},
                           {"t": 2.0, "x": 140, "y": 480}],
             "hotspots": [{"t": 1.0, "x": 140, "y": 480,
                           "label": "panel"}]},
        ],
    }


def test_motion_ir_plan_gates():
    from film_pipeline import motion_ir_plan
    plan = motion_ir_plan(_motion_ir(), fps=60)
    assert plan["ok"] and plan["gates_passed"] == "11/11"
    assert plan["frames"] == 120 and plan["tracks"] == 4
    assert plan["camera"] is True and plan["pointer"] is True
    assert plan["max_snap_seconds"] == 0.0
    assert plan["quantized"]["tracks"][0]["keyframes"][0]["t"] == 0.0
    # Off-grid time: 0.3333 is not a multiple of 1/60; gate 1 fails
    # and the plan snaps it to 0.3333333333333333 (20/60).
    bad = _motion_ir()
    bad["tracks"][3]["keyframes"][1]["t"] = 0.3333
    bad["tracks"][3]["hotspots"][0]["t"] = 0.3333
    plan = motion_ir_plan(bad, fps=60)
    assert plan["ok"] is False
    assert plan["gates"][1]["pass"] is False
    assert plan["gates"][1]["name"] == "clock"
    assert plan["max_snap_seconds"] > 0
    # Hotspot 10 px away from the pointer path: gate 5 fails.
    bad = _motion_ir()
    bad["tracks"][3]["hotspots"][0]["x"] = 150
    plan = motion_ir_plan(bad, fps=60)
    assert plan["ok"] is False
    assert plan["gates"][5]["pass"] is False
    assert plan["gates"][5]["name"] == "hotspots"
    # Shape fully off-canvas: gate 3 fails.
    bad = _motion_ir()
    bad["tracks"][0]["keyframes"][0]["x"] = -500
    bad["tracks"][0]["keyframes"][1]["x"] = -500
    plan = motion_ir_plan(bad, fps=60)
    assert plan["ok"] is False
    assert plan["gates"][3]["pass"] is False
    assert plan["gates"][3]["name"] == "bounds"
    # Camera window leaving the canvas: gate 4 fails (zooming out
    # past the board edge shows outside the world).
    bad = _motion_ir()
    bad["tracks"][2]["keyframes"][1]["zoom"] = 0.5
    plan = motion_ir_plan(bad, fps=60)
    assert plan["ok"] is False
    assert plan["gates"][4]["pass"] is False
    # Duplicate track id: gate 7 fails. Not a dict: raises.
    bad = _motion_ir()
    bad["tracks"][1]["id"] = "panel"
    plan = motion_ir_plan(bad, fps=60)
    assert plan["ok"] is False
    assert plan["gates"][7]["pass"] is False
    try:
        motion_ir_plan("not a dict", fps=60)
    except ValueError:
        pass
    else:
        raise AssertionError("non-dict IR accepted")


def test_draw_motion_ir_frame():
    from film_pipeline import draw_motion_ir_frame, motion_ir_plan
    ir = _motion_ir()
    plan = motion_ir_plan(ir, fps=60)
    a = draw_motion_ir_frame(ir, 1.0, plan)
    b = draw_motion_ir_frame(ir, 1.0, plan)
    assert a.tobytes() == b.tobytes()
    assert a.shape == (960, 540, 3)
    # Pointer dot is drawn at the interpolated pointer position:
    # at t=1.0 the pointer sits exactly on the hotspot (140, 480).
    assert tuple(int(v) for v in a[480, 140]) == (220, 60, 40)
    # A zoomed camera changes the frame.
    zoomed = _motion_ir()
    zoomed["tracks"][2]["keyframes"][1]["zoom"] = 1.08
    zoomed["tracks"][2]["keyframes"][1]["cx"] = 270
    zoomed["tracks"][2]["keyframes"][1]["cy"] = 480
    plan_z = motion_ir_plan(zoomed, fps=60)
    assert plan_z["ok"] is True
    assert draw_motion_ir_frame(zoomed, 2.0, plan_z).tobytes() != \
        draw_motion_ir_frame(ir, 2.0, plan).tobytes()
    # 3-subframe blur differs from a single draw while the panel moves.
    moving = _motion_ir()
    moving["tracks"][0]["keyframes"][0]["x"] = 0
    moving["tracks"][0]["keyframes"][1]["x"] = 500
    moving["tracks"][0]["keyframes"][1]["t"] = 0.5
    plan_m = motion_ir_plan(moving, fps=60)
    assert plan_m["ok"] is True
    single = draw_motion_ir_frame(moving, 0.25, plan_m, subframes=1)
    blurred = draw_motion_ir_frame(moving, 0.25, plan_m, subframes=3)
    assert single.tobytes() != blurred.tobytes()
    assert draw_motion_ir_frame(moving, 0.25, plan_m,
                                subframes=3).tobytes() == blurred.tobytes()
    try:
        draw_motion_ir_frame(ir, 1.0, plan, subframes=2)
    except ValueError:
        pass
    else:
        raise AssertionError("subframes=2 accepted")
    # A failing plan is refused instead of drawn.
    bad = _motion_ir()
    bad["tracks"][3]["hotspots"][0]["x"] = 150
    bad_plan = motion_ir_plan(bad, fps=60)
    try:
        draw_motion_ir_frame(bad, 1.0, bad_plan)
    except ValueError:
        pass
    else:
        raise AssertionError("failing plan drawn")


def test_render_motion_ir():
    import hashlib
    import os
    import tempfile
    from film_pipeline import (draw_motion_ir_frame, motion_ir_plan,
                               render_motion_ir)
    ir = _motion_ir()
    plan = motion_ir_plan(ir, fps=24)
    assert plan["frames"] == 48
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "motion_ir.mp4")
        report = render_motion_ir(ir, out, fps=24, motion_blur=True)
        assert report["ok"] and report["frames"] == 48
        assert report["gates_passed"] == "11/11"
        assert report["deterministic"] is True
        assert report["motion_blur"] is True
        assert report["local_only"] is True
        assert len(report["sha256"]) == 64 and os.path.exists(out)
        assert os.path.getsize(out) > 1000
        digest = hashlib.sha256(open(out, "rb").read()).hexdigest()
        assert digest == report["sha256"]
        try:
            render_motion_ir(ir, out, fps=24)
        except ValueError:
            pass
        else:
            raise AssertionError("overwrite without flag accepted")
        bad = _motion_ir()
        bad["tracks"][0]["keyframes"][0]["x"] = -500
        bad["tracks"][0]["keyframes"][1]["x"] = -500
        try:
            render_motion_ir(bad, os.path.join(tmp, "bad.mp4"), fps=24)
        except ValueError:
            pass
        else:
            raise AssertionError("failing IR rendered")


def _walkthrough():
    return {
        "world": {
            "width": 1080, "height": 960, "background": "#EAD9B8",
            "ground": "#B99B6B", "ground_y": 700,
            "landmarks": [
                {"id": "tower", "kind": "rect", "x": 700, "y": 300,
                 "w": 200, "h": 400, "fill": "#C82828",
                 "label": "Tower"},
                {"id": "tree", "kind": "circle", "x": 260, "y": 500,
                 "w": 120, "h": 120, "fill": "#3E7A3E", "label": "Tree"},
            ],
        },
        "stops": [
            {"x": 800, "y": 800, "dwell": 0.5, "look": "tower"},
            {"x": 500, "y": 800, "dwell": 1.0, "look": "tree"},
        ],
    }


def test_walkthrough_plan_timing():
    from film_pipeline import walkthrough_plan
    wt = _walkthrough()
    # Leg: 300 px at 150 px/s = 2.0 s; dwells 0.5 + 1.0 s.
    plan = walkthrough_plan(wt, fps=24, walk_speed=150.0, stride_px=75.0)
    assert plan["ok"] and plan["duration"] == 3.5
    assert plan["frames"] == 84 and plan["step_hz"] == 2.0
    assert plan["legs"][0]["distance"] == 300.0
    assert plan["legs"][0]["duration"] == 2.0
    assert plan["stops"][0]["arrival"] == 0.0
    assert plan["stops"][0]["departure"] == 0.5
    assert plan["stops"][1]["arrival"] == 2.5
    assert plan["stops"][1]["departure"] == 3.5
    assert plan["stops"][0]["arrival_frame"] == 0
    assert plan["stops"][1]["arrival_frame"] == 60
    # A stop outside the world is refused.
    bad = _walkthrough()
    bad["stops"][1]["x"] = 2000
    assert walkthrough_plan(bad)["ok"] is False
    # An unknown look target is refused.
    bad = _walkthrough()
    bad["stops"][0]["look"] = "nope"
    assert walkthrough_plan(bad)["ok"] is False
    # A fly-through pace (600 px/s) is refused, and so is a crawl.
    assert walkthrough_plan(_walkthrough(),
                            walk_speed=600.0)["ok"] is False
    assert walkthrough_plan(_walkthrough(),
                            walk_speed=10.0)["ok"] is False
    # One stop is not a walk; two stops at the same point are not a leg.
    bad = _walkthrough()
    bad["stops"] = bad["stops"][:1]
    assert walkthrough_plan(bad)["ok"] is False
    bad = _walkthrough()
    bad["stops"][1]["x"] = 800
    assert walkthrough_plan(bad)["ok"] is False
    # A landmark outside the world is refused. Not a dict: refused.
    bad = _walkthrough()
    bad["world"]["landmarks"][0]["x"] = 1000
    assert walkthrough_plan(bad)["ok"] is False
    # A look target outside the frame at its stop is refused: the
    # tree's centre (260, 560) is not in frame from stop 0 (800, 800).
    bad = _walkthrough()
    bad["stops"][0]["look"] = "tree"
    assert walkthrough_plan(bad)["ok"] is False
    assert walkthrough_plan("not a dict")["ok"] is False


def test_draw_walkthrough_frame():
    from film_pipeline import draw_walkthrough_frame, walkthrough_plan
    wt = _walkthrough()
    # Zero bob/shake/lag so the geometry is exact.
    plan = walkthrough_plan(wt, fps=24, walk_speed=150.0, stride_px=75.0,
                            bob_px=0.0, shake_px=0.0, lag_s=0.0)
    assert plan["ok"] is True
    a = draw_walkthrough_frame(wt, 0.25, plan)
    b = draw_walkthrough_frame(wt, 0.25, plan)
    assert a.tobytes() == b.tobytes()
    assert a.shape == (960, 540, 3)
    # At t=0.25 the camera is centred on stop 0 (800, 800): the tower
    # (world 700..900 x 300..700) lands at screen 170..370 x 300..700.
    assert tuple(int(v) for v in a[400, 200]) == (200, 40, 40)
    # A dwell holds the camera: two times inside stop 0's dwell draw
    # the same frame.
    assert draw_walkthrough_frame(wt, 0.1, plan).tobytes() == \
        draw_walkthrough_frame(wt, 0.4, plan).tobytes()
    # Mid-leg the camera has moved: the frame changes.
    assert draw_walkthrough_frame(wt, 0.5, plan).tobytes() != \
        draw_walkthrough_frame(wt, 1.5, plan).tobytes()
    # The focus ring changes the frame: same dwell, look on vs off.
    no_look = _walkthrough()
    no_look["stops"][0]["look"] = None
    plan_nl = walkthrough_plan(no_look, fps=24, walk_speed=150.0,
                               stride_px=75.0, bob_px=0.0, shake_px=0.0,
                               lag_s=0.0)
    assert draw_walkthrough_frame(wt, 0.25, plan).tobytes() != \
        draw_walkthrough_frame(no_look, 0.25, plan_nl).tobytes()
    # Times past the end clamp to the last frame.
    assert draw_walkthrough_frame(wt, 99.0, plan).tobytes() == \
        draw_walkthrough_frame(wt, 3.5, plan).tobytes()
    # Default phone-camera parameters still draw deterministically.
    plan_live = walkthrough_plan(wt, fps=24, walk_speed=150.0,
                                 stride_px=75.0)
    assert draw_walkthrough_frame(wt, 1.5, plan_live).tobytes() == \
        draw_walkthrough_frame(wt, 1.5, plan_live).tobytes()
    # A failing plan is refused instead of drawn.
    bad = _walkthrough()
    bad["stops"][1]["x"] = 2000
    bad_plan = walkthrough_plan(bad)
    try:
        draw_walkthrough_frame(bad, 0.25, bad_plan)
    except ValueError:
        pass
    else:
        raise AssertionError("failing plan drawn")


def test_render_walkthrough():
    import hashlib
    import os
    import tempfile
    from film_pipeline import render_walkthrough, walkthrough_plan
    wt = _walkthrough()
    plan = walkthrough_plan(wt, fps=24, walk_speed=150.0, stride_px=75.0)
    assert plan["frames"] == 84
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "walkthrough.mp4")
        report = render_walkthrough(wt, out, fps=24, walk_speed=150.0,
                                    stride_px=75.0)
        assert report["ok"] and report["frames"] == 84
        assert report["duration"] == 3.5
        assert report["stops"] == 2 and report["legs"] == 1
        assert report["step_hz"] == 2.0
        assert report["deterministic"] is True
        assert report["local_only"] is True
        assert len(report["sha256"]) == 64 and os.path.exists(out)
        assert os.path.getsize(out) > 1000
        digest = hashlib.sha256(open(out, "rb").read()).hexdigest()
        assert digest == report["sha256"]
        try:
            render_walkthrough(wt, out, fps=24, walk_speed=150.0,
                               stride_px=75.0)
        except ValueError:
            pass
        else:
            raise AssertionError("overwrite without flag accepted")
        bad = _walkthrough()
        bad["stops"][1]["x"] = 2000
        try:
            render_walkthrough(bad, os.path.join(tmp, "bad.mp4"),
                               fps=24)
        except ValueError:
            pass
        else:
            raise AssertionError("failing walkthrough rendered")


def _launch_slots():
    return [
        {"slot": "Hook", "shot": "dolly_in", "duration": 1.0,
         "title": "Hook"},
        {"slot": "Ask", "shot": "pan", "duration": 1.0, "title": "Ask",
         "params": {"dx": 0.2}},
        {"slot": "Work", "shot": "tracking", "duration": 1.0,
         "title": "Work", "params": {"dx": -0.2, "zoom": 0.05}},
        {"slot": "Proof", "shot": "orbit", "duration": 1.5,
         "title": "Proof", "params": {"dx": 0.15, "zoom": 0.05}},
        {"slot": "Handoff", "shot": "crane_up", "duration": 1.0,
         "title": "Handoff", "params": {"dy": -0.12}},
        {"slot": "Close", "shot": "end_lockup", "duration": 1.0,
         "title": "Close"},
    ]


def test_lens_shot_plan_validates():
    from film_pipeline import lens_shot_plan
    r = lens_shot_plan("dolly_in", 2.0)
    assert r["ok"] and r["chapter"] == 1 and r["frames"] == 48
    assert r["move"] == {"kind": "log-push-in", "zoom": 0.12}
    r = lens_shot_plan("orbit", 2.0, dx=0.2, zoom=0.08)
    assert r["ok"] and r["move"][1] == {"kind": "slow-push",
                                        "target": 1.08}
    r = lens_shot_plan("end_lockup", 1.5)
    assert r["ok"] and r["chapter"] == 8 and r["chapter_name"].startswith(
        "rhythm")
    for fn in (lambda: lens_shot_plan("dolly_zoom", 2.0, zoom=0.5),
               lambda: lens_shot_plan("dolly_in", 0.5),
               lambda: lens_shot_plan("whip_pan", 1.0, dx=0.1),
               lambda: lens_shot_plan("pan", 1.0, dx=0.0, dy=0.0),
               lambda: lens_shot_plan("crane_up", 2.0, dy=0.0),
               lambda: lens_shot_plan("pan", 1.0, dx=0.2, bogus=1),
               lambda: lens_shot_plan("no-such-shot", 1.0)):
        assert not fn()["ok"]


def test_launch_film_structure_plan():
    from film_pipeline import launch_film_structure_plan
    r = launch_film_structure_plan(_launch_slots(), fps=12)
    assert r["ok"] and r["duration"] == 6.5 and r["frames"] == 78
    assert [s["slot"] for s in r["slots"]] == [
        "Hook", "Ask", "Work", "Proof", "Handoff", "Close"]
    assert [s["start"] for s in r["slots"]] == [0.0, 1.0, 2.0, 3.0,
                                                 4.5, 5.5]
    assert r["slots"][-1]["shot"] == "end_lockup"
    bad_order = _launch_slots()
    bad_order[0], bad_order[1] = bad_order[1], bad_order[0]
    no_lockup = _launch_slots()
    no_lockup[-1] = dict(no_lockup[-1], shot="dolly_in")
    too_long = [dict(s, duration=6.0) for s in _launch_slots()]
    bad_shot = _launch_slots()
    bad_shot[2] = dict(bad_shot[2], shot="no-such-shot")
    for fn in (lambda: launch_film_structure_plan(bad_order, fps=12),
               lambda: launch_film_structure_plan(no_lockup, fps=12),
               lambda: launch_film_structure_plan(too_long, fps=12),
               lambda: launch_film_structure_plan(bad_shot, fps=12),
               lambda: launch_film_structure_plan(
                   _launch_slots()[:5], fps=12)):
        assert not fn()["ok"]


def test_render_launch_film():
    import os
    import tempfile

    import numpy as np

    from film_pipeline import (draw_lens_shot_frame, lens_shot_plan,
                               launch_film_structure_plan,
                               render_launch_film)
    plan = launch_film_structure_plan(_launch_slots(), fps=12)
    assert plan["ok"]
    hook = plan["slots"][0]
    a = draw_lens_shot_frame(hook["shot_plan"], 0.0, hook)
    b = draw_lens_shot_frame(hook["shot_plan"], 0.9, hook)
    assert a.shape == (960, 540, 3)
    assert np.abs(a.astype(int) - b.astype(int)).mean() > 0.1, \
        "dolly_in must move the picture"
    lockup = plan["slots"][-1]
    c = draw_lens_shot_frame(lockup["shot_plan"], 0.0, lockup)
    d = draw_lens_shot_frame(lockup["shot_plan"], 0.9, lockup)
    assert np.array_equal(c, d), "end_lockup must hold still"
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "launch.mp4")
        rep = render_launch_film(plan, out, fps=12, overwrite=False)
        assert rep["ok"] and rep["frames"] == 78
        assert rep["deterministic"] and len(rep["sha256"]) == 64
        assert rep["slots"] == ["Hook", "Ask", "Work", "Proof",
                                "Handoff", "Close"]
        assert os.path.getsize(out) > 1000
        try:
            render_launch_film(plan, out, fps=12, overwrite=False)
            raise AssertionError("overwrite without flag rendered")
        except ValueError:
            pass


def _animatic_shots():
    return [
        {"id": "hook", "prompt": "A pen draws a sunrise in code",
         "say": "The Living Pen draws every frame in code.",
         "camera_intent": "Slow push-in on the drawing hand.",
         "duration": 1.5, "upgrade": False,
         "first_keyframe": "hook_first.png",
         "last_keyframe": "hook_last.png"},
        {"id": "craft", "prompt": "Code lines become hills and light",
         "say": "No camera, no footage, just Python.",
         "camera_intent": "Gentle pan left across the scene.",
         "duration": 1.5, "upgrade": True},
        {"id": "close", "prompt": "The finished film holds on screen",
         "say": "Light and timing.",
         "camera_intent": "Static lockup, hold the frame.",
         "duration": 1.5, "upgrade": False,
         "first_keyframe": "close_first.png",
         "last_keyframe": "close_last.png"},
    ]


def test_vo_word_budget_plan_refuses_over_budget():
    from film_pipeline import vo_word_budget_plan
    script = " ".join(f"word{i}" for i in range(40))
    refused = vo_word_budget_plan(script, 10.0, aspect="9:16")
    assert not refused["ok"]
    assert refused["word_budget"] == 25
    assert refused["words_to_cut"] == 15
    assert refused["cut_words"] == [f"word{i}" for i in range(25, 40)]
    ok = vo_word_budget_plan("The Living Pen draws every frame",
                             10.0, aspect="9:16")
    assert ok["ok"] and ok["word_count"] == 6
    assert ok["headroom_words"] == 19
    assert (ok["width"], ok["height"]) == (540, 960)
    wide = vo_word_budget_plan("One two three", 10.0, aspect="16:9")
    assert (wide["width"], wide["height"]) == (960, 540)
    bad_aspect = vo_word_budget_plan("One two three", 10.0, aspect="4:3")
    assert not bad_aspect["ok"]
    assert any("aspect" in e for e in bad_aspect["errors"])


def test_upgrade_manifest_plan_greybox_rules():
    from film_pipeline import upgrade_manifest_plan
    bad_keyframe = [dict(_animatic_shots()[1],
                         first_keyframe="craft_first.png")]
    refused = upgrade_manifest_plan(bad_keyframe)
    assert not refused["ok"]
    assert any("greybox" in e for e in refused["errors"])
    bad_code = [dict(_animatic_shots()[0], first_keyframe="",
                     last_keyframe="")]
    refused2 = upgrade_manifest_plan(bad_code)
    assert not refused2["ok"]
    assert any("keyframe" in e for e in refused2["errors"])
    plan = upgrade_manifest_plan(_animatic_shots(), fps=12)
    assert plan["ok"] and plan["total_seconds"] == 4.5
    assert plan["frames"] == 54 and plan["greybox_count"] == 1
    assert [s["start"] for s in plan["shots"]] == [0.0, 1.5, 3.0]
    assert plan["shots"][1]["first_keyframe"] == ""


def test_render_animatic_deterministic_and_greybox():
    import numpy as np
    import tempfile

    from film_pipeline import (draw_animatic_frame, render_animatic,
                               upgrade_manifest_plan)
    plan = upgrade_manifest_plan(_animatic_shots(), fps=12)
    assert plan["ok"]
    a = draw_animatic_frame(plan, 0.75)
    b = draw_animatic_frame(plan, 0.75)
    assert np.array_equal(a, b), "animatic frame must be deterministic"
    assert a.shape == (960, 540, 3)
    teal = a[395, 270].astype(int)
    assert teal[2] - teal[0] > 30, f"code plate must be teal, got {teal}"
    grey = draw_animatic_frame(plan, 2.25)[395, 270].astype(int)
    assert max(grey) - min(grey) < 12, f"greybox plate must be grey, {grey}"
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "animatic.mp4")
        rep = render_animatic(plan, out, fps=12, overwrite=False)
        assert rep["ok"] and rep["frames"] == 54
        assert rep["deterministic"] and len(rep["sha256"]) == 64
        assert rep["shots"] == ["hook", "craft", "close"]
        assert rep["greybox_count"] == 1
        assert os.path.getsize(out) > 1000
        try:
            render_animatic(plan, out, fps=12, overwrite=False)
            raise AssertionError("overwrite without flag rendered")
        except ValueError:
            pass


def _style_grammar(fps=12, duration=2.0, silence_first=True):
    from film_pipeline import story_grammar_plan
    return story_grammar_plan("chronology", [
        {"id": "dawn", "text": "The spark wakes at dawn",
         "duration": 1.0, "silence": silence_first, "state": "asleep"},
        {"id": "rise", "text": "The spark rises over the hill",
         "duration": 1.0, "silence": False, "state": "awake"}],
        duration, hero="spark", fps=fps)


def test_style_kit_plan_accepts_and_rejects():
    from film_pipeline import style_kit_plan
    for style in ("cut_paper", "crosshatch", "riso", "sketchbook",
                  "math", "pixel", "isometric"):
        kit = style_kit_plan(style)
        assert kit["ok"], kit["errors"]
        assert kit["kit"]["style"] == style
        assert kit["kit"]["paper"] and kit["kit"]["inks"]
    assert style_kit_plan("riso")["kit"]["inks"] and \
        len(style_kit_plan("riso")["kit"]["inks"]) == 3
    bad = style_kit_plan("watercolour")
    assert not bad["ok"] and any("style must be" in e
                                 for e in bad["errors"])
    bad = style_kit_plan("crosshatch", line_weight=0)
    assert not bad["ok"] and any("line_weight" in e
                                 for e in bad["errors"])
    bad = style_kit_plan("riso", inks=[(0, 0, 0), (255, 255, 255)])
    assert not bad["ok"] and any("three inks" in e
                                 for e in bad["errors"])
    bad = style_kit_plan("pixel", pixel_scale=9)
    assert not bad["ok"] and any("pixel_scale" in e
                                 for e in bad["errors"])
    bad = style_kit_plan("riso", misregistration=7)
    assert not bad["ok"] and any("misregistration" in e
                                 for e in bad["errors"])
    bad = style_kit_plan("cut_paper", seed=-1)
    assert not bad["ok"] and any("seed" in e for e in bad["errors"])


def test_story_grammar_plan_rules():
    from film_pipeline import story_grammar_plan
    plan = _style_grammar()
    assert plan["ok"], plan["errors"]
    assert plan["total_seconds"] == 2.0 and plan["frames"] == 24
    assert [b["start"] for b in plan["beats"]] == [0.0, 1.0]
    assert plan["beats"][0]["silence"] is True
    bad = _style_grammar(silence_first=False)
    assert not bad["ok"] and any("silence before the payoff" in e
                                 for e in bad["errors"])
    bad = story_grammar_plan("chronology", [
        {"id": "a", "text": "The spark sleeps", "duration": 1.0,
         "silence": True, "state": "asleep"},
        {"id": "b", "text": "The spark still sleeps", "duration": 1.0,
         "silence": False, "state": "asleep"}],
        2.0, hero="spark", fps=12)
    assert not bad["ok"] and any("start changed" in e
                                 for e in bad["errors"])
    bad = story_grammar_plan("chronology", [
        {"id": "a", "text": "The spark wakes", "duration": 1.0,
         "silence": True, "state": "asleep"},
        {"id": "b", "text": "The sun rises", "duration": 1.0,
         "silence": False, "state": "awake"}],
        2.0, hero="spark", fps=12)
    assert not bad["ok"] and any("one constant" in e
                                 for e in bad["errors"])
    bad = story_grammar_plan("chronology", [
        {"id": "a", "text": "The spark wakes", "duration": 1.0,
         "silence": True, "state": "asleep"},
        {"id": "b", "text": "The spark rises", "duration": 1.0,
         "silence": False, "state": "awake"}],
        3.0, hero="spark", fps=12)
    assert not bad["ok"] and any("sum to" in e for e in bad["errors"])
    bad = story_grammar_plan("opera", [
        {"id": "a", "text": "The spark wakes", "duration": 1.0,
         "silence": True, "state": "asleep"},
        {"id": "b", "text": "The spark rises", "duration": 1.0,
         "silence": False, "state": "awake"}],
        2.0, hero="spark", fps=12)
    assert not bad["ok"] and any("format must be" in e
                                 for e in bad["errors"])


def test_render_style_piece_styles_and_boil():
    import numpy as np
    import tempfile

    from film_pipeline import (draw_style_frame, render_style_piece,
                               style_kit_plan, style_piece_frame_hash)
    grammar = _style_grammar()
    assert grammar["ok"]
    cross = style_kit_plan("crosshatch")
    pixel = style_kit_plan("pixel")
    riso = style_kit_plan("riso")
    # Determinism: same kit, grammar and t give the same frame.
    a = draw_style_frame(cross, grammar, 0.5)
    b = draw_style_frame(cross, grammar, 0.5)
    assert np.array_equal(a, b), "style frame must be deterministic"
    assert a.shape == (960, 540, 3)
    # Boil on 2s: the ink line holds for two frames, then moves.
    # (Compare the hero crop only: the progress bar moves every
    # frame by design.)
    def hero_crop(frame):
        return frame[200:560, 120:420]
    assert np.array_equal(
        hero_crop(draw_style_frame(cross, grammar, 0.0)),
        hero_crop(draw_style_frame(cross, grammar, 1 / 12)))
    assert not np.array_equal(
        hero_crop(draw_style_frame(cross, grammar, 0.0)),
        hero_crop(draw_style_frame(cross, grammar, 2 / 12)))
    # Frame hash: stable across calls, moves across styles and across
    # a riso misregistration change.
    h1 = style_piece_frame_hash(cross, grammar, 0.5)
    assert h1 == style_piece_frame_hash(cross, grammar, 0.5)
    assert len(h1) == 64
    assert h1 != style_piece_frame_hash(pixel, grammar, 0.5)
    riso_shifted = style_kit_plan("riso", misregistration=5)
    assert style_piece_frame_hash(riso, grammar, 0.5) != \
        style_piece_frame_hash(riso_shifted, grammar, 0.5)
    with tempfile.TemporaryDirectory() as tmp:
        for kit, name in ((cross, "crosshatch"), (pixel, "pixel"),
                          (riso, "riso")):
            out = os.path.join(tmp, f"style_{name}.mp4")
            rep = render_style_piece(kit, grammar, out, fps=12,
                                     overwrite=False)
            assert rep["ok"] and rep["frames"] == 24, rep
            assert rep["deterministic"] and len(rep["sha256"]) == 64
            assert rep["style"] == name and rep["beats"] == ["dawn",
                                                             "rise"]
            assert os.path.getsize(out) > 1000
            try:
                render_style_piece(kit, grammar, out, fps=12,
                                   overwrite=False)
                raise AssertionError("overwrite without flag rendered")
            except ValueError:
                pass


def _scrub_contract():
    from film_pipeline import concept_contract_plan
    return concept_contract_plan(
        {"name": "Lantern", "identity": ["brass body", "warm glass"],
         "parts": ["cap", "glass", "ring", "base"]},
        "warm workshop", "parts separate as you scroll",
        "separate", "scroll", "scrub",
        ["brass stays brass", "glass stays warm"])


def _scrub_timeline():
    from film_pipeline import scrub_timeline_plan
    return scrub_timeline_plan([
        {"progress": 0.0, "state": "assembled",
         "label": "the lantern whole"},
        {"progress": 0.5, "state": "opening",
         "label": "parts lift apart"},
        {"progress": 1.0, "state": "exploded",
         "label": "every part on show"}], 3.0, fps=24)


def test_concept_contract_plan_accepts_and_rejects():
    from film_pipeline import concept_contract_plan
    contract = _scrub_contract()
    assert contract["ok"] and contract["errors"] == []
    assert contract["contract"]["subject"]["parts"] == [
        "cap", "glass", "ring", "base"]
    assert contract["contract"]["driver"] == "scroll"
    assert contract["contract"]["fallback"] == "static_first_frame"
    bad = concept_contract_plan(
        {"name": " ", "identity": ["x"], "parts": ["a", "b"]},
        "s", "m", "separate", "scroll", "scrub", ["c"])
    assert not bad["ok"] and "subject name" in bad["errors"][0]
    bad = concept_contract_plan(
        {"name": "L", "identity": [], "parts": ["a", "b"]},
        "s", "m", "separate", "scroll", "scrub", ["c"])
    assert not bad["ok"] and "identity" in bad["errors"][0]
    bad = concept_contract_plan(
        {"name": "L", "identity": ["x"], "parts": ["only-one"]},
        "s", "m", "separate", "scroll", "scrub", ["c"])
    assert not bad["ok"] and "parts" in bad["errors"][0]
    bad = concept_contract_plan(
        {"name": "L", "identity": ["x"], "parts": ["a", "b"]},
        "s", "m", "separate", "mouse", "scrub", ["c"])
    assert not bad["ok"] and "driver" in bad["errors"][0]
    bad = concept_contract_plan(
        {"name": "L", "identity": ["x"], "parts": ["a", "b"]},
        "s", "m", "baked-in", "scroll", "scrub", ["c"])
    assert not bad["ok"] and "background_owner" in bad["errors"][0]
    bad = concept_contract_plan(
        {"name": "L", "identity": ["x"], "parts": ["a", "b"]},
        "s", "m", "separate", "scroll", "scrub", ["c"],
        fallback="vanish")
    assert not bad["ok"] and "fallback" in bad["errors"][0]


def test_scrub_timeline_plan_rejects_bad():
    from film_pipeline import scrub_timeline_plan
    timeline = _scrub_timeline()
    assert timeline["ok"] and timeline["errors"] == []
    assert timeline["frames"] == 72
    assert [s["from_state"] for s in timeline["segments"]] == [
        "assembled", "opening"]
    assert timeline["segments"][0]["frames"] == 36
    too_few = scrub_timeline_plan([
        {"progress": 0.0, "state": "a", "label": "start"},
        {"progress": 1.0, "state": "b", "label": "end"}], 3.0)
    assert not too_few["ok"] and "three keyframes" in too_few["errors"][0]
    no_start = scrub_timeline_plan([
        {"progress": 0.1, "state": "a", "label": "start"},
        {"progress": 0.5, "state": "b", "label": "mid"},
        {"progress": 1.0, "state": "c", "label": "end"}], 3.0)
    assert not no_start["ok"] and "0.0" in no_start["errors"][0]
    no_end = scrub_timeline_plan([
        {"progress": 0.0, "state": "a", "label": "start"},
        {"progress": 0.5, "state": "b", "label": "mid"},
        {"progress": 0.9, "state": "c", "label": "end"}], 3.0)
    assert not no_end["ok"] and "1.0" in no_end["errors"][0]
    backwards = scrub_timeline_plan([
        {"progress": 0.0, "state": "a", "label": "start"},
        {"progress": 0.6, "state": "b", "label": "mid"},
        {"progress": 0.5, "state": "c", "label": "end"},
        {"progress": 1.0, "state": "d", "label": "done"}], 3.0)
    assert not backwards["ok"] and "increase" in backwards["errors"][0]
    duplicate = scrub_timeline_plan([
        {"progress": 0.0, "state": "a", "label": "start"},
        {"progress": 0.5, "state": "a", "label": "same again"},
        {"progress": 1.0, "state": "b", "label": "end"}], 3.0)
    assert not duplicate["ok"] and "duplicate-frame" in duplicate["errors"][0]


def test_scrub_piece_renders_and_hashes():
    from film_pipeline import (concept_contract_plan, draw_scrub_frame,
                               render_scrub_piece, scrub_piece_frame_hash)
    contract = _scrub_contract()
    timeline = _scrub_timeline()
    h0 = scrub_piece_frame_hash(contract, timeline, 0.0)
    assert h0 == scrub_piece_frame_hash(contract, timeline, 0.0)
    assert len(h0) == 64
    assert h0 != scrub_piece_frame_hash(contract, timeline, 0.5)
    assert h0 != scrub_piece_frame_hash(contract, timeline, 1.0)
    other = concept_contract_plan(
        {"name": "Lantern", "identity": ["brass body", "warm glass"],
         "parts": ["cap", "glass", "ring"]},
        "warm workshop", "parts separate as you scroll",
        "separate", "scroll", "scrub",
        ["brass stays brass", "glass stays warm"])
    assert scrub_piece_frame_hash(other, timeline, 0.5) != \
        scrub_piece_frame_hash(contract, timeline, 0.5)
    import numpy as np
    import tempfile
    start = draw_scrub_frame(contract, timeline, 0.0)
    end = draw_scrub_frame(contract, timeline, 1.0)
    assert start.shape == (960, 540, 3) and end.shape == (960, 540, 3)
    assert not np.array_equal(start, end)
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "scrub.mp4")
        rep = render_scrub_piece(contract, timeline, out, fps=24,
                                 overwrite=False)
        assert rep["ok"] and rep["frames"] == 72, rep
        assert rep["deterministic"] and len(rep["sha256"]) == 64
        assert rep["driver"] == "scroll"
        assert rep["states"] == ["assembled", "opening", "exploded"]
        assert os.path.getsize(out) > 1000
        try:
            render_scrub_piece(contract, timeline, out, fps=24,
                               overwrite=False)
            raise AssertionError("overwrite without flag rendered")
        except ValueError:
            pass

def _graph_plan():
    from film_pipeline import graph_countup_plan
    return graph_countup_plan([
        {"label": "Jan 26", "value": 1200},
        {"label": "Mar 26", "value": 2100},
        {"label": "May 26", "value": 3400},
        {"label": "Jul 26", "value": 5000},
        {"label": "Sep 26", "value": 9000},
        {"label": "Nov 26", "value": 24000},
        {"label": "Jan 27", "value": 51000},
        {"label": "Mar 27", "value": 78000},
        {"label": "May 27", "value": 100000}],
        4.0, fps=24, caption="0 to 100K followers in 9 months")


def _graph_sheet():
    from film_pipeline import safe_area_contact_sheet_plan
    return safe_area_contact_sheet_plan([0.0, 1.0, 2.0, 3.0, 4.0],
                                        4.0, fps=24, cols=3)


def test_graph_countup_plan_accepts_and_rejects():
    from film_pipeline import graph_countup_plan
    plan = _graph_plan()
    assert plan["ok"] and plan["errors"] == []
    assert plan["frames"] == 96
    assert plan["final_formatted"] == "100K"
    assert [p["formatted"] for p in plan["points"]] == [
        "1.2K", "2.1K", "3.4K", "5K", "9K", "24K", "51K", "78K",
        "100K"]
    assert plan["points"][0]["t"] == 0.0
    assert plan["points"][-1]["t"] == 4.0
    # Plot, big number and caption all sit inside the safe area:
    # the big number starts at safe_bottom - 150 and the caption
    # line ends 16 px above the bottom UI band.
    assert plan["plot"]["y0"] >= plan["safe_top"]
    assert plan["safe_bottom"] - 150 + 116 + 18 <= plan["safe_bottom"]
    assert plan["plot"]["y1"] <= plan["safe_bottom"] - 220
    one = graph_countup_plan([{"label": "A", "value": 1}], 3.0)
    assert not one["ok"] and "2..12" in one["errors"][0]
    flat = graph_countup_plan([
        {"label": "A", "value": 5}, {"label": "B", "value": 5}], 3.0)
    assert not flat["ok"] and "strictly increasing" in flat["errors"][0]
    falling = graph_countup_plan([
        {"label": "A", "value": 9}, {"label": "B", "value": 2}], 3.0)
    assert not falling["ok"] and "strictly increasing" in falling["errors"][0]
    bad_theme = graph_countup_plan([
        {"label": "A", "value": 1}, {"label": "B", "value": 2}],
        3.0, theme="neon")
    assert not bad_theme["ok"] and "theme" in bad_theme["errors"][0]
    short = graph_countup_plan([
        {"label": "A", "value": 1}, {"label": "B", "value": 2}], 1.0)
    assert not short["ok"] and "duration" in short["errors"][0]
    dup = graph_countup_plan([
        {"label": "A", "value": 1}, {"label": "A", "value": 2}], 3.0)
    assert not dup["ok"] and "unique" in dup["errors"][0]


def test_safe_area_contact_sheet_plan_accepts_and_rejects():
    from film_pipeline import safe_area_contact_sheet_plan
    sheet = _graph_sheet()
    assert sheet["ok"] and sheet["errors"] == []
    assert sheet["rows"] == 2 and sheet["cols"] == 3
    assert sheet["sheet_w"] == 8 * 2 + 3 * 180 + 2 * 8
    assert sheet["safe_top_frac"] == 0.14
    assert sheet["safe_bottom_frac"] == 0.14
    assert sheet["cells"][0]["t"] == 0.0
    assert sheet["cells"][-1]["t"] == 4.0
    # Safe-band edges sit 14% inside each thumbnail.
    cell = sheet["cells"][0]
    assert cell["safe_top_y"] - cell["y"] == round(320 * 0.14)
    assert cell["y"] + 320 - cell["safe_bottom_y"] \
        == round(320 * 0.14)
    unsorted = safe_area_contact_sheet_plan([2.0, 1.0], 4.0)
    assert not unsorted["ok"] and "increasing" in unsorted["errors"][0]
    outside = safe_area_contact_sheet_plan([0.0, 5.0], 4.0)
    assert not outside["ok"] and "inside" in outside["errors"][0]
    no_cols = safe_area_contact_sheet_plan([1.0], 4.0, cols=0)
    assert not no_cols["ok"] and "cols" in no_cols["errors"][0]
    empty = safe_area_contact_sheet_plan([], 4.0)
    assert not empty["ok"] and "1..24" in empty["errors"][0]


def test_graph_countup_renders_and_hashes():
    from film_pipeline import (draw_graph_frame, graph_countup_plan,
                               graph_frame_hash, render_graph_countup)
    plan = _graph_plan()
    sheet = _graph_sheet()
    h0 = graph_frame_hash(plan, 0.0)
    assert h0 == graph_frame_hash(plan, 0.0)
    assert len(h0) == 64
    assert h0 != graph_frame_hash(plan, 2.0)
    assert h0 != graph_frame_hash(plan, 4.0)
    other = graph_countup_plan([
        {"label": "Jan", "value": 1200},
        {"label": "May", "value": 100000}], 4.0, fps=24)
    assert graph_frame_hash(other, 2.0) != graph_frame_hash(plan, 2.0)
    import numpy as np
    import tempfile
    start = draw_graph_frame(plan, 0.0)
    end = draw_graph_frame(plan, 4.0)
    assert start.shape == (960, 540, 3) and end.shape == (960, 540, 3)
    assert not np.array_equal(start, end)
    # The tip dot is the accent colour at the last point at t=end.
    last = plan["points"][-1]
    assert tuple(end[int(last["y"]), int(last["x"])]) == (37, 99, 235)
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "graph.mp4")
        sheet_out = os.path.join(tmp, "graph_sheet.jpg")
        rep = render_graph_countup(plan, sheet, out, sheet_out, fps=24,
                                   overwrite=False)
        assert rep["ok"] and rep["frames"] == 96, rep
        assert rep["deterministic"] and len(rep["sha256"]) == 64
        assert len(rep["sheet_sha256"]) == 64
        assert rep["final_value"] == "100K"
        assert os.path.getsize(out) > 1000
        assert os.path.getsize(sheet_out) > 1000
        from PIL import Image
        with Image.open(sheet_out) as im:
            assert im.size == (sheet["sheet_w"], sheet["sheet_h"])
        # The safe-area dashed lines are red: check the in-memory
        # sheet (the saved JPEG softens thin lines) -- red pixels
        # sit on the top band edge of the first cell.
        from film_pipeline import _graph_contact_sheet
        pixels = np.asarray(_graph_contact_sheet(plan, sheet))
        cell = sheet["cells"][0]
        band = pixels[cell["safe_top_y"] - 1:cell["safe_top_y"] + 2,
                      cell["x"]:cell["x"] + sheet["thumb_w"]]
        red = (band[:, :, 0].astype(int) > 180) \
            & (band[:, :, 1].astype(int) < 120) \
            & (band[:, :, 2].astype(int) < 120)
        assert red.any()
        try:
            render_graph_countup(plan, sheet, out, sheet_out, fps=24,
                                 overwrite=False)
            raise AssertionError("overwrite without flag rendered")
        except ValueError:
            pass


def _math_plan():
    from film_pipeline import math_explainer_plan
    plan = math_explainer_plan(
        "x^2", -3.0, 3.0,
        ["y = x^2", "y = (x + 1)^2", "y = x^2 + 2x + 1"],
        4.0, fps=24, title="How a square grows")
    assert plan["ok"], plan["errors"]
    return plan


def test_math_explainer_plan_accepts_and_rejects():
    from film_pipeline import (_MATH_SAMPLES, _math_step_at,
                               math_explainer_plan)
    plan = _math_plan()
    assert plan["frames"] == 96
    assert len(plan["samples"]) == _MATH_SAMPLES
    assert plan["create_end"] == 1.4  # 0.35 * 4.0
    assert plan["track_start"] == 1.4 and plan["track_end"] == 3.4
    # Steps tile the duration evenly.
    assert plan["steps"][0] == {"text": "y = x^2", "start": 0.0,
                                "end": round(4.0 / 3, 6)}
    assert plan["steps"][-1]["end"] == 4.0
    assert _math_step_at(plan, 0.0) == 0
    assert _math_step_at(plan, 2.0) == 1
    assert _math_step_at(plan, 4.0) == 2
    # The sampled curve stays inside the plot box.
    for s in plan["samples"]:
        assert plan["plot"]["x0"] <= s["px"] <= plan["plot"]["x1"]
        assert plan["plot"]["y0"] <= s["py"] <= plan["plot"]["y1"]
    # The curve is the parabola: y = x^2 at the sampled points.
    assert abs(plan["samples"][0]["y"] - 9.0) < 0.01
    assert abs(plan["samples"][len(plan["samples"]) // 2]["y"]
               - 0.0) < 0.05
    bad_fn = math_explainer_plan(
        "tan", -3.0, 3.0, ["y = tan x", "y = tan x"], 4.0)
    assert not bad_fn["ok"] and "function" in bad_fn["errors"][0]
    bad_range = math_explainer_plan(
        "x^2", 3.0, -3.0, ["a", "b"], 4.0)
    assert not bad_range["ok"] and "x_min" in bad_range["errors"][0]
    # log over a domain that crosses zero is refused and named.
    bad_domain = math_explainer_plan(
        "log", -1.0, 1.0, ["y = log x", "y = log x"], 4.0)
    assert not bad_domain["ok"] \
        and "undefined" in bad_domain["errors"][0]
    one_step = math_explainer_plan(
        "x^2", -3.0, 3.0, ["y = x^2"], 4.0)
    assert not one_step["ok"] and "2..6" in one_step["errors"][0]
    long_step = math_explainer_plan(
        "x^2", -3.0, 3.0,
        ["y = x^2", "y = x^2 + 2x + 1 + 3x + 4x + 5"], 4.0)
    assert not long_step["ok"] and "28 characters" in long_step["errors"][0]
    bad_theme = math_explainer_plan(
        "x^2", -3.0, 3.0, ["a", "b"], 4.0, theme="neon")
    assert not bad_theme["ok"] and "theme" in bad_theme["errors"][0]
    short = math_explainer_plan(
        "x^2", -3.0, 3.0, ["a", "b"], 1.0)
    assert not short["ok"] and "duration" in short["errors"][0]


def test_math_explainer_frame_determinism_and_tracker():
    from film_pipeline import (_math_eval, draw_math_frame,
                               math_frame_hash)
    import numpy as np
    plan = _math_plan()
    h0 = math_frame_hash(plan, 0.5)
    assert h0 == math_frame_hash(plan, 0.5) and len(h0) == 64
    assert h0 != math_frame_hash(plan, 2.0)
    assert h0 != math_frame_hash(plan, 4.0)
    start = draw_math_frame(plan, 0.0)
    mid = draw_math_frame(plan, 2.0)
    end = draw_math_frame(plan, 4.0)
    assert start.shape == (960, 540, 3)
    assert end.shape == (960, 540, 3)
    assert not np.array_equal(start, end)
    # The curve grows with the Create window: more accent pixels
    # once the curve is drawn than before it starts.
    accent = (37, 99, 235)

    def accent_count(arr):
        return int(((arr[:, :, 0] == 37) & (arr[:, :, 1] == 99)
                    & (arr[:, :, 2] == 235)).sum())

    assert accent_count(mid) > accent_count(start)
    assert accent_count(end) >= accent_count(mid)
    # The tracker dot sits on the curve at the end: x = x_max, y = 9.
    last = plan["samples"][-1]
    assert tuple(end[int(round(last["py"])),
                     int(round(last["px"]))]) == accent
    # Before the track window there is no dot: the last sample's
    # pixel is still the plain background at t=0.
    assert tuple(start[int(round(last["py"])),
                       int(round(last["px"]))]) == (255, 255, 255)
    # Mid-track the dot is on the sampled curve too: find the sample
    # nearest the tracker's x and check its pixel is the accent dot.
    from film_pipeline import _math_smooth
    q = _math_smooth((2.0 - plan["track_start"])
                     / (plan["track_end"] - plan["track_start"]))
    x = plan["x_min"] + q * (plan["x_max"] - plan["x_min"])
    assert abs(_math_eval("x^2", x)
               - min(plan["samples"],
                     key=lambda s: abs(s["x"] - x))["y"]) < 0.05
    near = min(plan["samples"], key=lambda s: abs(s["x"] - x))
    assert tuple(mid[int(round(near["py"])),
                     int(round(near["px"]))]) == accent


def test_render_math_explainer():
    from film_pipeline import (draw_math_frame, render_math_explainer)
    import numpy as np
    import tempfile
    plan = _math_plan()
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "math.mp4")
        png = os.path.join(tmp, "math_last.png")
        rep = render_math_explainer(plan, out, png, fps=24,
                                    overwrite=False)
        assert rep["ok"] and rep["frames"] == 96, rep
        assert rep["deterministic"] and len(rep["sha256"]) == 64
        assert len(rep["png_sha256"]) == 64
        assert rep["function"] == "x^2" and rep["steps"] == 3
        assert os.path.getsize(out) > 1000
        assert os.path.getsize(png) > 1000
        from PIL import Image
        with Image.open(png) as im:
            assert im.size == (540, 960)
            # The saved last frame is the frame at t=duration.
            assert np.array_equal(
                np.asarray(im.convert("RGB")),
                draw_math_frame(plan, 4.0))
        try:
            render_math_explainer(plan, out, png, fps=24,
                                  overwrite=False)
            raise AssertionError("overwrite without flag rendered")
        except ValueError:
            pass


def _taste_plan(mode="high-end", variance=8, motion=6, density=4):
    from film_pipeline import taste_dials_plan
    plan = taste_dials_plan(
        mode, variance, motion, density, "A reel with taste",
        "Three dials, five modes, zero defaults",
        ["Asymmetric title", "Staggered cards", "Spring motion"],
        "Try the dials", 4.0, fps=24)
    assert plan["ok"], plan["errors"]
    return plan


def test_taste_dials_plan_accepts_and_rejects():
    from film_pipeline import taste_dials_plan
    plan = _taste_plan()
    assert plan["frames"] == 96
    assert plan["easing"] == "slide"  # motion 6
    assert plan["title_x"] == 28 + 7 * 10  # variance 8
    assert len(plan["chips"]) == 2  # density 4
    assert plan["chips"][0] == "high-end"
    assert plan["chips"][1] == "V8 M6 D4"
    # AIDA slots tile the duration in order.
    aida = plan["aida"]
    assert aida["attention"] == {"start": 0.0, "end": 1.0}
    assert aida["interest"] == {"start": 1.0, "end": 2.0}
    assert aida["desire"] == {"start": 2.0, "end": 3.4}
    assert aida["action"] == {"start": 3.4, "end": 4.0}
    # Cards are staggered, never equal, and stay inside the canvas.
    widths = [c["w"] for c in plan["cards"]]
    assert len(set(widths)) == len(widths)
    for card in plan["cards"]:
        assert 28 <= card["x"]
        assert card["x"] + card["w"] <= 540 - 28
        assert card["y"] + card["h"] <= plan["cta_y"] - 8
    # Dials map to easing and chip count.
    assert _taste_plan(motion=2)["easing"] == "fade"
    assert _taste_plan(motion=9)["easing"] == "spring"
    assert len(_taste_plan(density=2)["chips"]) == 1
    assert len(_taste_plan(density=9)["chips"]) == 3
    assert _taste_plan(variance=1)["title_x"] == 28
    assert _taste_plan(variance=10)["title_x"] == 118
    # The anti-default discipline refuses the banned defaults.
    base = dict(mode="high-end", variance=8, motion=6, density=4,
                headline="A reel with taste",
                subline="Three dials, five modes, zero defaults",
                points=["Asymmetric title", "Staggered cards"],
                cta="Try the dials", duration=4.0)
    purple = taste_dials_plan(**dict(base, background="purple-gradient"))
    assert not purple["ok"] and "purple-gradient" in purple["errors"][0]
    mesh = taste_dials_plan(**dict(base, background="dark-mesh"))
    assert not mesh["ok"] and "dark-mesh" in mesh["errors"][0]
    centred = taste_dials_plan(**dict(base, hero="centered"))
    assert not centred["ok"] and "centered hero" in centred["errors"][0]
    equal = taste_dials_plan(**dict(base, layout="three-equal-cards"))
    assert not equal["ok"] and "three equal" in equal["errors"][0]
    inter = taste_dials_plan(**dict(base, typeface="inter"))
    assert not inter["ok"] and "Inter" in inter["errors"][0]
    bad_mode = taste_dials_plan(**dict(base, mode="neon"))
    assert not bad_mode["ok"] and "mode" in bad_mode["errors"][0]
    bad_dial = taste_dials_plan(**dict(base, variance=11))
    assert not bad_dial["ok"] and "variance" in bad_dial["errors"][0]
    one_point = taste_dials_plan(**dict(base, points=["Only one"]))
    assert not one_point["ok"] and "2..6" in one_point["errors"][0]
    # Low variance allows a centred hero: the dial means centred.
    calm = taste_dials_plan(**dict(base, variance=3, hero="centered"))
    assert calm["ok"], calm["errors"]


def test_taste_dials_frame_determinism_and_layout():
    from film_pipeline import (draw_taste_frame, taste_frame_hash)
    import numpy as np
    plan = _taste_plan()
    h0 = taste_frame_hash(plan, 0.5)
    assert h0 == taste_frame_hash(plan, 0.5) and len(h0) == 64
    assert h0 != taste_frame_hash(plan, 2.0)
    assert h0 != taste_frame_hash(plan, 4.0)
    start = draw_taste_frame(plan, 0.0)
    mid = draw_taste_frame(plan, 2.0)
    end = draw_taste_frame(plan, 4.0)
    assert start.shape == (960, 540, 3)
    assert end.shape == (960, 540, 3)
    assert not np.array_equal(start, end)
    # The headline is drawn in ink at the end, not at the start.
    ink = plan["palette"]["ink"]
    band = end[plan["headline_y"]:plan["headline_y"]
               + plan["title_size"], :]
    ink_px = int(((band[:, :, 0] == ink[0])
                  & (band[:, :, 1] == ink[1])
                  & (band[:, :, 2] == ink[2])).sum())
    assert ink_px > 50
    band0 = start[plan["headline_y"]:plan["headline_y"]
                  + plan["title_size"], :]
    assert int(((band0[:, :, 0] == ink[0])
                & (band0[:, :, 1] == ink[1])
                & (band0[:, :, 2] == ink[2])).sum()) == 0
    # Cards are fully invisible before the Desire slot: no accent
    # outline leaks through (regression: outlines once drew at
    # full strength while the fill was still faded out).
    accent = plan["palette"]["accent"]
    card_zone = start[plan["cards_y0"]:
                      plan["cards"][-1]["y"] + plan["card_h"], :]
    assert int(((card_zone[:, :, 0] == accent[0])
                & (card_zone[:, :, 1] == accent[1])
                & (card_zone[:, :, 2] == accent[2])).sum()) == 0
    # The CTA pill carries the accent at the end, not at the start.
    cta = end[plan["cta_y"]:plan["cta_y"] + plan["cta_h"], :]
    assert int(((cta[:, :, 0] == accent[0])
                & (cta[:, :, 1] == accent[1])
                & (cta[:, :, 2] == accent[2])).sum()) > 200
    cta0 = start[plan["cta_y"]:plan["cta_y"] + plan["cta_h"], :]
    assert int(((cta0[:, :, 0] == accent[0])
                & (cta0[:, :, 1] == accent[1])
                & (cta0[:, :, 2] == accent[2])).sum()) == 0
    # Variance moves the layout: a calm reel is not the same frame.
    assert taste_frame_hash(_taste_plan(variance=1), 4.0) != h0
    # Mode changes the palette: brutalist is not the same frame.
    assert taste_frame_hash(_taste_plan(mode="brutalist"), 4.0) != h0


def test_render_taste_reel():
    from film_pipeline import (draw_taste_frame, render_taste_reel)
    import numpy as np
    import tempfile
    plan = _taste_plan()
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "taste.mp4")
        png = os.path.join(tmp, "taste_last.png")
        rep = render_taste_reel(plan, out, png, fps=24,
                                overwrite=False)
        assert rep["ok"] and rep["frames"] == 96, rep
        assert rep["deterministic"] and len(rep["sha256"]) == 64
        assert len(rep["png_sha256"]) == 64
        assert rep["mode"] == "high-end" and rep["easing"] == "slide"
        assert rep["chips"] == 2 and rep["points"] == 3
        assert os.path.getsize(out) > 1000
        assert os.path.getsize(png) > 1000
        from PIL import Image
        with Image.open(png) as im:
            assert im.size == (540, 960)
            # The saved last frame is the frame at t=duration.
            assert np.array_equal(
                np.asarray(im.convert("RGB")),
                draw_taste_frame(plan, 4.0))
        try:
            render_taste_reel(plan, out, png, fps=24,
                              overwrite=False)
            raise AssertionError("overwrite without flag rendered")
        except ValueError:
            pass


def _synthetic_pop_video(path, frames=48, size=64, fps=24):
    """Encode a dark video with one white frame (a synthetic pop)."""
    import subprocess
    import numpy as np
    dark = np.full((size, size, 3), 40, dtype=np.uint8)
    white = np.full((size, size, 3), 255, dtype=np.uint8)
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-s", f"{size}x{size}", "-r", str(fps),
         "-i", "-", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-crf", "18", path],
        stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for i in range(frames):
            proc.stdin.write(white.tobytes() if i == 24
                             else dark.tobytes())
        proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", "replace")
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed: {stderr.strip()[-500:]}")
    except BaseException:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        raise


def test_render_qc_plan_accepts_and_rejects():
    from film_pipeline import render_qc_plan
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".mp4") as tmp:
        plan = render_qc_plan(tmp.name)
        assert plan["ok"] and plan["is_loop"] is False
        assert plan["every_s"] == 0.5 and plan["pop_factor"] == 4.0
        assert plan["flash_max_per_second"] == 3
        bad = render_qc_plan(tmp.name, pop_factor=1.0)
        assert not bad["ok"] and "pop_factor" in bad["errors"][0]
        bad = render_qc_plan(tmp.name, every_s=0)
        assert not bad["ok"] and "every_s" in bad["errors"][0]
        bad = render_qc_plan(tmp.name, freeze_min_frames=0)
        assert not bad["ok"] and "freeze_min_frames" in bad["errors"][0]
        bad = render_qc_plan(tmp.name, is_loop="yes")
        assert not bad["ok"] and "is_loop" in bad["errors"][0]
    missing = render_qc_plan("/no/such/video.mp4")
    assert not missing["ok"] and "not found" in missing["errors"][0]


def test_qc_rendered_video_clean_reel():
    from film_pipeline import (qc_rendered_video, render_qc_plan,
                               render_taste_reel)
    import tempfile
    plan = _taste_plan()
    with tempfile.TemporaryDirectory() as tmp:
        reel = os.path.join(tmp, "taste.mp4")
        png = os.path.join(tmp, "taste_last.png")
        render_taste_reel(plan, reel, png, fps=24, overwrite=False)
        qc = render_qc_plan(reel)
        assert qc["ok"], qc["errors"]
        rep = qc_rendered_video(qc, os.path.join(tmp, "qc.json"),
                                os.path.join(tmp, "qc_sheet.png"))
        assert rep["ok"] and rep["frames"] == 96, rep
        assert rep["fps"] == 24 and rep["width"] == 540
        assert rep["height"] == 960 and rep["duration_s"] == 4.0
        assert rep["pops"] == [] and rep["flash"]["passed"]
        # A normal reel is not a loop: the seam is reported, and
        # its distance is real, but it does not fail the run.
        assert rep["loop_seam"]["position_diff"] > 0
        # Nothing in the reel holds still for 12 frames: the
        # headline, cards and CTA are moving until the last frame.
        # (Regression: a mean-luminance signature called the whole
        # 96-frame reel one frozen span -- flat design barely moves
        # the mean -- so frozen spans now come from pixel diffs.)
        assert rep["frozen_spans"] == [], rep["frozen_spans"]
        assert len(rep["frames_sha256"]) == 64
        assert len(rep["sheet_sha256"]) == 64
        assert len(rep["video_sha256"]) == 64
        assert os.path.getsize(os.path.join(tmp, "qc.json")) > 100
        from PIL import Image
        with Image.open(os.path.join(tmp, "qc_sheet.png")) as im:
            assert im.size[0] > 500 and im.size[1] > 500
        # Decoding is deterministic: the same reel QCs identically.
        rep2 = qc_rendered_video(
            qc, os.path.join(tmp, "qc2.json"),
            os.path.join(tmp, "qc_sheet2.png"))
        assert rep2["frames_sha256"] == rep["frames_sha256"]
        assert rep2["pops"] == rep["pops"]
        try:
            qc_rendered_video(qc, os.path.join(tmp, "qc.json"),
                              os.path.join(tmp, "qc_sheet.png"))
            raise AssertionError("overwrite without flag QCd")
        except ValueError:
            pass


def test_qc_rendered_video_flags_synthetic_pop():
    from film_pipeline import qc_rendered_video, render_qc_plan
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "pop.mp4")
        _synthetic_pop_video(path)
        qc = render_qc_plan(path, is_loop=True)
        assert qc["ok"], qc["errors"]
        rep = qc_rendered_video(qc, os.path.join(tmp, "qc.json"),
                                os.path.join(tmp, "qc_sheet.png"))
        assert not rep["ok"], rep
        assert rep["pops"], rep
        # The white frame is frame 24; the pop is the transition
        # into it (index 23), and the return to dark (index 24).
        assert rep["pops"][0]["index"] == 23
        assert rep["flash"]["general_flashes"] >= 1
        # First and last frames are the same dark frame: it loops.
        assert rep["loop_seam"]["pass"], rep["loop_seam"]
        assert rep["frames"] == 48
        # The static dark runs really are frozen: a hold from the
        # first frame up to the white frame, and another after it.
        assert rep["frozen_spans"], rep
        assert rep["frozen_spans"][0][0] == 0


def _launch_pack():
    from film_pipeline import launch_pack_plan
    plan = launch_pack_plan(
        "kinetic-launch", "Living Pen",
        "A film made of code, frame by frame",
        ["Deterministic frames", "Beat-locked cuts"],
        "Try the Pen", 4.0, fps=24, shots=4)
    assert plan["ok"], plan["errors"]
    return plan


def _launch_audio():
    from film_pipeline import dual_master_audio_plan
    plan = dual_master_audio_plan(4.0, bpm=120, t_start=0.0,
                                  cuts=[2.0], rms_db=-17.4,
                                  peak_dbfs=-1.0, fps=24)
    assert plan["ok"], plan["errors"]
    return plan


def _launch_gate(pack=None):
    from film_pipeline import qa_sheet_gate_plan
    pack = pack or _launch_pack()
    plan = qa_sheet_gate_plan(pack["shots"], 4.0, fps=24, frames=16)
    assert plan["ok"], plan["errors"]
    return plan


def test_launch_pack_plans_accept_and_reject():
    from film_pipeline import (dual_master_audio_plan,
                               launch_pack_plan, qa_sheet_gate_plan)
    import tempfile
    pack = _launch_pack()
    assert pack["pack_id"] == "kinetic-launch"
    assert pack["bpm"] == 150 and pack["frames"] == 96
    assert [s["name"] for s in pack["shots"]] == [
        "Hook", "Reveal", "Proof", "Close"]
    assert pack["shots"][1]["start"] == 1.0
    assert pack["shots"][-1]["end"] == 4.0
    bad = launch_pack_plan("apple-style", "Living Pen", "Sub",
                           ["One"], "Go", 4.0)
    assert not bad["ok"] and "unknown launch pack" in bad["errors"][0]
    bad = launch_pack_plan("kinetic-launch", "TODO: headline",
                           "Sub", ["One"], "Go", 4.0)
    assert not bad["ok"] and "placeholder" in bad["errors"][0]
    bad = launch_pack_plan("kinetic-launch", "Living Pen",
                           "Lorem ipsum dolor", ["One"], "Go", 4.0)
    assert not bad["ok"] and "placeholder" in bad["errors"][0]
    bad = launch_pack_plan("kinetic-launch", "Living Pen", "Sub",
                           ["One"], "Go", 2.0)
    assert not bad["ok"] and "duration" in bad["errors"][0]
    bad = launch_pack_plan("kinetic-launch", "Living Pen", "Sub",
                           ["One"], "Go", 4.0, shots=1)
    assert not bad["ok"] and "shots" in bad["errors"][0]
    # Dual-master audio: cuts on the bar grid pass (120 BPM ->
    # 2.0 s bars; 2.0 s is bar 1).
    audio = _launch_audio()
    assert audio["bar_s"] == 2.0 and audio["bars"] == 2
    assert audio["cuts"] == [2.0]
    assert audio["masters"] == ["master", "bgm_only"]
    bad = dual_master_audio_plan(4.0, bpm=120, cuts=[1.0])
    assert not bad["ok"] and "off the bar grid" in bad["errors"][0]
    assert "2.000s" in bad["errors"][0]
    bad = dual_master_audio_plan(4.0, bpm=120, peak_dbfs=0.0)
    assert not bad["ok"] and "clipping" in bad["errors"][0]
    bad = dual_master_audio_plan(4.0, bpm=120, rms_db=-15.0)
    assert not bad["ok"] and "rms_db" in bad["errors"][0]
    bad = dual_master_audio_plan(4.0, bpm=120, cuts=[5.0])
    assert not bad["ok"] and "inside t_start..duration" \
        in bad["errors"][0]
    # QA sheet gate: 16 frames, every shot covered, heroes are
    # shot starts.
    gate = _launch_gate(pack)
    assert len(gate["frames"]) == 16
    assert gate["frames"] == sorted(set(gate["frames"]))
    assert gate["total_frames"] == 96
    assert gate["hero_frames"] == [0, 24, 48, 72]
    for i in range(4):
        assert gate["coverage"][str(i)], gate["coverage"]
    bad = qa_sheet_gate_plan(pack["shots"], 4.0, fps=24, frames=2)
    assert not bad["ok"] and "must cover every shot" \
        in bad["errors"][0]


def test_launch_pack_frame_determinism_and_layout():
    from film_pipeline import (draw_launch_pack_frame,
                               launch_pack_frame_hash)
    import numpy as np
    pack = _launch_pack()
    audio = _launch_audio()
    first = draw_launch_pack_frame(pack, audio, 2.0)
    second = draw_launch_pack_frame(pack, audio, 2.0)
    assert first.shape == (960, 540, 3)
    assert np.array_equal(first, second)
    assert launch_pack_frame_hash(pack, audio, 2.0) == \
        launch_pack_frame_hash(pack, audio, 2.0)
    assert len(launch_pack_frame_hash(pack, audio, 2.0)) == 64
    # Different shots look different.
    early = draw_launch_pack_frame(pack, audio, 0.2)
    late = draw_launch_pack_frame(pack, audio, 3.9)
    assert not np.array_equal(early, late)
    # CTA pill is fully in at the end: a pixel on its top edge,
    # above the label text, is the accent colour. Pill top edge
    # y = height - 108 = 852; the label starts at y = 865.
    accent = pack["palette"]["accent"]
    assert tuple(late[854, 270]) == accent
    # A bar-start beat tick at t=0 is accent: strip y = height-48.
    assert tuple(early[918, 28]) == accent
    # The product card is absent on the Hook shot and present on
    # Reveal: the card's centre differs from the background only
    # once the card has entered.
    bg = pack["palette"]["bg"]
    assert tuple(early[530, 270]) == bg
    assert tuple(late[530, 270]) != bg
    # Mismatched audio duration is refused, not silently drawn.
    from film_pipeline import dual_master_audio_plan
    wrong = dual_master_audio_plan(6.0, bpm=120, fps=24)
    assert wrong["ok"], wrong["errors"]
    try:
        draw_launch_pack_frame(pack, wrong, 1.0)
        raise AssertionError("duration mismatch drew")
    except ValueError:
        pass
    try:
        draw_launch_pack_frame(pack, audio, 5.0)
        raise AssertionError("t outside duration drew")
    except ValueError:
        pass


def test_render_launch_pack_piece():
    from film_pipeline import (qa_sheet_gate_plan,
                               render_launch_pack_piece)
    import tempfile
    pack = _launch_pack()
    audio = _launch_audio()
    gate = _launch_gate(pack)
    with tempfile.TemporaryDirectory() as tmp:
        mp4 = os.path.join(tmp, "launch_pack.mp4")
        sheet = os.path.join(tmp, "launch_pack_qa_sheet.png")
        rep = render_launch_pack_piece(pack, audio, gate, mp4,
                                       sheet, fps=24)
        assert rep["ok"] and rep["frames"] == 96, rep
        assert rep["fps"] == 24 and rep["duration"] == 4.0
        assert rep["pack_id"] == "kinetic-launch"
        assert rep["bpm"] == 120 and rep["bars"] == 2
        assert rep["cuts"] == [2.0]
        assert rep["masters"] == ["master", "bgm_only"]
        assert rep["deterministic"] is True
        assert len(rep["qa_frames"]) == 16
        assert rep["hero_frames"] == [0, 24, 48, 72]
        assert len(rep["sha256"]) == 64
        assert len(rep["sheet_sha256"]) == 64
        assert os.path.getsize(mp4) > 1000
        from PIL import Image
        with Image.open(sheet) as im:
            # 4 columns x 128 px thumbs + gaps: wider than 500.
            assert im.size[0] == 4 * 128 + 5 * 6
            assert im.size[1] > 500
        # The gate blocks a render when a shot has no QA frame:
        # a not-ok gate plan is refused outright.
        bad_gate = qa_sheet_gate_plan(pack["shots"], 4.0, fps=24,
                                      frames=2)
        assert not bad_gate["ok"]
        try:
            render_launch_pack_piece(
                pack, audio, bad_gate,
                os.path.join(tmp, "blocked.mp4"),
                os.path.join(tmp, "blocked.png"), fps=24)
            raise AssertionError("gate did not block")
        except ValueError:
            pass
        # Overwrite is refused without the flag.
        try:
            render_launch_pack_piece(pack, audio, gate, mp4, sheet,
                                     fps=24)
            raise AssertionError("overwrite without flag rendered")
        except ValueError:
            pass


def _style_batch():
    from film_pipeline import style_batch_plan
    plan = style_batch_plan(
        {"headline": "The Pen draws every frame",
         "lines": ["One script, many styles",
                   "Type checked before a single frame renders"],
         "cta": "Make yours"},
        ["riso", "math"], 3.0, fps=24)
    assert plan["ok"], plan["errors"]
    return plan


def _style_preflight(plan=None):
    from film_pipeline import text_preflight_plan
    plan = plan or _style_batch()
    pre = text_preflight_plan(plan)
    assert pre["ok"], pre["errors"]
    return pre


def test_style_batch_plans_accept_and_reject():
    from film_pipeline import style_batch_plan, text_preflight_plan
    plan = _style_batch()
    assert plan["styles"] == ["riso", "math"]
    assert len(plan["slots"]) == 2
    assert plan["slots"][0]["start"] == 0.0
    assert plan["slots"][0]["end"] == 1.5
    assert plan["slots"][1]["start"] == 1.5
    assert plan["slots"][1]["end"] == 3.0
    assert plan["frames"] == 72
    assert len(plan["fingerprint"]) == 64
    assert plan["kits"]["riso"]["style"] == "riso"
    assert plan["kits"]["math"]["style"] == "math"
    # Unknown style is refused and named.
    bad = style_batch_plan(
        {"headline": "H", "lines": ["L"]}, ["riso", "nope"],
        3.0, fps=24)
    assert not bad["ok"]
    assert any("nope" in e for e in bad["errors"]), bad["errors"]
    # A repeated style is refused.
    dup = style_batch_plan(
        {"headline": "H", "lines": ["L"]}, ["riso", "riso"],
        3.0, fps=24)
    assert not dup["ok"]
    # More than 12 styles is refused.
    many = style_batch_plan(
        {"headline": "H", "lines": ["L"]}, ["riso"] * 13,
        3.0, fps=24)
    assert not many["ok"]
    # Empty headline / empty lines are refused.
    assert not style_batch_plan(
        {"headline": " ", "lines": ["L"]}, ["riso"], 3.0)["ok"]
    assert not style_batch_plan(
        {"headline": "H", "lines": []}, ["riso"], 3.0)["ok"]
    assert not style_batch_plan(
        {"headline": "H", "lines": [" "]}, ["riso"], 3.0)["ok"]
    # Preflight passes on the good batch, with real measurements.
    pre = _style_preflight(plan)
    assert pre["glyph_check"] == "fontTools cmap"
    assert pre["safe_width_px"] == 540 - 2 * 48
    assert pre["fingerprint"] == plan["fingerprint"]
    assert set(pre["styles"]) == {"riso", "math"}
    assert pre["styles"]["riso"]["headline"]["lines"] == \
        ["The Pen draws", "every frame"]
    # One unbreakable word wider than the safe width is refused.
    wide = style_batch_plan(
        {"headline": "H", "lines": ["x" * 60]}, ["riso"], 3.0)
    assert wide["ok"]
    wide_pre = text_preflight_plan(wide)
    assert not wide_pre["ok"]
    assert any("overflows" in e for e in wide_pre["errors"]), \
        wide_pre["errors"]
    # A line that wraps past the slot's line budget is refused.
    long_line = style_batch_plan(
        {"headline": "H", "lines": ["word " * 40]}, ["riso"], 3.0)
    assert long_line["ok"]
    long_pre = text_preflight_plan(long_line)
    assert not long_pre["ok"]
    assert any("wraps to" in e for e in long_pre["errors"]), \
        long_pre["errors"]
    # A character missing from the font is refused and named.
    cjk = style_batch_plan(
        {"headline": "H", "lines": ["Hello \u4e2d\u6587"]},
        ["riso"], 3.0)
    assert cjk["ok"]
    cjk_pre = text_preflight_plan(cjk)
    assert not cjk_pre["ok"]
    assert any("U+4E2D" in e for e in cjk_pre["errors"]), \
        cjk_pre["errors"]
    # Type below the minimum size is refused.
    tiny = text_preflight_plan(plan, headline_px=12)
    assert not tiny["ok"]
    assert any("below the minimum" in e for e in tiny["errors"]), \
        tiny["errors"]
    # A preflight needs an ok batch plan.
    assert not text_preflight_plan({"ok": False})["ok"]


def test_style_batch_frame_determinism_and_layout():
    import numpy as np

    from film_pipeline import (draw_style_batch_frame,
                               style_batch_frame_hash)
    plan = _style_batch()
    a = draw_style_batch_frame(plan, "riso", 1.0)
    b = draw_style_batch_frame(plan, "riso", 1.0)
    assert a.shape == (960, 540, 3) and a.dtype == np.uint8
    assert np.array_equal(a, b)
    assert style_batch_frame_hash(plan, "riso", 1.0) == \
        style_batch_frame_hash(plan, "riso", 1.0)
    # A different style draws different pixels.
    other = draw_style_batch_frame(plan, "math", 1.0)
    assert not np.array_equal(a, other)
    # A different time draws different pixels (word highlight moves).
    later = draw_style_batch_frame(plan, "riso", 2.0)
    assert not np.array_equal(a, later)
    # The headline zone holds real ink, not bare paper.
    paper = np.asarray(plan["kits"]["riso"]["paper"], dtype=np.uint8)
    zone = a[150:260, 48:492]
    assert np.any(np.any(zone != paper, axis=2))
    # Out-of-range times and unknown styles are refused.
    for bad_t in (-0.1, 3.5):
        try:
            draw_style_batch_frame(plan, "riso", bad_t)
            raise AssertionError("bad t drew a frame")
        except ValueError:
            pass
    try:
        draw_style_batch_frame(plan, "pixel", 1.0)
        raise AssertionError("unknown style drew a frame")
    except ValueError:
        pass


def test_render_style_batch():
    from film_pipeline import (render_style_batch,
                               text_preflight_plan)
    import tempfile
    plan = _style_batch()
    pre = _style_preflight(plan)
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "batch")
        rep = render_style_batch(plan, pre, out_dir, fps=24)
        assert rep["ok"] and len(rep["videos"]) == 2, rep
        assert rep["duration"] == 3.0 and rep["fps"] == 24
        assert rep["styles"] == ["riso", "math"]
        assert rep["preflight"]["glyph_check"] == "fontTools cmap"
        assert rep["preflight"]["safe_width_px"] == 444
        for video in rep["videos"]:
            assert video["frames"] == 72
            assert video["deterministic"] is True
            assert len(video["sha256"]) == 64
            assert os.path.getsize(video["out_mp4"]) > 1000
        # A preflight made for different content is refused.
        other = _style_batch()
        other["duration"] = 4.0
        other["fingerprint"] = "0" * 64
        other_pre = text_preflight_plan(other)
        assert other_pre["ok"]
        try:
            render_style_batch(plan, other_pre,
                               os.path.join(tmp, "blocked"),
                               fps=24)
            raise AssertionError("mismatched preflight rendered")
        except ValueError:
            pass
        # Overwrite is refused without the flag.
        try:
            render_style_batch(plan, pre, out_dir, fps=24)
            raise AssertionError("overwrite without flag rendered")
        except ValueError:
            pass


def _workprint_arc():
    from film_pipeline import causal_arc_plan
    return causal_arc_plan(
        "a paper crane learning to fly",
        "the crane folds its wings and lifts off the desk",
        "the crane circles the room and lands on the windowsill",
        "a folded paper crane on a sunlit desk, wings half open",
        3.0, fps=24)


def _workprint_doubt(arc):
    from film_pipeline import doubt_proof_plan
    return doubt_proof_plan(
        arc, "the crane wing tip crossing the fold line at lift-off",
        1.0, "wing tip stays inside the frame and the fold line "
        "is visible")


def _workprint_draw(t, width, height):
    import numpy as np
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (width, height), (245, 235, 215))
    draw = ImageDraw.Draw(img)
    x = int(width * (0.25 + 0.5 * (t / 3.0)))
    draw.ellipse([x - 18, 60, x + 18, 96], fill=(255, 180, 60))
    draw.line([(0, int(height * 0.75)), (width, int(height * 0.75))],
              fill=(90, 70, 50), width=3)
    y = int(height * 0.75 - 10
            - 20 * abs(((t * 2) % 2) - 1))
    draw.polygon([(x, y - 12), (x - 14, y + 8), (x + 14, y + 8)],
                 fill=(60, 60, 120))
    return np.asarray(img)


def _workprint_tone_wav(path, duration=3.0):
    import wave

    import numpy as np
    rate = 44100
    n = int(duration * rate)
    samples = (0.5 * np.sin(2 * np.pi * 440
                             * np.arange(n) / rate) * 32767)
    samples = samples.astype(np.int16)
    with wave.open(path, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(samples.tobytes())


def test_causal_arc_and_doubt_plans_accept_and_reject():
    from film_pipeline import (causal_arc_plan, doubt_proof_plan)
    arc = _workprint_arc()
    assert arc["ok"] and arc["frames"] == 72
    assert arc["duration"] == 3.0 and arc["fps"] == 24
    assert len(arc["fingerprint"]) == 64
    assert causal_arc_plan(
        "a paper crane learning to fly",
        "the crane folds its wings and lifts off the desk",
        "the crane circles the room and lands on the windowsill",
        "a folded paper crane on a sunlit desk, wings half open",
        3.0, fps=24)["fingerprint"] == arc["fingerprint"]
    # A one-word subject carries no motion and is refused.
    assert not causal_arc_plan(
        "crane", "it folds its wings", "it flies away",
        "a crane", 3.0)["ok"]
    # No first-frame hook is refused.
    assert not causal_arc_plan(
        "a paper crane", "it folds its wings", "it flies away",
        " ", 3.0)["ok"]
    # Happens == consequence means nothing changes: refused.
    assert not causal_arc_plan(
        "a paper crane", "it flies away", "it flies away",
        "a crane", 3.0)["ok"]
    # A one-clause happens/consequence is refused.
    assert not causal_arc_plan(
        "a paper crane", "flies", "it flies away",
        "a crane", 3.0)["ok"]
    # Duration outside 3..60 s is refused.
    assert not causal_arc_plan(
        "a paper crane", "it folds its wings", "it flies away",
        "a crane", 2.0)["ok"]
    # The doubt plan: valid, and keyed to this arc.
    doubt = _workprint_doubt(arc)
    assert doubt["ok"] and doubt["test_t"] == 1.0
    assert doubt["arc_fingerprint"] == arc["fingerprint"]
    assert len(doubt["fingerprint"]) == 64
    # Test time outside the arc is refused.
    assert not doubt_proof_plan(
        arc, "wing tip", 5.0, "visible")["ok"]
    # An empty doubt or criterion is refused.
    assert not doubt_proof_plan(arc, " ", 1.0, "visible")["ok"]
    assert not doubt_proof_plan(arc, "wing tip", 1.0, " ")["ok"]
    # A doubt plan needs an ok arc.
    assert not doubt_proof_plan({"ok": False}, "d", 1.0, "c")["ok"]


def test_workprint_frame_draw_is_deterministic():
    import numpy as np
    a = _workprint_draw(1.0, 270, 480)
    b = _workprint_draw(1.0, 270, 480)
    assert a.shape == (480, 270, 3) and a.dtype == np.uint8
    assert np.array_equal(a, b)
    # A different time draws different pixels (sun moves).
    later = _workprint_draw(2.0, 270, 480)
    assert not np.array_equal(a, later)
    # The sun zone holds real ink, not bare paper.
    assert np.any(np.any(a[60:97, 60:110] != (245, 235, 215),
                         axis=2))


def test_render_workprint_and_verify_delivery():
    import tempfile

    from film_pipeline import (causal_arc_plan, doubt_proof_plan,
                               render_workprint, verify_delivery)
    arc = _workprint_arc()
    doubt = _workprint_doubt(arc)
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "workprint")
        rep = render_workprint(arc, doubt, _workprint_draw,
                               out_dir, fps=24)
        assert rep["ok"] and rep["frames"] == 72, rep
        assert rep["duration"] == 3.0 and rep["fps"] == 24
        assert rep["width"] == 270 and rep["height"] == 480
        assert rep["deterministic"] is True
        assert rep["audio_present"] is False
        assert len(rep["sha256"]) == 64
        assert os.path.getsize(rep["out_mp4"]) > 1000
        # Delivery verification: exact duration, resolution,
        # clean decode -- and honestly unheard audio.
        check = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 3.0, "width": 270, "height": 480,
             "fps": 24, "expect_audio": False})
        assert check["ok"], check
        assert check["audio_heard"] is False
        assert check["measurements"]["duration_s"] == 3.0
        assert check["measurements"]["video_codec"] == "h264"
        # A wrong expected duration fails by name.
        wrong = verify_delivery(
            rep["out_mp4"], {"duration_s": 4.0})
        assert not wrong["ok"]
        assert wrong["checks"]["exact_duration"] is False
        # A missing file fails without raising.
        missing = verify_delivery(os.path.join(tmp, "nope.mp4"))
        assert not missing["ok"]
        assert missing["checks"]["exists"] is False
        # A doubt plan for a different arc is refused at render.
        other_arc = causal_arc_plan(
            "a paper crane learning to fly",
            "the crane folds its wings and lifts off the desk",
            "the crane lands on the windowsill instead",
            "a folded paper crane on a sunlit desk", 3.0, fps=24)
        other_doubt = doubt_proof_plan(
            other_arc, "wing tip", 1.0, "visible")
        try:
            render_workprint(arc, other_doubt, _workprint_draw,
                             os.path.join(tmp, "blocked"), fps=24)
            raise AssertionError("mismatched doubt rendered")
        except ValueError:
            pass
        # Overwrite is refused without the flag.
        try:
            render_workprint(arc, doubt, _workprint_draw,
                             out_dir, fps=24)
            raise AssertionError("overwrite without flag rendered")
        except ValueError:
            pass
        # With synced sound: the same workprint carries audio,
        # and delivery verification hears it.
        wav = os.path.join(tmp, "tone.wav")
        _workprint_tone_wav(wav)
        audio_dir = os.path.join(tmp, "workprint_audio")
        rep_audio = render_workprint(
            arc, doubt, _workprint_draw, audio_dir, fps=24,
            audio_path=wav)
        assert rep_audio["audio_present"] is True
        heard = verify_delivery(
            rep_audio["out_mp4"],
            {"duration_s": 3.0, "width": 270, "height": 480,
             "fps": 24, "expect_audio": True})
        assert heard["ok"], heard
        assert heard["audio_heard"] is True
        assert heard["measurements"]["mean_volume_db"] is not None
        assert heard["measurements"]["max_volume_db"] <= -1.0
        assert heard["checks"]["av_sync"] is True
        assert heard["checks"]["peak_headroom"] is True


def test_verify_delivery_ebur128_passes_at_minus_14():
    import subprocess
    import tempfile

    from film_pipeline import render_workprint, verify_delivery
    arc = _workprint_arc()
    doubt = _workprint_doubt(arc)
    with tempfile.TemporaryDirectory() as tmp:
        # A tone mastered to -14 LUFS with loudnorm, then muxed
        # to AAC by render_workprint: the check measures the
        # ENCODED file, so the -14 must survive the encode.
        wav = os.path.join(tmp, "tone.wav")
        _workprint_tone_wav(wav)
        master = os.path.join(tmp, "tone14.wav")
        norm = subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", wav,
             "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
             "-c:a", "pcm_s16le", master],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        assert norm.returncode == 0, \
            norm.stderr.decode("utf-8", "replace")[-500:]
        rep = render_workprint(
            arc, doubt, _workprint_draw,
            os.path.join(tmp, "wp"), fps=24, audio_path=master)
        assert rep["audio_present"] is True
        # With no target named the check measures only: the
        # integrated value is reported and the gate passes.
        measured = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 3.0, "width": 270, "height": 480,
             "fps": 24, "expect_audio": True})
        assert measured["ok"], measured
        assert measured["checks"]["integrated_loudness"] is True
        assert abs(measured["measurements"]["integrated_lufs"]
                   - (-14.0)) <= 1.0
        # With the -14 LUFS target named, the same file is
        # certified against it.
        check = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 3.0, "width": 270, "height": 480,
             "fps": 24, "expect_audio": True},
            target_lufs=-14.0, lufs_tolerance_lu=1.0)
        assert check["ok"], check
        assert check["checks"]["integrated_loudness"] is True
        assert check["checks"]["true_peak"] is True
        assert abs(check["measurements"]["integrated_lufs"]
                   - (-14.0)) <= 1.0
        assert check["measurements"]["true_peak_dbtp"] <= -1.0
        assert check["measurements"]["loudness_range_lu"] \
            is not None


def test_verify_delivery_ebur128_fails_off_target_and_hot_peak():
    import tempfile

    from film_pipeline import render_workprint, verify_delivery
    arc = _workprint_arc()
    doubt = _workprint_doubt(arc)
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "tone.wav")
        _workprint_tone_wav(wav)
        rep = render_workprint(
            arc, doubt, _workprint_draw,
            os.path.join(tmp, "wp"), fps=24, audio_path=wav)
        # The plain 0.5 sine measures about -9.7 LUFS integrated
        # with a true peak about -2.4 dBTP -- far from the -14
        # LUFS target and hotter than a -10 dBTP ceiling.
        off = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 3.0, "width": 270, "height": 480,
             "fps": 24, "expect_audio": True},
            target_lufs=-14.0, lufs_tolerance_lu=0.5)
        assert not off["ok"]
        assert off["checks"]["integrated_loudness"] is False
        assert -11.0 < off["measurements"]["integrated_lufs"] \
            < -8.0
        hot = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 3.0, "width": 270, "height": 480,
             "fps": 24, "expect_audio": True},
            max_true_peak_dbtp=-10.0)
        assert not hot["ok"]
        assert hot["checks"]["true_peak"] is False
        assert -4.0 < hot["measurements"]["true_peak_dbtp"] \
            < -1.0


def test_verify_delivery_ebur128_video_only_and_bad_params():
    import tempfile

    from film_pipeline import render_workprint, verify_delivery
    arc = _workprint_arc()
    doubt = _workprint_doubt(arc)
    with tempfile.TemporaryDirectory() as tmp:
        rep = render_workprint(
            arc, doubt, _workprint_draw,
            os.path.join(tmp, "wp"), fps=24)
        check = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 3.0, "width": 270, "height": 480,
             "fps": 24, "expect_audio": False})
        assert check["ok"], check
        assert check["checks"]["integrated_loudness"] is True
        assert check["checks"]["true_peak"] is True
        assert check["measurements"]["integrated_lufs"] is None
        assert check["measurements"]["true_peak_dbtp"] is None
        # An explicit None target is the measure-only default.
        none_target = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 3.0, "width": 270, "height": 480,
             "fps": 24, "expect_audio": False},
            target_lufs=None)
        assert none_target["ok"], none_target
        for bad in ({"target_lufs": 5.0},
                    {"target_lufs": -80.0},
                    {"lufs_tolerance_lu": -1.0},
                    {"max_true_peak_dbtp": -100.0}):
            try:
                verify_delivery(rep["out_mp4"], **bad)
                raise AssertionError(
                    "bad loudness params were accepted: "
                    + repr(bad))
            except ValueError:
                pass


def _flip_plan():
    from film_pipeline import flip_transition_plan
    return flip_transition_plan(
        (142, 60, 120, 90), (40, 270, 460, 140), "Card title",
        device="mobile", duration=0.6, width=540, height=480,
        fps=24)


def _flip_compare():
    from film_pipeline import continuity_compare_plan
    return continuity_compare_plan(_flip_plan(), duration=4.0,
                                   fps=24)


def test_flip_opacity_ghost_windows():
    from film_pipeline import flip_opacity
    # Outgoing: fully there until 25%, gone by 35%.
    assert flip_opacity(0.0, "outgoing") == 1.0
    assert flip_opacity(0.2, "outgoing") == 1.0
    assert flip_opacity(0.25, "outgoing") == 1.0
    assert abs(flip_opacity(0.30, "outgoing") - 0.5) < 1e-9
    assert flip_opacity(0.35, "outgoing") == 0.0
    assert flip_opacity(1.0, "outgoing") == 0.0
    # Incoming: absent until 45%, fully there past 55%.
    assert flip_opacity(0.0, "incoming") == 0.0
    assert flip_opacity(0.44, "incoming") == 0.0
    assert flip_opacity(0.45, "incoming") == 0.0
    assert abs(flip_opacity(0.50, "incoming") - 0.5) < 1e-9
    assert flip_opacity(0.55, "incoming") == 1.0
    assert flip_opacity(1.0, "incoming") == 1.0
    # The windows never overlap: at every progress at most one
    # of the two is partial, so no ghost frame exists.
    for i in range(101):
        p = i / 100.0
        assert flip_opacity(p, "outgoing") == 0.0 \
            or flip_opacity(p, "incoming") == 0.0
    # A bad role or a progress outside 0..1 is refused.
    try:
        flip_opacity(0.5, "middle")
        raise AssertionError("bad role accepted")
    except ValueError:
        pass
    try:
        flip_opacity(1.5, "outgoing")
        raise AssertionError("progress > 1 accepted")
    except ValueError:
        pass


def test_flip_plan_device_calibration_and_refusals():
    from film_pipeline import (continuity_compare_plan,
                               flip_transition_plan)
    mobile = _flip_plan()
    assert mobile["ok"] and mobile["duration"] == 0.6
    assert mobile["duration_mobile"] == 0.6
    assert mobile["frames"] == 14
    assert mobile["ghost_out"] == (0.25, 0.35)
    assert mobile["ghost_in"] == (0.45, 0.55)
    assert mobile["easing"] == "spring"
    assert len(mobile["fingerprint"]) == 64
    # Desktop runs the same move at ~2/3 of the mobile duration.
    desktop = flip_transition_plan(
        (142, 60, 120, 90), (40, 270, 460, 140), "Card title",
        device="desktop", duration=0.6, width=540, height=480,
        fps=24)
    assert desktop["ok"] and desktop["duration"] == 0.4
    assert desktop["duration_mobile"] == 0.6
    assert desktop["frames"] == 10
    # A move that goes nowhere is refused.
    still = flip_transition_plan(
        (142, 60, 120, 90), (142, 60, 120, 90), "Card title")
    assert not still["ok"]
    assert "differ" in still["errors"][0]
    # Rects outside the canvas, bad durations, bad labels, bad
    # devices are all refused and named.
    outside = flip_transition_plan(
        (500, 60, 120, 90), (40, 270, 460, 140), "Card title")
    assert not outside["ok"] and "margin" in outside["errors"][0]
    fast = flip_transition_plan(
        (142, 60, 120, 90), (40, 270, 460, 140), "Card title",
        duration=0.2)
    assert not fast["ok"] and "0.3..1.2" in fast["errors"][0]
    slow = flip_transition_plan(
        (142, 60, 120, 90), (40, 270, 460, 140), "Card title",
        duration=1.5)
    assert not slow["ok"] and "0.3..1.2" in slow["errors"][0]
    assert not flip_transition_plan(
        (142, 60, 120, 90), (40, 270, 460, 140), "  ")["ok"]
    assert not flip_transition_plan(
        (142, 60, 120, 90), (40, 270, 460, 140), "Card title",
        device="tablet")["ok"]
    # The compare plan: window in the middle 60%, grid fits, hero
    # below the grid, keyed to the flip plan.
    cmp_plan = _flip_compare()
    assert cmp_plan["ok"] and cmp_plan["duration"] == 4.0
    assert cmp_plan["start"] == 0.8 and cmp_plan["end"] == 3.2
    assert cmp_plan["height"] == 960 and cmp_plan["frames"] == 96
    assert cmp_plan["halves"] == ("snap", "flip")
    assert len(cmp_plan["fingerprint"]) == 64
    assert len(cmp_plan["grid"]) == 4
    assert cmp_plan["grid"][0] == (142, 60, 120, 90)
    # Too short a reel, a mismatched fps, and a hero rect above
    # the grid are refused.
    assert not continuity_compare_plan(mobile, duration=1.0)["ok"]
    assert not continuity_compare_plan(mobile, duration=4.0,
                                       fps=30)["ok"]
    high_hero = flip_transition_plan(
        (142, 60, 120, 90), (40, 100, 460, 150), "Card title")
    assert high_hero["ok"]
    clash = continuity_compare_plan(high_hero, duration=4.0)
    assert not clash["ok"] and "below the grid" in clash["errors"][0]


def test_render_flip_reel_compare():
    import tempfile

    from film_pipeline import (draw_flip_frame, flip_frame_hash,
                               render_flip_reel, verify_delivery)
    cmp_plan = _flip_compare()
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "flip")
        rep = render_flip_reel(cmp_plan, out_dir, fps=24)
        assert rep["ok"], rep
        assert rep["frames"] == 96 and rep["duration"] == 4.0
        assert rep["fps"] == 24
        assert rep["width"] == 540 and rep["height"] == 960
        assert rep["deterministic"] is True
        assert len(rep["sha256"]) == 64
        assert os.path.getsize(rep["out_mp4"]) > 1000
        assert rep["halves"] == ("snap", "flip")
        # The delivered file verifies by measurement.
        check = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 4.0, "width": 540, "height": 960,
             "fps": 24})
        assert check["ok"], check
        assert check["measurements"]["duration_s"] == 4.0
        # The transition actually moves pixels: the frame at the
        # start of the window differs from mid-transition.
        assert flip_frame_hash(cmp_plan, 0.8) \
            != flip_frame_hash(cmp_plan, 2.0)
        # And the two halves actually differ mid-transition: the
        # snap has teleported while the FLIP is still travelling.
        # (Rows 0..47 hold the half's own label, so the halves
        # are compared below the label strip.)
        mid = draw_flip_frame(cmp_plan, 2.0)
        top = mid[48:479, :, :]
        bottom = mid[480 + 48:959, :, :]
        assert not (top == bottom).all()
        # At the start both halves agree (same grid state)...
        start = draw_flip_frame(cmp_plan, 0.4)
        assert (start[48:479, :, :]
                == start[480 + 48:959, :, :]).all()
        # ...and at the end both agree again (same hero state).
        end = draw_flip_frame(cmp_plan, 3.8)
        assert (end[48:479, :, :]
                == end[480 + 48:959, :, :]).all()
        # A compare plan whose flip fingerprint was tampered with
        # after planning is refused: the stored compare
        # fingerprint no longer matches a fresh recomputation.
        bad = _flip_compare()
        bad["flip"] = dict(bad["flip"])
        bad["flip"]["fingerprint"] = "0" * 64
        try:
            render_flip_reel(bad, os.path.join(tmp, "blocked"),
                             fps=24)
            raise AssertionError("mismatched compare rendered")
        except ValueError:
            pass
        # Overwrite is refused without the flag.
        try:
            render_flip_reel(cmp_plan, out_dir, fps=24)
            raise AssertionError("overwrite without flag rendered")
        except ValueError:
            pass


def _scene_graph():
    from film_pipeline import scene_graph_plan
    plan = scene_graph_plan(
        actor={"name": "Rig Dummy", "start_x": 60,
               "speed_px_s": 90, "steps_per_second": 2.0,
               "scale": 1.0, "wave": True},
        props=[{"name": "flag", "anchor": "hand",
                "offset": (6, -30), "size": 36, "shape": "flag",
                "color": (220, 60, 40)},
               {"name": "lamp", "anchor": "head",
                "offset": (0, -28), "size": 30,
                "shape": "lantern", "color": (250, 200, 60)}],
        world={"length_px": 1200, "ground_y": 700,
               "landmarks": [{"x": 200, "kind": "tree"},
                             {"x": 550, "kind": "sign",
                              "label": "WALK"},
                             {"x": 900, "kind": "house"}]},
        camera={"follow": "actor", "zoom": 1.0, "lead_px": 0},
        hud=[{"text": "rig dummy", "corner": "tl", "size": 16},
             {"text": "SCENE GRAPH", "corner": "tr", "size": 18}],
        duration=4.0, fps=24)
    assert plan["ok"], plan["errors"]
    return plan


def test_scene_graph_plan_rejects_bad():
    from film_pipeline import scene_graph_plan
    good = _scene_graph()

    def _bad(**over):
        kw = {"actor": dict(good["actor"]),
              "props": [dict(p) for p in good["props"]],
              "world": {"length_px": good["world"]["length_px"],
                        "ground_y": good["world"]["ground_y"],
                        "landmarks": [dict(m) for m in
                                      good["world"]["landmarks"]]},
              "camera": dict(good["camera"]),
              "hud": [dict(h) for h in good["hud"]],
              "duration": good["duration"], "fps": good["fps"]}
        kw.update(over)
        return scene_graph_plan(**kw)

    # A prop with nowhere to attach is refused, not silently
    # floated at the origin.
    bad = _bad(props=[{"name": "flag", "anchor": "elbow",
                       "offset": (0, 0), "size": 36,
                       "shape": "flag", "color": (220, 60, 40)}])
    assert not bad["ok"] and "elbow" in " ".join(bad["errors"])
    bad = _bad(camera={"follow": "actor", "zoom": 2.5,
                       "lead_px": 0})
    assert not bad["ok"]
    bad = _bad(world={"length_px": 1200, "ground_y": 700,
                      "landmarks": [{"x": 1300, "kind": "tree"}]})
    assert not bad["ok"]
    # The actor would walk 60 + 400*4 = 1660 px through a
    # 1200 px world: the overshoot is named, not clipped.
    bad = _bad(actor={"name": "Rig Dummy", "start_x": 60,
                      "speed_px_s": 400, "steps_per_second": 2.0,
                      "scale": 1.0, "wave": True})
    assert not bad["ok"] and "overshoot" in " ".join(bad["errors"])
    bad = _bad(hud=[{"text": "x", "corner": "middle", "size": 18}])
    assert not bad["ok"]
    bad = _bad(actor={"name": " ", "start_x": 60,
                      "speed_px_s": 90, "steps_per_second": 2.0,
                      "scale": 1.0, "wave": True})
    assert not bad["ok"]
    bad = _bad(world={"length_px": 1200, "ground_y": 700,
                      "landmarks": [{"x": 550, "kind": "sign",
                                     "label": ""}]})
    assert not bad["ok"]
    assert len(good["fingerprint"]) == 64


def test_scene_graph_frame_camera_and_hud():
    import numpy as np

    from film_pipeline import (
        _scene_graph_anchor_points, draw_scene_graph_frame,
        scene_graph_frame_hash, scene_graph_plan)
    plan = _scene_graph()
    # Same (plan, t) draws the same pixels, twice.
    assert scene_graph_frame_hash(plan, 1.0) \
        == scene_graph_frame_hash(plan, 1.0)
    assert (draw_scene_graph_frame(plan, 1.0)
            == draw_scene_graph_frame(plan, 1.0)).all()
    # The world moves under the camera...
    assert scene_graph_frame_hash(plan, 0.2) \
        != scene_graph_frame_hash(plan, 3.8)
    # ...but in follow mode the actor stays pinned: at t=0 and
    # t=4.0 the walk phase is 0 again, so the head centre
    # pixel (screen x 205, y 519) is the same skin colour.
    start = draw_scene_graph_frame(plan, 0.0)
    end = draw_scene_graph_frame(plan, 4.0)
    assert tuple(start[519, 205]) == (232, 190, 150)
    assert tuple(end[519, 205]) == (232, 190, 150)
    # The HUD is a separate root: its top-left chip is pixel
    # identical at t=0.2 and t=3.8 while the world has moved.
    early = draw_scene_graph_frame(plan, 0.2)
    late = draw_scene_graph_frame(plan, 3.8)
    assert (early[12:40, 12:120] == late[12:40, 12:120]).all()
    # The flag rides the hand anchor: the flag colour appears
    # inside a small box around hand + offset at t=1.0.
    anchors = _scene_graph_anchor_points(plan, 1.0, 205)
    hx, hy = anchors["hand"]
    px, py = int(hx) + 6, int(hy) - 30
    frame = draw_scene_graph_frame(plan, 1.0)
    box = frame[max(0, py - 40):py + 10, max(0, px - 10):px + 40]
    assert ((box[:, :, 0] == 220) & (box[:, :, 1] == 60)
            & (box[:, :, 2] == 40)).any()
    # Fixed camera: the world stays still and the actor walks
    # across the frame -- head at x=60 at t=0, at x=420 at t=4.
    fixed = scene_graph_plan(
        actor={"name": "Rig Dummy", "start_x": 60,
               "speed_px_s": 90, "steps_per_second": 2.0,
               "scale": 1.0, "wave": False},
        props=[], world=plan["world"],
        camera={"follow": "fixed", "zoom": 1.0, "lead_px": 0},
        hud=[], duration=4.0, fps=24)
    assert fixed["ok"], fixed["errors"]
    f0 = draw_scene_graph_frame(fixed, 0.0)
    f4 = draw_scene_graph_frame(fixed, 4.0)
    assert tuple(f0[519, 60]) == (232, 190, 150)
    assert tuple(f0[519, 420]) != (232, 190, 150)
    assert tuple(f4[519, 420]) == (232, 190, 150)


def test_render_scene_graph():
    import tempfile

    from film_pipeline import (render_scene_graph,
                               scene_graph_frame_hash,
                               verify_delivery)
    plan = _scene_graph()
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "graph")
        rep = render_scene_graph(plan, out_dir, fps=24)
        assert rep["ok"], rep
        assert rep["frames"] == 96 and rep["duration"] == 4.0
        assert rep["fps"] == 24
        assert rep["width"] == 540 and rep["height"] == 960
        assert rep["deterministic"] is True
        assert len(rep["sha256"]) == 64
        assert os.path.getsize(rep["out_mp4"]) > 1000
        assert rep["fingerprint"] == plan["fingerprint"]
        # The delivered file verifies by measurement.
        check = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 4.0, "width": 540, "height": 960,
             "fps": 24})
        assert check["ok"], check
        assert check["measurements"]["duration_s"] == 4.0
        # The walk actually moves the world: the frame at the
        # start differs from mid-walk.
        assert scene_graph_frame_hash(plan, 0.2) \
            != scene_graph_frame_hash(plan, 2.0)
        # A plan whose fingerprint was tampered with after
        # planning is refused.
        bad = _scene_graph()
        bad["fingerprint"] = "0" * 64
        try:
            render_scene_graph(bad, os.path.join(tmp, "blocked"),
                               fps=24)
            raise AssertionError("mismatched plan rendered")
        except ValueError:
            pass
        # Overwrite is refused without the flag.
        try:
            render_scene_graph(plan, out_dir, fps=24)
            raise AssertionError("overwrite without flag rendered")
        except ValueError:
            pass


def _lower_third():
    from film_pipeline import lower_third_plan
    plan = lower_third_plan(
        name="@elkosif", title="Living Pen · made in code",
        duration=4.0, fps=24)
    assert plan["ok"], plan["errors"]
    return plan


def test_lower_third_plan_rejects_bad():
    from film_pipeline import lower_third_plan
    good = _lower_third()

    def _bad(**over):
        kw = {"name": good["name"], "title": good["title"],
              "duration": good["duration"], "fps": good["fps"],
              "width": good["width"], "height": good["height"],
              "enter_s": good["enter_s"],
              "exit_s": good["exit_s"],
              "accent": "#%02x%02x%02x" % good["accent"],
              "safe_margin": good["safe_margin"],
              "align": good["align"]}
        kw.update(over)
        return lower_third_plan(**kw)

    # An empty name is refused, not rendered as a blank bar.
    bad = _bad(name="   ")
    assert not bad["ok"]
    bad = _bad(name="N" * 41)
    assert not bad["ok"]
    bad = _bad(title="T" * 61)
    assert not bad["ok"]
    # Enter + exit must leave a hold inside the duration.
    bad = _bad(enter_s=1.5, exit_s=1.5, duration=3.0)
    assert not bad["ok"] and "hold" in " ".join(bad["errors"])
    bad = _bad(accent="gold")
    assert not bad["ok"]
    bad = _bad(accent="#GGGGGG")
    assert not bad["ok"]
    bad = _bad(safe_margin=10)
    assert not bad["ok"]
    bad = _bad(align="center")
    assert not bad["ok"]
    # Text wider than the safe area is refused with the
    # measured width named, never clipped or shrunk.
    bad = _bad(name="W" * 40, title="", width=270)
    assert not bad["ok"] and "px wide" in " ".join(bad["errors"])
    # Geometry: two lines with a title, one line without.
    assert good["bar_h"] == 96
    assert good["bar_y"] == 960 - 48 - 96
    assert good["bar_x"] == 48
    single = lower_third_plan(name="@elkosif", title=None,
                              duration=4.0, fps=24)
    assert single["ok"] and single["bar_h"] == 64
    assert len(good["fingerprint"]) == 64


def test_lower_third_frame_timing():
    import numpy as np

    from film_pipeline import (draw_lower_third_frame,
                               lower_third_frame_hash)
    plan = _lower_third()
    # Same (plan, t) draws the same pixels, twice.
    assert lower_third_frame_hash(plan, 2.0) \
        == lower_third_frame_hash(plan, 2.0)
    assert (draw_lower_third_frame(plan, 2.0)
            == draw_lower_third_frame(plan, 2.0)).all()
    # The bar moves: entering differs from holding.
    assert lower_third_frame_hash(plan, 0.1) \
        != lower_third_frame_hash(plan, 2.0)
    assert lower_third_frame_hash(plan, 2.0) \
        != lower_third_frame_hash(plan, 3.9)
    # Held frame: the accent strip pixel is gold, and the
    # name line holds near-white pixels.
    accent = plan["accent"]
    held = draw_lower_third_frame(plan, 2.0)
    assert tuple(held[860, 52]) == accent
    name_box = held[plan["bar_y"] + 14:plan["bar_y"] + 48,
                    plan["bar_x"] + 36:plan["bar_x"] + 220]
    assert ((name_box[:, :, 0] > 230)
            & (name_box[:, :, 1] > 230)
            & (name_box[:, :, 2] > 230)).any()
    # At t=0 the bar is still off the left edge: the strip
    # pixel is backdrop, not gold.
    entering = draw_lower_third_frame(plan, 0.0)
    assert tuple(entering[860, 52]) != accent
    # At the end of the exit the bar has slid down and
    # faded: the strip pixel is backdrop again.
    exiting = draw_lower_third_frame(plan, 3.9)
    assert tuple(exiting[860, 52]) != accent
    # Right-aligned: the strip sits on the right safe edge.
    from film_pipeline import lower_third_plan
    right = lower_third_plan(
        name="@elkosif", title="Living Pen · made in code",
        duration=4.0, fps=24, align="right")
    assert right["ok"], right["errors"]
    assert right["bar_x"] + right["bar_w"] == 540 - 48
    frame = draw_lower_third_frame(right, 2.0)
    assert tuple(frame[860, right["bar_x"] + 4]) == accent


def test_render_lower_third():
    import tempfile

    from film_pipeline import (lower_third_frame_hash,
                               render_lower_third,
                               verify_delivery)
    plan = _lower_third()
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "third")
        rep = render_lower_third(plan, out_dir, fps=24)
        assert rep["ok"], rep
        assert rep["frames"] == 96 and rep["duration"] == 4.0
        assert rep["fps"] == 24
        assert rep["width"] == 540 and rep["height"] == 960
        assert rep["deterministic"] is True
        assert len(rep["sha256"]) == 64
        assert os.path.getsize(rep["out_mp4"]) > 1000
        assert rep["fingerprint"] == plan["fingerprint"]
        # The delivered file verifies by measurement.
        check = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 4.0, "width": 540, "height": 960,
             "fps": 24})
        assert check["ok"], check
        assert check["measurements"]["duration_s"] == 4.0
        # The bar actually moves: entering differs from held.
        assert lower_third_frame_hash(plan, 0.1) \
            != lower_third_frame_hash(plan, 2.0)
        # A plan whose fingerprint was tampered with after
        # planning is refused.
        bad = _lower_third()
        bad["fingerprint"] = "0" * 64
        try:
            render_lower_third(bad, os.path.join(tmp, "blocked"),
                               fps=24)
            raise AssertionError("mismatched plan rendered")
        except ValueError:
            pass
        # Overwrite is refused without the flag.
        try:
            render_lower_third(plan, out_dir, fps=24)
            raise AssertionError("overwrite without flag rendered")
        except ValueError:
            pass


def _render_budget():
    from film_pipeline import render_budget_plan
    shots = [{"name": "alone", "duration_s": 3.0},
             {"name": "found", "duration_s": 3.0},
             {"name": "lost", "duration_s": 4.0},
             {"name": "keep-warm", "duration_s": 5.0},
             {"name": "glow", "duration_s": 3.0},
             {"name": "together", "duration_s": 3.0}]
    steps = [{"quality": "full", "seconds_per_frame": 1.6},
             {"quality": "draft", "seconds_per_frame": 0.8},
             {"quality": "sketch", "seconds_per_frame": 0.4}]
    plan = render_budget_plan(shots, 500.0, 1.6, fps=24,
                              quality_steps=steps)
    assert plan["ok"], plan["errors"]
    return plan


def test_render_budget_plan_rejects_bad():
    from film_pipeline import render_budget_plan
    good = _render_budget()

    def _bad(**over):
        kw = {"shots": [{"name": s["name"],
                         "frames": s["frames"]}
                        for s in good["shots"]],
              "budget_seconds": good["budget_seconds"],
              "seconds_per_frame": good["seconds_per_frame"],
              "fps": good["fps"],
              "quality_steps": good["quality_steps"]}
        kw.update(over)
        return render_budget_plan(**kw)

    bad = _bad(shots=[])
    assert not bad["ok"]
    bad = _bad(shots=[{"name": "a", "frames": 10},
                      {"name": "a", "frames": 10}])
    assert not bad["ok"]
    bad = _bad(shots=[{"name": "a", "frames": 0}])
    assert not bad["ok"]
    bad = _bad(shots=[{"name": "a", "frames": 10.5}])
    assert not bad["ok"]
    bad = _bad(shots=[{"name": "a", "duration_s": -1.0}])
    assert not bad["ok"]
    bad = _bad(shots=[{"name": "a"}])
    assert not bad["ok"]
    bad = _bad(shots=[{"name": "a", "frames": 10, "extra": 1}])
    assert not bad["ok"]
    bad = _bad(budget_seconds=0)
    assert not bad["ok"]
    bad = _bad(seconds_per_frame=0)
    assert not bad["ok"]
    bad = _bad(fps=0)
    assert not bad["ok"]
    # Steps must get strictly cheaper.
    bad = _bad(quality_steps=[
        {"quality": "full", "seconds_per_frame": 1.6},
        {"quality": "draft", "seconds_per_frame": 1.6}])
    assert not bad["ok"]
    bad = _bad(quality_steps=[
        {"quality": "full", "seconds_per_frame": 1.6},
        {"quality": "draft", "seconds_per_frame": 2.0}])
    assert not bad["ok"]
    # The first step must match seconds_per_frame.
    bad = _bad(quality_steps=[
        {"quality": "full", "seconds_per_frame": 1.5},
        {"quality": "draft", "seconds_per_frame": 0.8}])
    assert not bad["ok"]
    bad = _bad(quality_steps=[
        {"quality": "full", "seconds_per_frame": 1.6},
        {"quality": "full", "seconds_per_frame": 0.8}])
    assert not bad["ok"]
    # Geometry: six shots, 504 frames, fingerprint is a hash.
    assert good["total_frames"] == 504
    assert len(good["fingerprint"]) == 64


def test_render_budget_plan_steps_down_to_fit():
    from film_pipeline import render_budget_plan
    plan = _render_budget()
    # Full quality would cost 806.4 s; the 500 s budget steps
    # the heaviest shots down to draft, one at a time, until
    # it fits -- the lightest shot stays full.
    assert plan["total_estimated_seconds"] == 460.8
    assert plan["headroom_seconds"] == 39.2
    assert plan["stepped_down"] == ["keep-warm", "lost", "alone",
                                    "found", "glow"]
    by_name = {s["name"]: s for s in plan["shots"]}
    assert by_name["together"]["quality"] == "full"
    assert by_name["keep-warm"]["quality"] == "draft"
    assert by_name["keep-warm"]["estimated_seconds"] == 96.0
    # Even the cheapest quality cannot fit a 100 s budget:
    # refused, with the shortfall named in seconds.
    bad = render_budget_plan(
        [{"name": s["name"], "frames": s["frames"]}
         for s in plan["shots"]],
        100.0, 1.6, fps=24, quality_steps=plan["quality_steps"])
    assert not bad["ok"]
    assert "short" in " ".join(bad["errors"])
    assert "101.6" in " ".join(bad["errors"])
    # A generous budget needs no step-down at all.
    roomy = render_budget_plan(
        [{"name": s["name"], "frames": s["frames"]}
         for s in plan["shots"]],
        900.0, 1.6, fps=24, quality_steps=plan["quality_steps"])
    assert roomy["ok"], roomy["errors"]
    assert roomy["stepped_down"] == []
    assert roomy["total_estimated_seconds"] == 806.4


def test_render_budget_report_and_timed_render():
    from film_pipeline import (render_budget_report,
                               render_with_budget)
    plan = _render_budget()
    # One shot measured, the rest pending: the report gives
    # the measured total and the projected total (measured +
    # pending estimates) against the budget.
    rep = render_budget_report(plan, {"glow": 2.5})
    assert rep["ok"] and rep["status"] == "ok"
    assert rep["measured_total_seconds"] == 2.5
    assert rep["pending_estimate_seconds"] == 403.2
    assert rep["projected_total_seconds"] == 405.7
    assert rep["over_budget"] is False
    assert rep["headroom_seconds"] == 94.3
    glow = [r for r in rep["shots"] if r["name"] == "glow"][0]
    assert glow["status"] == "measured"
    assert glow["estimated_seconds"] == 57.6
    assert glow["delta_seconds"] == -55.1
    assert glow["over_estimate"] is False
    pending = [r for r in rep["shots"]
               if r["name"] == "together"][0]
    assert pending["status"] == "pending"
    assert pending["actual_seconds"] is None
    assert len(rep["report_sha256"]) == 64
    # A slow shot pushes the projection over the budget.
    over = render_budget_report(plan, {"glow": 600.0})
    assert over["status"] == "over"
    assert over["over_budget"] is True
    assert over["projected_total_seconds"] == 1003.2
    # Unknown shots and negative actuals are refused.
    for bad_actuals in ({"nope": 1.0}, {"glow": -1.0}):
        try:
            render_budget_report(plan, bad_actuals)
            raise AssertionError("bad actuals accepted")
        except ValueError:
            pass
    # A plan whose fingerprint was tampered with is refused.
    bad = _render_budget()
    bad["fingerprint"] = "0" * 64
    try:
        render_budget_report(bad, {"glow": 2.5})
        raise AssertionError("mismatched plan reported")
    except ValueError:
        pass
    # render_with_budget times the call and passes the result
    # through; an unknown shot is refused.
    timed = render_with_budget(plan, "glow",
                               lambda: {"sentinel": 7})
    assert timed["shot"] == "glow"
    assert timed["actual_seconds"] >= 0.0
    assert timed["estimated_seconds"] == 57.6
    assert timed["over_estimate"] is False
    assert timed["result"] == {"sentinel": 7}
    try:
        render_with_budget(plan, "nope", lambda: None)
        raise AssertionError("unknown shot timed")
    except ValueError:
        pass


def test_delivery_preset_plan_ok_and_rejects_bad():
    from film_pipeline import delivery_preset_plan
    reel = delivery_preset_plan("instagram_reel", 30.0)
    assert reel["ok"], reel["errors"]
    assert reel["width"] == 1080 and reel["height"] == 1920
    assert reel["fps"] == 30
    assert reel["video_bitrate_kbps"] == 8000
    assert reel["audio_bitrate_kbps"] == 128
    assert reel["max_duration_s"] == 900.0
    assert reel["safe_top_px"] == 270
    assert reel["safe_bottom_px"] == 340
    assert len(reel["fingerprint"]) == 64
    tiktok = delivery_preset_plan("tiktok", 60.0)
    assert tiktok["ok"] and tiktok["max_duration_s"] == 600.0
    shorts = delivery_preset_plan("youtube_shorts", 60.0)
    assert shorts["ok"] and shorts["max_duration_s"] == 180.0
    landscape = delivery_preset_plan("youtube", 600.0)
    assert landscape["ok"]
    assert landscape["width"] == 1920
    assert landscape["height"] == 1080
    assert landscape["audio_bitrate_kbps"] == 192
    # An unknown preset is refused with the known names.
    bad = delivery_preset_plan("vimeo", 30.0)
    assert not bad["ok"]
    assert "instagram_reel" in " ".join(bad["errors"])
    # Durations outside 1.0..max are refused with the cap named.
    for bad_duration in (0.0, -5.0, "30", None):
        bad = delivery_preset_plan("instagram_reel", bad_duration)
        assert not bad["ok"]
    bad = delivery_preset_plan("instagram_reel", 901.0)
    assert not bad["ok"] and "900.0" in " ".join(bad["errors"])
    bad = delivery_preset_plan("youtube_shorts", 181.0)
    assert not bad["ok"] and "180.0" in " ".join(bad["errors"])


def _delivery_draw(plan):
    import numpy as np

    def _draw(t):
        frame = np.zeros((plan["height"], plan["width"], 3),
                         dtype=np.uint8)
        frame[:, :, :] = (16, 18, 24)
        # A gold bar sweeps left to right with the clock:
        # cheap to draw, and it proves the frames move.
        x = int((t / plan["duration"]) * plan["width"])
        frame[400:460, max(0, x - 120):x] = (201, 162, 39)
        return frame

    return _draw


def test_delivery_preset_render():
    import os
    import tempfile

    from film_export import ffprobe_info
    from film_pipeline import (delivery_preset_plan,
                               render_delivery)
    plan = delivery_preset_plan("instagram_reel", 1.0)
    assert plan["ok"]
    with tempfile.TemporaryDirectory() as tmp:
        rep = render_delivery(plan, _delivery_draw(plan), tmp)
        assert rep["ok"]
        assert rep["frames"] == 30 and rep["fps"] == 30
        assert rep["width"] == 1080 and rep["height"] == 1920
        assert rep["preset"] == "instagram_reel"
        assert rep["video_bitrate_kbps"] == 8000
        assert rep["deterministic"] is True
        assert len(rep["sha256"]) == 64
        assert rep["bytes"] > 0
        assert os.path.exists(rep["out_mp4"])
        info = ffprobe_info(rep["out_mp4"])
        assert abs(info["duration_s"] - 1.0) < 0.1
        assert info["width"] == 1080 and info["height"] == 1920
        assert info["fps"] == 30.0
        assert info["video_codec"] == "h264"
        # A second render refuses to overwrite unless asked.
        try:
            render_delivery(plan, _delivery_draw(plan), tmp)
            raise AssertionError("overwrite accepted")
        except ValueError:
            pass
        rep2 = render_delivery(plan, _delivery_draw(plan), tmp,
                               overwrite=True)
        assert rep2["sha256"] == rep["sha256"]
        # A tampered fingerprint is refused.
        bad = delivery_preset_plan("instagram_reel", 1.0)
        bad["fingerprint"] = "0" * 64
        try:
            render_delivery(bad, _delivery_draw(plan), tmp,
                            filename="other.mp4")
            raise AssertionError("mismatched plan rendered")
        except ValueError:
            pass
        # A non-callable draw, a bad file name and a
        # wrong-shaped frame are all refused.
        for bad_draw in (None, 42):
            try:
                render_delivery(plan, bad_draw, tmp,
                                filename="bad.mp4")
                raise AssertionError("bad draw accepted")
            except ValueError:
                pass
        for bad_name in ("../escape.mp4", "clip.mov", "a/b.mp4"):
            try:
                render_delivery(plan, _delivery_draw(plan), tmp,
                                filename=bad_name)
                raise AssertionError("bad filename accepted")
            except ValueError:
                pass
        import numpy as np

        def _wrong_shape(t):
            return np.zeros((100, 100, 3), dtype=np.uint8)

        try:
            render_delivery(plan, _wrong_shape, tmp,
                            filename="shape.mp4")
            raise AssertionError("wrong-shaped frame accepted")
        except ValueError:
            pass


def test_delivery_approval_plan_deliver_wait_stop():
    from film_pipeline import (delivery_approval_plan,
                               delivery_preset_plan)

    plan = delivery_preset_plan("instagram_reel", 2.0)
    artifact = plan["fingerprint"]
    stages = [{"name": "beat_table", "decision": "approved",
               "approver": "owner", "approved_hash": artifact,
               "provenance": {"actor": "owner", "at": "2026-12-07",
                              "correlation_id": "demo-001",
                              "source_refs": ["rhythm_sheet"]}},
              {"name": "look", "decision": "approved",
               "approver": "owner", "approved_hash": artifact},
              {"name": "draft", "decision": "approved",
               "approver": "owner", "approved_hash": artifact}]
    ok = delivery_approval_plan("instagram_reel", 2.0, artifact,
                                stages, correlation_id="demo-001")
    assert ok["ok"] and ok["verdict"] == "deliver"
    assert ok["deliver_allowed"] is True
    assert ok["rejected"] == [] and ok["pending"] == []
    assert ok["stale"] == []
    assert len(ok["fingerprint"]) == 64
    # One pending stage waits, naming the stage.
    waiting = delivery_approval_plan(
        "instagram_reel", 2.0, artifact,
        [dict(s, decision="pending") if s["name"] == "draft" else s
         for s in stages])
    assert waiting["verdict"] == "wait"
    assert waiting["pending"] == ["draft"]
    assert waiting["ok"] is False
    # One rejected stage stops the line.
    stopped = delivery_approval_plan(
        "instagram_reel", 2.0, artifact,
        [dict(s, decision="rejected") if s["name"] == "look" else s
         for s in stages])
    assert stopped["verdict"] == "stop"
    assert stopped["rejected"] == ["look"]
    # An approval against an older artifact is stale, never fresh.
    stale = delivery_approval_plan(
        "instagram_reel", 2.0, artifact,
        [dict(s, approved_hash="0" * 64)
         if s["name"] == "beat_table" else s for s in stages])
    assert stale["verdict"] == "wait"
    assert stale["stale"] == ["beat_table"]
    # Bad stages are refused, not planned.
    for bad_stages in ([], [{"name": "", "decision": "approved",
                            "approver": "owner",
                            "approved_hash": artifact}],
                       [{"name": "a", "decision": "approved",
                         "approver": "owner",
                         "approved_hash": artifact},
                        {"name": "a", "decision": "pending"}],
                       [{"name": "a", "decision": "maybe"}],
                       [{"name": "a", "decision": "approved",
                         "approved_hash": artifact}],
                       [{"name": "a", "decision": "approved",
                         "approver": "owner",
                         "approved_hash": artifact,
                         "provenance": {"actor": "someone-else"}}],
                       [{"name": "a", "decision": "approved",
                         "approver": "owner",
                         "approved_hash": artifact,
                         "provenance": {"source_refs": [""]}}],
                       ["not-a-dict"]):
        try:
            delivery_approval_plan("instagram_reel", 2.0, artifact,
                                   bad_stages)
            raise AssertionError("bad stages accepted")
        except ValueError:
            pass
    # Unknown preset / bad duration / empty hash are refused.
    for bad in (lambda: delivery_approval_plan(
                    "vimeo", 2.0, artifact, stages),
                lambda: delivery_approval_plan(
                    "instagram_reel", 0.5, artifact, stages),
                lambda: delivery_approval_plan(
                    "instagram_reel", 2.0, "", stages)):
        try:
            bad()
            raise AssertionError("bad approval inputs accepted")
        except ValueError:
            pass


def test_delivery_approval_plan_fingerprint():
    from film_pipeline import (delivery_approval_plan,
                               delivery_preset_plan)

    plan = delivery_preset_plan("instagram_reel", 2.0)
    artifact = plan["fingerprint"]
    stages = [{"name": "look", "decision": "approved",
               "approver": "owner", "approved_hash": artifact}]
    first = delivery_approval_plan("instagram_reel", 2.0, artifact,
                                   stages)
    second = delivery_approval_plan("instagram_reel", 2.0, artifact,
                                    stages)
    assert first["fingerprint"] == second["fingerprint"]
    other_approver = delivery_approval_plan(
        "instagram_reel", 2.0, artifact,
        [{"name": "look", "decision": "approved",
          "approver": "reviewer", "approved_hash": artifact}])
    assert other_approver["fingerprint"] != first["fingerprint"]
    other_artifact = delivery_approval_plan(
        "instagram_reel", 2.0, "1" * 64, stages)
    assert other_artifact["fingerprint"] != first["fingerprint"]


def test_render_delivery_requires_approval():
    import os
    import tempfile

    from film_pipeline import (delivery_approval_plan,
                               delivery_preset_plan, render_delivery)
    plan = delivery_preset_plan("instagram_reel", 1.0)
    assert plan["ok"]
    stages = [{"name": "beat_table", "decision": "approved",
               "approver": "owner",
               "approved_hash": plan["fingerprint"]},
              {"name": "look", "decision": "approved",
               "approver": "owner",
               "approved_hash": plan["fingerprint"]},
              {"name": "draft", "decision": "approved",
               "approver": "owner",
               "approved_hash": plan["fingerprint"]}]
    approved = delivery_approval_plan(
        "instagram_reel", 1.0, plan["fingerprint"], stages)
    assert approved["verdict"] == "deliver"
    with tempfile.TemporaryDirectory() as tmp:
        # A pending approval refuses the render and writes nothing.
        pending = delivery_approval_plan(
            "instagram_reel", 1.0, plan["fingerprint"],
            [dict(s, decision="pending")
             if s["name"] == "draft" else s for s in stages])
        try:
            render_delivery(plan, _delivery_draw(plan), tmp,
                            approval=pending)
            raise AssertionError("pending approval rendered")
        except ValueError as err:
            assert "draft" in str(err)
        assert not os.path.exists(
            os.path.join(tmp, "delivery.mp4"))
        # A tampered approval fingerprint is refused.
        tampered = dict(approved)
        tampered["fingerprint"] = "0" * 64
        try:
            render_delivery(plan, _delivery_draw(plan), tmp,
                            approval=tampered)
            raise AssertionError("tampered approval rendered")
        except ValueError:
            pass
        # The approved plan renders and the report carries it.
        rep = render_delivery(plan, _delivery_draw(plan), tmp,
                              approval=approved)
        assert rep["ok"] and rep["frames"] == 30
        assert rep["approval_verdict"] == "deliver"
        assert rep["approval_fingerprint"] == \
            approved["fingerprint"]
        assert os.path.exists(rep["out_mp4"])


def test_list_delivery_presets():
    from film_pipeline import list_delivery_presets
    presets = list_delivery_presets()
    assert sorted(presets) == ["instagram_reel", "tiktok",
                               "youtube", "youtube_shorts"]
    for name in ("instagram_reel", "tiktok", "youtube_shorts"):
        spec = presets[name]
        assert (spec["width"], spec["height"]) == (1080, 1920)
        assert spec["fps"] == 30
        assert spec["video_bitrate_kbps"] == 8000
    assert (presets["youtube"]["width"],
            presets["youtube"]["height"]) == (1920, 1080)
    # Mutating the returned copy never changes the table.
    presets["tiktok"]["width"] = 1
    assert list_delivery_presets()["tiktok"]["width"] == 1080


def test_rig_calibration_plan_rejects_bad():
    from film_pipeline import rig_calibration_plan

    assert rig_calibration_plan()["ok"]
    bad = [
        rig_calibration_plan(bones={"nose": {"length_m": 0.1}}),
        rig_calibration_plan(bones={"head": {"length_m": 0.0}}),
        rig_calibration_plan(bones={"head": {"length_m": 1.5}}),
        rig_calibration_plan(bones={"spine": {"limit_deg": 0}}),
        rig_calibration_plan(bones={"spine": {"limit_deg": 200}}),
        rig_calibration_plan(bones={"head": {"length_m": 0.9}}),
        rig_calibration_plan(action="dance"),
        rig_calibration_plan(fps=0),
        rig_calibration_plan(fps=61),
        rig_calibration_plan(duration=1.0),
        rig_calibration_plan(duration=20.0),
        rig_calibration_plan(turntable_dps=-1.0),
        rig_calibration_plan(turntable_dps=200.0),
        rig_calibration_plan(width=100),
        rig_calibration_plan(height=200),
    ]
    for plan in bad:
        assert not plan["ok"], plan
        assert plan["errors"]
    # A head over 40% of the height loses the rig's proportions.
    assert "head proportion" in \
        rig_calibration_plan(
            bones={"head": {"length_m": 0.9}})["errors"][0]


def _rig_good_samples(plan, frames=48):
    from film_pipeline import rig_action_angles, \
        rig_forward_kinematics

    samples = []
    for frame in range(frames + 1):
        t = frame / plan["fps"]
        angles = rig_action_angles(plan, t)
        joints = rig_forward_kinematics(plan, angles)
        samples.append({
            "time": t, "angles": angles,
            "joints": {name: list(joint["end"])
                       for name, joint in joints.items()
                       if name != "hips"}})
    return samples


def test_verify_rig_deformation_catches_violations():
    from film_pipeline import rig_calibration_plan, \
        verify_rig_deformation

    walk = rig_calibration_plan(action="walk", duration=2.0)
    assert walk["ok"], walk["errors"]
    good = _rig_good_samples(walk)
    report = verify_rig_deformation(walk, good)
    assert report["ok"], report["violations"]
    assert report["samples"] == 49
    assert report["timing_ok"] and report["loop_ok"]
    assert report["worst_stretch_pct"] < 0.001
    assert report["min_foot_y_m"] == 0.0

    # A stretched bone is named with the stretch percent.
    stretched = _rig_good_samples(walk)
    stretched[10]["joints"]["forearm_R"][1] += 0.05
    bad = verify_rig_deformation(walk, stretched)
    assert not bad["ok"]
    assert any("forearm_R" in v and "stretch" in v
               for v in bad["violations"]), bad["violations"]
    assert bad["worst_stretch_pct"] > 0.5

    # A foot below the floor is refused.
    sunk = _rig_good_samples(walk)
    sunk[20]["joints"]["shin_L"][1] = -0.05
    bad = verify_rig_deformation(walk, sunk)
    assert not bad["ok"]
    assert any("below the floor" in v
               for v in bad["violations"]), bad["violations"]

    # An angle past its bone's limit is refused by name.
    over = _rig_good_samples(walk)
    over[5]["angles"]["thigh_L"] = 90.0
    bad = verify_rig_deformation(walk, over)
    assert not bad["ok"]
    assert any("thigh_L" in v and "60 deg limit" in v
               for v in bad["violations"]), bad["violations"]

    # A sample time off the frame grid is refused.
    offgrid = _rig_good_samples(walk)
    offgrid[7]["time"] = 7 / 24 + 0.013
    bad = verify_rig_deformation(walk, offgrid)
    assert not bad["ok"]
    assert not bad["timing_ok"]
    assert any("off the frame grid" in v
               for v in bad["violations"]), bad["violations"]

    # A loop that does not close is refused.
    unclosed = _rig_good_samples(walk)
    unclosed[-1]["angles"]["thigh_L"] = 5.0
    bad = verify_rig_deformation(walk, unclosed)
    assert not bad["ok"]
    assert not bad["loop_ok"]
    assert any("loop does not close" in v
               for v in bad["violations"]), bad["violations"]

    # Too few samples is refused, not certified.
    bad = verify_rig_deformation(walk, good[:1])
    assert not bad["ok"]
    assert "at least 2 samples" in bad["violations"][0]


def test_render_turntable_deterministic():
    import tempfile

    from film_pipeline import render_turntable, \
        rig_calibration_plan, verify_delivery

    plan = rig_calibration_plan(action="wave", duration=2.0)
    assert plan["ok"], plan["errors"]
    tmp = tempfile.mkdtemp(prefix="turntable_")
    first = render_turntable(plan, tmp, overwrite=True)
    assert first["ok"]
    assert first["frames"] == 48
    assert first["verification"]["ok"]
    assert first["verification"]["samples"] == 49
    assert first["deterministic"]
    check = verify_delivery(
        first["out_mp4"],
        {"duration_s": 2.0, "width": 540, "height": 960,
         "fps": 24, "expect_audio": False})
    assert check["ok"], check
    tmp2 = tempfile.mkdtemp(prefix="turntable_again_")
    second = render_turntable(plan, tmp2, overwrite=True)
    assert second["sha256"] == first["sha256"]
    # A tampered fingerprint is refused before encoding.
    tampered = dict(plan)
    tampered["turntable_dps"] = 90.0
    try:
        render_turntable(tampered, tmp2, overwrite=True)
        raise AssertionError("tampered plan accepted")
    except ValueError:
        pass
    # A plan that is not ok is refused.
    try:
        render_turntable({"ok": False, "errors": ["x"]}, tmp2)
        raise AssertionError("not-ok plan accepted")
    except ValueError:
        pass


def test_turntable_frame_hash_deterministic():
    """The turntable frame hash is the determinism proof.

    Audit 2026-12-07: ``turntable_frame_hash`` was defined but
    nothing called it -- every other ``*_frame_hash`` helper
    is exercised by its own test and ``render_turntable``
    compared raw bytes inline instead. The render now proves
    determinism through the helper, and this test pins the
    helper itself: the same frame hashes the same, a
    different frame hashes differently.
    """
    from film_pipeline import rig_calibration_plan, \
        turntable_frame_hash

    plan = rig_calibration_plan(action="wave", duration=2.0)
    assert plan["ok"], plan["errors"]
    assert turntable_frame_hash(plan, 1.0) \
        == turntable_frame_hash(plan, 1.0)
    assert turntable_frame_hash(plan, 0.2) \
        != turntable_frame_hash(plan, 1.8)


def test_all_public_functions_are_exported():
    """Every public function in film_pipeline is in __all__.

    Audit 2026-12-07: 24 public functions were missing from
    ``__all__`` -- the render-budget, delivery-preset and
    rig/turntable slices plus ten early film plans -- so the
    declared public API understated what the module actually
    offers. Private helpers (``_``-prefixed) stay out.
    Functions imported from other modules are not this
    module's own and are excluded by ``__module__``.
    """
    import inspect

    import film_pipeline

    public = {name for name, obj in vars(film_pipeline).items()
              if inspect.isfunction(obj) and not name.startswith("_")
              and obj.__module__ == "film_pipeline"}
    missing = sorted(public - set(film_pipeline.__all__))
    assert not missing, missing


def test_all_libx264_encodes_are_single_threaded():
    """Every libx264 encode in film_pipeline is single-threaded.

    libx264's threaded lookahead / rate control varies with
    thread scheduling on a shared-CPU machine, so a
    multi-threaded encode of identical frames can land on
    different bytes run to run -- caught 2026-12-07, when
    the turntable double-render hash failed about 1 time
    in 3 while every frame hash stayed identical. This
    scan pins the flag at every encode site so a future
    render cannot reintroduce the flake.
    """
    import os
    import re

    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "film_pipeline.py")
    src = open(path, encoding="utf-8").read()
    sites = [m.start() for m in
             re.finditer(r'"-c:v", "libx264"', src)]
    assert sites, "no libx264 encode site found to pin"
    for pos in sites:
        window = src[max(0, pos - 600):pos]
        assert '"-threads", "1"' in window, (
            "libx264 encode without -threads 1 near offset %d"
            % pos)


def test_render_lower_third_bytes_are_stable():
    import tempfile

    from film_pipeline import lower_third_plan, render_lower_third
    plan = lower_third_plan(
        name="@elkosif", title="Living Pen · made in code",
        duration=2.0, fps=24)
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        first = render_lower_third(
            plan, os.path.join(tmp, "a"), fps=24, overwrite=True)
        second = render_lower_third(
            plan, os.path.join(tmp, "b"), fps=24, overwrite=True)
        assert first["ok"] and second["ok"]
        assert second["frames"] == 48
        assert second["sha256"] == first["sha256"]


def test_reading_reel_plan_rejects_bad():
    """A reading-reel plan refuses bad chapters, timings and text.

    The timings are the contract with the reader: one [start, end]
    pair per word, no overlap, the last word ending 0.5 s before
    the reel ends. Each refusal names the broken input.
    """
    from film_pipeline import reading_reel_plan

    good_lines = [["one", "two"], ["three", "four"]]
    good_timings = [[1.9, 2.1], [2.15, 2.35],
                    [2.4, 2.6], [2.65, 2.85]]
    good = reading_reel_plan(
        1, "Test", good_lines, good_timings, 3.5)
    assert good["ok"], good["errors"]
    assert len(good["words"]) == 4
    assert len(good["pages"]) == 1

    def _bad(**over):
        kw = dict(chapter=1, title="Test", lines=good_lines,
                  timings=good_timings, duration=3.5)
        kw.update(over)
        plan = reading_reel_plan(**kw)
        assert not plan["ok"], kw
        assert plan["errors"], kw
        return plan

    _bad(chapter=0)
    _bad(chapter="1")
    _bad(title="")
    _bad(title="x" * 81)
    _bad(lines=[])
    _bad(lines=[["one"] * 9, ["two"]])
    _bad(lines=[["one"], []])
    _bad(timings=[[1.9, 2.1], [2.15, 2.35], [2.4, 2.6]])
    _bad(timings=[[1.9, 2.1], [2.0, 2.35], [2.4, 2.6],
                [2.65, 2.85]])
    _bad(timings=[[1.9, 1.9], [2.15, 2.35], [2.4, 2.6],
                [2.65, 2.85]])
    _bad(timings=[[1.9, 2.1], [2.15, 2.35], [2.4, 2.6],
                [2.65, 3.1]])
    _bad(duration=1.5)
    _bad(ambience="mars-sunset")
    _bad(fps=11)


def test_reading_frame_hash_word_boundaries():
    """The frame hash follows the sounding word and the page.

    A 5-line plan turns the page after word 7: the hash inside
    word 0 differs from the hash inside word 1, the title card
    differs from the reading page, and the second page differs
    from the first -- while the same instant always hashes the
    same, even inside a page crossfade.
    """
    from film_pipeline import reading_frame_hash, reading_reel_plan

    lines = [["one", "two"], ["three", "four"], ["five", "six"],
             ["seven", "eight"], ["nine", "ten"]]
    timings = [[round(2.0 + i * 0.26, 2),
                round(2.22 + i * 0.26, 2)] for i in range(10)]
    plan = reading_reel_plan(1, "Test", lines, timings, 6.0)
    assert plan["ok"], plan["errors"]
    assert len(plan["pages"]) == 2
    assert reading_frame_hash(plan, 2.05) \
        == reading_frame_hash(plan, 2.05)
    assert reading_frame_hash(plan, 2.05) \
        != reading_frame_hash(plan, 2.35)
    assert reading_frame_hash(plan, 0.5) \
        != reading_frame_hash(plan, 2.05)
    assert reading_frame_hash(plan, 2.05) \
        != reading_frame_hash(plan, 4.5)
    # Inside the page dip (page 2 starts at 4.08 s) the
    # frame is still a pure function of t.
    assert reading_frame_hash(plan, 4.2) \
        == reading_frame_hash(plan, 4.2)


def test_render_reading_reel_deterministic():
    """A reading reel renders byte-identical twice.

    The report carries the chapter, ambience, word count and
    page count; a tampered fingerprint and a not-ok plan are
    both refused before any frame is encoded.
    """
    import tempfile

    from film_pipeline import reading_reel_plan, render_reading_reel

    plan = reading_reel_plan(
        1, "Test", [["one", "two"], ["three", "four"]],
        [[1.9, 2.1], [2.15, 2.35], [2.4, 2.6], [2.65, 2.85]],
        3.5)
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        first = render_reading_reel(
            plan, os.path.join(tmp, "a"), overwrite=True)
        second = render_reading_reel(
            plan, os.path.join(tmp, "b"), overwrite=True)
        assert first["ok"] and second["ok"]
        assert second["frames"] == 84
        assert second["sha256"] == first["sha256"]
        assert second["word_count"] == 4
        assert second["pages"] == 1
        assert second["ambience"] == "desert-night"
        tampered = dict(plan)
        tampered["duration"] = 4.0
        try:
            render_reading_reel(
                tampered, os.path.join(tmp, "c"), overwrite=True)
            raise AssertionError("tampered plan accepted")
        except ValueError:
            pass
        try:
            render_reading_reel(
                {"ok": False, "errors": ["x"]},
                os.path.join(tmp, "c"))
            raise AssertionError("not-ok plan accepted")
        except ValueError:
            pass


def test_audiobook_timings_plan_estimates_from_text():
    """Word timings are estimated from text + duration, deterministically.

    The estimate follows the studied reader script's shape:
    a word weighs 0.75 + sqrt(letters) * 0.38, +1.15 when it
    ends a sentence, so the sentence-final word speaks longer
    than a short word; the first word starts at 0.12 s and the
    last word always ends at least 0.5 s before the duration.
    Bad text and too-short durations are refused by name.
    """
    from film_pipeline import audiobook_timings_plan

    text = "القلم الحي يرسم الفكرة. والصورة تحفظ المعنى"
    plan = audiobook_timings_plan(text, 8.0, chapter=1)
    assert plan["ok"], plan["errors"]
    assert plan["wordCount"] == 7
    assert len(plan["words"]) == 7
    assert len(plan["timings"]) == 7
    assert plan["timings"][0][0] == 0.12
    assert plan["timings"][-1][1] <= 7.5
    for i in range(1, 7):
        assert plan["timings"][i][0] >= plan["timings"][i - 1][1]
        assert plan["timings"][i][0] < plan["timings"][i][1]
    # The sentence-final word speaks longer than the first word.
    first_span = plan["timings"][0][1] - plan["timings"][0][0]
    final_span = plan["timings"][3][1] - plan["timings"][3][0]
    assert final_span > first_span
    again = audiobook_timings_plan(text, 8.0, chapter=1)
    assert again["ok"]
    assert again["fingerprint"] == plan["fingerprint"]
    assert again["timings"] == plan["timings"]
    changed = audiobook_timings_plan(text + " الآن", 8.0, chapter=1)
    assert changed["ok"]
    assert changed["fingerprint"] != plan["fingerprint"]

    def _bad(text_arg, duration):
        bad = audiobook_timings_plan(text_arg, duration, chapter=1)
        assert not bad["ok"], (text_arg, duration)
        assert bad["errors"]
        return bad

    _bad("", 8.0)
    _bad("!!!", 8.0)
    _bad(text, 1.0)
    _bad("word " * 401, 600.0)
    _bad("word " * 100, 2.0)
    bad_chapter = audiobook_timings_plan(text, 8.0, chapter=0)
    assert not bad_chapter["ok"]


def test_check_audiobook_timings_contract():
    """A timings document is checked against the reader contract.

    A document built by the estimator passes; an overlap, a
    word-count mismatch, a missing version and a last word
    ending less than 0.5 s before the duration are all refused
    with the broken word or field named -- including the shape
    of the owner's shipped v1 chapter-01 file, whose last word
    ends exactly at the duration.
    """
    from film_pipeline import audiobook_timings_plan, \
        check_audiobook_timings

    plan = audiobook_timings_plan(
        "القلم الحي يرسم الفكرة. والصورة تحفظ المعنى",
        8.0, chapter=1)
    assert plan["ok"], plan["errors"]
    doc = {"version": 2, "chapter": 1, "duration": 8.0,
           "wordCount": plan["wordCount"],
           "words": plan["timings"]}
    good = check_audiobook_timings(doc)
    assert good["ok"], good["errors"]
    assert good["wordCount"] == 7
    assert good["tail_s"] >= 0.5

    def _bad_doc(**over):
        bad_doc = dict(doc)
        bad_doc.update(over)
        bad = check_audiobook_timings(bad_doc)
        assert not bad["ok"], over
        assert bad["errors"], over
        return bad

    _bad_doc(version=0)
    _bad_doc(chapter=100)
    _bad_doc(duration=0)
    _bad_doc(wordCount=6)
    overlap = [list(pair) for pair in plan["timings"]]
    overlap[1][0] = overlap[0][1] - 0.01
    _bad_doc(words=overlap)
    late = [list(pair) for pair in plan["timings"]]
    late[-1][1] = 7.9
    _bad_doc(words=late)
    # The shipped v1 file's shape: last word ends at the
    # duration, tail 0.0 -- honestly reported as failing.
    shipped = {"version": 1, "chapter": 1, "duration": 377.77,
               "wordCount": 2,
               "words": [[2.08, 2.82], [377.55, 377.77]]}
    assert not check_audiobook_timings(shipped)["ok"]
    assert not check_audiobook_timings("nope")["ok"]


def test_reading_reel_from_text_end_to_end():
    """A reading reel renders from raw text, byte-identical twice.

    Text + duration -> estimated timings -> reading plan ->
    MP4, with the generated timings passing the reader
    contract check; a text longer than 12 lines is refused.
    """
    import tempfile

    from film_pipeline import audiobook_timings_plan, \
        check_audiobook_timings, reading_reel_plan_from_text, \
        render_reading_reel

    text = ("القلم الحي يرسم الفكرة حرفا بعد حرف والكلمة تسبق "
            "الصورة والصورة تحفظ المعنى")
    plan = reading_reel_plan_from_text(
        1, "القلم الحي يرسم الفكرة", text, 8.0)
    assert plan["ok"], plan["errors"]
    assert plan["timings_fingerprint"]
    assert len(plan["words"]) == 13
    doc = {"version": 2, "chapter": 1, "duration": 8.0,
           "wordCount": 13, "words": plan["timings"]}
    assert check_audiobook_timings(doc)["ok"]
    with tempfile.TemporaryDirectory() as tmp:
        first = render_reading_reel(
            plan, os.path.join(tmp, "a"), overwrite=True)
        second = render_reading_reel(
            plan, os.path.join(tmp, "b"), overwrite=True)
        assert first["ok"] and second["ok"]
        assert second["frames"] == 192
        assert second["sha256"] == first["sha256"]
        assert second["word_count"] == 13
    long_text = "كلمة " * 49
    too_long = reading_reel_plan_from_text(
        1, "Test", long_text, 60.0)
    assert not too_long["ok"]
    assert too_long["errors"]


def test_determinism_proof_plan_valid_and_refusals():
    from film_pipeline import determinism_proof_plan
    plan = determinism_proof_plan("draw_lower_third_frame", 4.0, 24)
    assert plan["ok"], plan["errors"]
    assert plan["probe_frames"] == [0, 24, 48, 71, 95]
    assert plan["probe_count"] == 5
    assert plan["orders"] == ["forward", "backward", "shuffled"]
    again = determinism_proof_plan("draw_lower_third_frame", 4.0, 24)
    assert again["fingerprint"] == plan["fingerprint"]
    for bad in [determinism_proof_plan("", 4.0, 24),
                determinism_proof_plan("draw_x", 0.0, 24),
                determinism_proof_plan("draw_x", 4.0, 0),
                determinism_proof_plan("draw_x", 4.0, 24, probes=4),
                determinism_proof_plan("draw_x", 4.0, 24, probes=2),
                determinism_proof_plan("draw_x", 4.0, 24, probes=10),
                determinism_proof_plan("draw_x", 4.0, 24, seed=True),
                determinism_proof_plan("draw_x", 0.04, 24, probes=5)]:
        assert bad["ok"] is False and bad["errors"]


def test_prove_frame_determinism_passes_and_names_order_failure():
    import numpy as np

    from film_pipeline import (determinism_proof_plan,
                               draw_lower_third_frame,
                               lower_third_plan,
                               prove_frame_determinism)
    plan = lower_third_plan(name="@elkosif", title="Living Pen",
                            duration=4.0, fps=24)
    assert plan["ok"], plan["errors"]
    proof_plan = determinism_proof_plan(
        "draw_lower_third_frame", 4.0, 24)
    report = prove_frame_determinism(
        proof_plan, lambda t: draw_lower_third_frame(plan, t))
    assert report["ok"] is True, report["failures"]
    assert len(report["probes"]) == 5
    assert report["gates"]["g1"]["pass"] is True
    assert report["gates"]["g2"]["pass"] is True
    assert report["gates"]["g3"]["pass"] is None
    assert report["gates"]["g4"]["pass"] is True
    # An order-dependent draw: pixels depend on the previous
    # time drawn, so forward, backward and shuffled disagree.
    state = {"last": None}

    def _order_draw(t):
        arr = np.zeros((8, 8, 3), dtype=np.uint8)
        if state["last"] is not None and t < state["last"]:
            arr[:] = 255
        state["last"] = t
        return arr

    bad = prove_frame_determinism(proof_plan, _order_draw)
    assert bad["ok"] is False
    assert bad["failures"]
    assert any("t=" in f for f in bad["failures"])


def test_render_lower_third_with_proof():
    import tempfile

    from film_pipeline import lower_third_plan, render_lower_third
    plan = lower_third_plan(
        name="@elkosif", title="Living Pen · made in code",
        duration=2.0, fps=24)
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        plain = render_lower_third(
            plan, os.path.join(tmp, "a"), fps=24, overwrite=True)
        proven = render_lower_third(
            plan, os.path.join(tmp, "b"), fps=24, overwrite=True,
            prove=True)
        assert plain["ok"] and proven["ok"]
        assert proven["proof"] is not None
        assert proven["proof"]["ok"] is True
        assert len(proven["proof"]["probes"]) == 5
        assert proven["proof"]["gates"]["g4"]["pass"] is True
        # The proof gates the encode; it must not change it.
        assert proven["sha256"] == plain["sha256"]


def test_rhythm_sheet_plan_refuses_bad_hook_burst_and_off_grid_cut():
    from film_pipeline import beat_grid_plan, rhythm_sheet_plan
    grid = beat_grid_plan(120, 6.0, fps=24)
    assert grid["ok"], grid["errors"]
    assert grid["beat_count"] == 12
    assert grid["beat_s"] == 0.5
    assert grid["bar_starts"] == [0.0, 2.0, 4.0]
    shots = [{"name": "Hook", "start": 0.0, "end": 1.5},
             {"name": "Body", "start": 1.5, "end": 3.0},
             {"name": "Burst", "start": 3.0, "end": 6.0}]
    # Hook after 3 seconds is refused.
    late_hook = rhythm_sheet_plan(grid, shots, hook_s=3.5, burst_s=3.0)
    assert late_hook["ok"] is False
    assert any("hook" in e for e in late_hook["errors"])
    # Burst outside the middle third (2.0..4.0 s) is refused.
    late_burst = rhythm_sheet_plan(grid, shots, hook_s=1.0, burst_s=5.0)
    assert late_burst["ok"] is False
    assert any("burst" in e for e in late_burst["errors"])
    # A cut off the beat grid is refused, with the miss named.
    off_grid = [{"name": "Hook", "start": 0.0, "end": 1.3},
                {"name": "Body", "start": 1.3, "end": 3.0},
                {"name": "Burst", "start": 3.0, "end": 6.0}]
    bad_cut = rhythm_sheet_plan(grid, off_grid, hook_s=1.0, burst_s=3.0)
    assert bad_cut["ok"] is False
    assert any("off the beat grid" in e for e in bad_cut["errors"])
    assert any("0.2" in e for e in bad_cut["errors"])
    # A gap between shots is refused.
    gapped = [{"name": "Hook", "start": 0.0, "end": 1.5},
              {"name": "Body", "start": 2.0, "end": 3.0},
              {"name": "Burst", "start": 3.0, "end": 6.0}]
    bad_gap = rhythm_sheet_plan(grid, gapped, hook_s=1.0, burst_s=3.0)
    assert bad_gap["ok"] is False
    # The good sheet is ok: hook on beat 2, burst on beat 6,
    # one beat of rest at 2.5 s before it.
    plan = rhythm_sheet_plan(grid, shots, hook_s=1.0, burst_s=3.0)
    assert plan["ok"], plan["errors"]
    assert plan["hook_beat"] == 2
    assert plan["burst_beat"] == 6
    assert plan["rest_beat_s"] == 2.5
    assert plan["rest_beat"] == 5
    assert plan["shot_count"] == 3


def test_rhythm_frame_hash_is_deterministic():
    from film_pipeline import (beat_grid_plan, draw_rhythm_frame,
                               rhythm_frame_hash, rhythm_sheet_plan)
    grid = beat_grid_plan(120, 6.0, fps=24)
    plan = rhythm_sheet_plan(
        grid,
        shots=[{"name": "Hook", "start": 0.0, "end": 1.5},
               {"name": "Body", "start": 1.5, "end": 3.0},
               {"name": "Burst", "start": 3.0, "end": 6.0}],
        hook_s=1.0, burst_s=3.0)
    assert plan["ok"], plan["errors"]
    frame = draw_rhythm_frame(plan, 2.5)
    assert frame.size == (540, 960)
    assert frame.mode == "RGB"
    assert rhythm_frame_hash(plan, 2.5) \
        == rhythm_frame_hash(plan, 2.5)
    assert rhythm_frame_hash(plan, 2.5) \
        != rhythm_frame_hash(plan, 4.0)


def test_render_rhythm_reel_bytes_are_stable():
    import tempfile

    from film_pipeline import (beat_grid_plan, render_rhythm_reel,
                               rhythm_sheet_plan)
    grid = beat_grid_plan(120, 6.0, fps=24)
    plan = rhythm_sheet_plan(
        grid,
        shots=[{"name": "Hook", "start": 0.0, "end": 1.5},
               {"name": "Body", "start": 1.5, "end": 3.0},
               {"name": "Burst", "start": 3.0, "end": 6.0}],
        hook_s=1.0, burst_s=3.0)
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        first = render_rhythm_reel(
            plan, os.path.join(tmp, "a"), overwrite=True)
        second = render_rhythm_reel(
            plan, os.path.join(tmp, "b"), overwrite=True)
        assert first["ok"] and second["ok"]
        assert first["frames"] == 144
        assert first["deterministic"] is True
        assert first["sha256"] == second["sha256"]
        # A tampered fingerprint is refused at the render gate.
        tampered = dict(plan)
        tampered["fingerprint"] = "0" * 64
        try:
            render_rhythm_reel(
                tampered, os.path.join(tmp, "c"), overwrite=True)
        except ValueError as exc:
            assert "fingerprint mismatch" in str(exc)
        else:
            raise AssertionError("tampered plan was not refused")


def test_beat_probe_plan_counts_one_probe_per_beat():
    from film_pipeline import (beat_grid_plan, beat_probe_plan,
                               rhythm_sheet_plan)
    grid = beat_grid_plan(120, 6.0, fps=24)
    plan = rhythm_sheet_plan(
        grid,
        shots=[{"name": "Hook", "start": 0.0, "end": 1.5},
               {"name": "Body", "start": 1.5, "end": 3.0},
               {"name": "Burst", "start": 3.0, "end": 6.0}],
        hook_s=1.0, burst_s=3.0)
    assert plan["ok"], plan["errors"]
    probe = beat_probe_plan(plan)
    assert probe["ok"], probe["errors"]
    assert probe["probe_count"] == 12
    assert len(probe["probes"]) == 12
    assert probe["probes"][0] == {"beat": 0, "t": 0.0, "frame": 0,
                                  "bar_start": True}
    assert probe["probes"][4]["bar_start"] is True
    assert probe["probes"][5]["bar_start"] is False
    assert probe["probes"][11]["t"] == 5.5
    assert probe["cols"] == 4
    assert probe["rows"] == 3
    assert probe["sheet_width"] == 1080
    assert probe["sheet_height"] == 3 * (480 + 28)
    assert beat_probe_plan(plan)["fingerprint"] \
        == probe["fingerprint"]
    # Bad geometry is refused.
    assert beat_probe_plan(plan, cols=0)["ok"] is False
    # A tampered sheet fingerprint is refused.
    tampered = dict(plan)
    tampered["fingerprint"] = "0" * 64
    assert beat_probe_plan(tampered)["ok"] is False


def test_beat_probe_sheet_refuses_solid_and_frozen_frames():
    from PIL import Image, ImageDraw

    from film_pipeline import (beat_grid_plan, beat_probe_plan,
                               draw_beat_probe_sheet,
                               rhythm_sheet_plan)
    grid = beat_grid_plan(120, 6.0, fps=24)
    plan = rhythm_sheet_plan(
        grid,
        shots=[{"name": "Hook", "start": 0.0, "end": 1.5},
               {"name": "Body", "start": 1.5, "end": 3.0},
               {"name": "Burst", "start": 3.0, "end": 6.0}],
        hook_s=1.0, burst_s=3.0)
    probe = beat_probe_plan(plan)
    assert probe["ok"], probe["errors"]
    # A solid frame on beat 0 is refused, with the beat named.
    solid = Image.new("RGB", (540, 960), (8, 14, 30))
    try:
        draw_beat_probe_sheet(probe, plan,
                              draw=lambda p, t: solid)
    except ValueError as exc:
        assert "solid" in str(exc)
        assert "beat 0" in str(exc)
    else:
        raise AssertionError("solid probe frame was not refused")
    # A draw that never changes is refused at beat 1 as frozen.
    frozen = Image.new("RGB", (540, 960), (8, 14, 30))
    ImageDraw.Draw(frozen).ellipse([100, 100, 200, 200],
                                   fill=(255, 176, 92))
    try:
        draw_beat_probe_sheet(probe, plan,
                              draw=lambda p, t: frozen)
    except ValueError as exc:
        assert "frozen" in str(exc)
        assert "beat 1" in str(exc)
    else:
        raise AssertionError("frozen probe frames were not refused")
    # The real draw passes and tiles 12 thumbnails.
    sheet = draw_beat_probe_sheet(probe, plan)
    assert sheet.size == (1080, 1524)
    assert sheet.mode == "RGB"


def test_beat_probe_sheet_hash_is_deterministic():
    # Audit 2026-12-07: this helper was defined but never called.
    # It is now the determinism proof inside render_beat_probe_sheet.
    from film_pipeline import (beat_grid_plan, beat_probe_plan,
                               beat_probe_sheet_hash,
                               rhythm_sheet_plan)
    grid = beat_grid_plan(120, 6.0, fps=24)
    plan = rhythm_sheet_plan(
        grid,
        shots=[{"name": "Hook", "start": 0.0, "end": 1.5},
               {"name": "Body", "start": 1.5, "end": 3.0},
               {"name": "Burst", "start": 3.0, "end": 6.0}],
        hook_s=1.0, burst_s=3.0)
    probe = beat_probe_plan(plan)
    assert probe["ok"], probe["errors"]
    first = beat_probe_sheet_hash(probe, plan)
    assert beat_probe_sheet_hash(probe, plan) == first
    # One probe drawn a beat later changes the sheet.
    moved = dict(probe)
    moved["probes"] = [dict(p) for p in probe["probes"]]
    moved["probes"][1] = dict(moved["probes"][1], t=0.75)
    assert beat_probe_sheet_hash(moved, plan) != first


def test_render_beat_probe_sheet_reports_sheet_hash():
    import os
    import tempfile

    from film_pipeline import (beat_grid_plan, beat_probe_plan,
                               beat_probe_sheet_hash,
                               render_beat_probe_sheet,
                               rhythm_sheet_plan)
    grid = beat_grid_plan(120, 6.0, fps=24)
    plan = rhythm_sheet_plan(
        grid,
        shots=[{"name": "Hook", "start": 0.0, "end": 1.5},
               {"name": "Body", "start": 1.5, "end": 3.0},
               {"name": "Burst", "start": 3.0, "end": 6.0}],
        hook_s=1.0, burst_s=3.0)
    probe = beat_probe_plan(plan)
    assert probe["ok"], probe["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        report = render_beat_probe_sheet(probe, plan, tmp)
        assert report["ok"] is True
        assert report["sheet_sha256"] \
            == beat_probe_sheet_hash(probe, plan)
        assert os.path.exists(report["out_png"])


def test_render_rhythm_reel_with_probe_writes_sheet_and_keeps_bytes():
    import os
    import tempfile

    from film_pipeline import (beat_grid_plan, beat_probe_plan,
                               render_beat_probe_sheet,
                               render_rhythm_reel,
                               rhythm_sheet_plan)
    grid = beat_grid_plan(120, 6.0, fps=24)
    plan = rhythm_sheet_plan(
        grid,
        shots=[{"name": "Hook", "start": 0.0, "end": 1.5},
               {"name": "Body", "start": 1.5, "end": 3.0},
               {"name": "Burst", "start": 3.0, "end": 6.0}],
        hook_s=1.0, burst_s=3.0)
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        plain = render_rhythm_reel(
            plan, os.path.join(tmp, "plain"), overwrite=True)
        probed = render_rhythm_reel(
            plan, os.path.join(tmp, "probed"), overwrite=True,
            probe=True)
        # The probe does not touch the encode: same bytes.
        assert probed["sha256"] == plain["sha256"]
        assert probed["probe"]["ok"] is True
        assert probed["probe"]["probe_count"] == 12
        assert len(probed["probe"]["probes"]) == 12
        assert probed["probe"]["probes"][0]["beat"] == 0
        assert os.path.exists(probed["probe"]["out_png"])
        assert probed["probe"]["sheet_width"] == 1080
        # A tampered probe plan is refused at the sheet render.
        probe = beat_probe_plan(plan)
        tampered = dict(probe)
        tampered["fingerprint"] = "0" * 64
        try:
            render_beat_probe_sheet(
                tampered, plan, os.path.join(tmp, "sheet"),
                overwrite=True)
        except ValueError as exc:
            assert "fingerprint mismatch" in str(exc)
        else:
            raise AssertionError("tampered probe plan was not refused")


def test_carry_probe_plan_names_bare_jump_and_shared_carry():
    from film_pipeline import carry_probe_plan

    carried = [{"name": "Hook", "start": 0.0, "end": 1.5,
                "carry": ["progress-bar", "gold-hud"]},
               {"name": "Body", "start": 1.5, "end": 3.0,
                "carry": ["progress-bar", "blueprint-grid"]},
               {"name": "Burst", "start": 3.0, "end": 6.0,
                "carry": ["progress-bar", "gold-hud"]}]
    probe = carry_probe_plan(carried)
    assert probe["ok"], probe["errors"]
    assert len(probe["cuts"]) == 2
    assert probe["cuts"][0]["cut_s"] == 1.5
    assert probe["cuts"][0]["shared"] == ["progress-bar"]
    assert probe["cuts"][1]["shared"] == ["progress-bar"]
    assert probe["jumps"] == []
    # A cut with nothing in common is a bare jump, named.
    bare = [{"name": "Hook", "start": 0.0, "end": 1.5,
             "carry": ["progress-bar"]},
            {"name": "Body", "start": 1.5, "end": 3.0,
             "carry": ["blueprint-grid"]},
            {"name": "Burst", "start": 3.0, "end": 6.0,
             "carry": ["progress-bar"]}]
    refused = carry_probe_plan(bare)
    assert refused["ok"] is False
    assert len(refused["jumps"]) == 2
    assert refused["jumps"][0]["from"] == "Hook"
    assert refused["jumps"][0]["to"] == "Body"
    assert refused["jumps"][1]["from"] == "Body"
    assert refused["jumps"][1]["to"] == "Burst"
    assert any("bare jump" in e for e in refused["errors"])
    assert any("1.5" in e for e in refused["errors"])
    # A shot with no carry carries nothing.
    silent = [{"name": "Hook", "start": 0.0, "end": 1.5,
               "carry": ["progress-bar"]},
              {"name": "Body", "start": 1.5, "end": 3.0},
              {"name": "Burst", "start": 3.0, "end": 6.0,
               "carry": ["progress-bar"]}]
    assert carry_probe_plan(silent)["ok"] is False
    # One shot has no cuts and always passes.
    assert carry_probe_plan(
        [{"name": "Only", "start": 0.0, "end": 6.0}])["ok"] is True
    # Malformed carry is refused.
    assert carry_probe_plan(
        [{"name": "Hook", "start": 0.0, "end": 1.5,
          "carry": ["progress-bar", "progress-bar"]},
         {"name": "Body", "start": 1.5, "end": 6.0,
          "carry": ["progress-bar"]}])["ok"] is False


def test_rhythm_sheet_plan_carry_required_refuses_bare_jump():
    from film_pipeline import beat_grid_plan, rhythm_sheet_plan

    grid = beat_grid_plan(120, 6.0, fps=24)
    assert grid["ok"], grid["errors"]
    carried = [{"name": "Hook", "start": 0.0, "end": 1.5,
                "carry": ["progress-bar", "gold-hud"]},
               {"name": "Body", "start": 1.5, "end": 3.0,
                "carry": ["progress-bar", "blueprint-grid"]},
               {"name": "Burst", "start": 3.0, "end": 6.0,
                "carry": ["progress-bar", "gold-hud"]}]
    plan = rhythm_sheet_plan(grid, carried, hook_s=1.0,
                             burst_s=3.0, carry_required=True)
    assert plan["ok"], plan["errors"]
    assert plan["carry_required"] is True
    assert plan["shots"][0]["carry"] == ["progress-bar",
                                         "gold-hud"]
    # The same shots without carry are fine when not required.
    plain = rhythm_sheet_plan(
        grid,
        shots=[{"name": "Hook", "start": 0.0, "end": 1.5},
               {"name": "Body", "start": 1.5, "end": 3.0},
               {"name": "Burst", "start": 3.0, "end": 6.0}],
        hook_s=1.0, burst_s=3.0)
    assert plain["ok"], plain["errors"]
    assert plain["shots"][0]["carry"] == []
    # Required carry refuses the bare jump, naming the cut.
    bare = [{"name": "Hook", "start": 0.0, "end": 1.5,
             "carry": ["progress-bar"]},
            {"name": "Body", "start": 1.5, "end": 3.0,
             "carry": ["blueprint-grid"]},
            {"name": "Burst", "start": 3.0, "end": 6.0,
             "carry": ["progress-bar"]}]
    refused = rhythm_sheet_plan(grid, bare, hook_s=1.0,
                                burst_s=3.0, carry_required=True)
    assert refused["ok"] is False
    assert any("bare jump" in e for e in refused["errors"])
    assert any("Hook" in e for e in refused["errors"])


def test_render_rhythm_reel_with_carry_refuses_bare_jump_and_keeps_bytes():
    import os
    import tempfile

    from film_pipeline import (beat_grid_plan, render_rhythm_reel,
                               rhythm_sheet_plan)
    grid = beat_grid_plan(120, 6.0, fps=24)
    carried = rhythm_sheet_plan(
        grid,
        shots=[{"name": "Hook", "start": 0.0, "end": 1.5,
                "carry": ["progress-bar", "gold-hud"]},
               {"name": "Body", "start": 1.5, "end": 3.0,
                "carry": ["progress-bar", "blueprint-grid"]},
               {"name": "Burst", "start": 3.0, "end": 6.0,
                "carry": ["progress-bar", "gold-hud"]}],
        hook_s=1.0, burst_s=3.0, carry_required=True)
    assert carried["ok"], carried["errors"]
    bare = rhythm_sheet_plan(
        grid,
        shots=[{"name": "Hook", "start": 0.0, "end": 1.5},
               {"name": "Body", "start": 1.5, "end": 3.0},
               {"name": "Burst", "start": 3.0, "end": 6.0}],
        hook_s=1.0, burst_s=3.0)
    assert bare["ok"], bare["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        plain = render_rhythm_reel(
            carried, os.path.join(tmp, "plain"), overwrite=True)
        gated = render_rhythm_reel(
            carried, os.path.join(tmp, "gated"), overwrite=True,
            carry=True)
        # The carry gate does not touch the encode: same bytes.
        assert gated["sha256"] == plain["sha256"]
        assert gated["carry"]["ok"] is True
        assert len(gated["carry"]["cuts"]) == 2
        assert gated["carry"]["cuts"][0]["shared"] \
            == ["progress-bar"]
        # A plan with bare jumps is refused at render time.
        try:
            render_rhythm_reel(
                bare, os.path.join(tmp, "refused"),
                overwrite=True, carry=True)
        except ValueError as exc:
            assert "bare jump" in str(exc)
        else:
            raise AssertionError("bare jump was not refused")


def test_reel_manifest_plan_validates_and_fingerprints():
    from film_pipeline import (reel_manifest_fingerprint,
                               reel_manifest_plan)

    plan = reel_manifest_plan("Demo reel", "instagram_reel", 2.0)
    assert plan["ok"], plan["errors"]
    assert plan["fingerprint"] == reel_manifest_fingerprint(plan)
    assert [s["name"] for s in plan["stages"]] == [
        "cut", "captions", "scenes", "music", "render",
        "verify"]
    assert all(s["status"] == "pending" for s in plan["stages"])
    assert plan["width"] == 1080 and plan["height"] == 1920
    assert plan["fps"] == 30
    # A silent reel omits music; a from-nothing reel omits cut.
    subset = reel_manifest_plan(
        "Silent", "tiktok", 2.0,
        stages=["cut", "captions", "scenes", "render",
                "verify"])
    assert subset["ok"], subset["errors"]
    assert [s["name"] for s in subset["stages"]] == [
        "cut", "captions", "scenes", "render", "verify"]
    # Out-of-order, duplicated and unknown stages are refused.
    for bad in (["verify", "scenes"], ["cut", "cut"],
                ["grade"]):
        refused = reel_manifest_plan("Bad", "tiktok", 2.0,
                                     stages=bad)
        assert refused["ok"] is False
        assert refused["errors"]
    assert reel_manifest_plan(
        "Bad", "unknown_preset", 2.0)["ok"] is False
    assert reel_manifest_plan(
        "Bad", "instagram_reel", 2000.0)["ok"] is False
    # Editing the duration breaks the fingerprint.
    tampered = dict(plan)
    tampered["duration"] = 3.0
    assert reel_manifest_fingerprint(tampered) \
        != plan["fingerprint"]


def test_reel_manifest_stage_order_and_resume():
    from film_pipeline import (reel_manifest_mark_stage,
                               reel_manifest_plan,
                               reel_manifest_resume)

    plan = reel_manifest_plan(
        "Order", "tiktok", 2.0,
        stages=["cut", "render", "verify"])
    assert reel_manifest_resume(plan) == "cut"
    try:
        reel_manifest_mark_stage(plan, "render", "b" * 64)
    except ValueError as exc:
        assert "still pending" in str(exc)
    else:
        raise AssertionError("out-of-order mark was not refused")
    try:
        reel_manifest_mark_stage(plan, "cut", "")
    except ValueError as exc:
        assert "artifact_hash" in str(exc)
    else:
        raise AssertionError("empty artifact hash was not refused")
    marked = reel_manifest_mark_stage(plan, "cut", "a" * 64)
    # The input manifest is untouched (pure function).
    assert plan["stages"][0]["status"] == "pending"
    assert reel_manifest_resume(plan) == "cut"
    assert reel_manifest_resume(marked) == "render"
    marked = reel_manifest_mark_stage(marked, "render", "b" * 64)
    marked = reel_manifest_mark_stage(marked, "verify", "c" * 64)
    assert reel_manifest_resume(marked) is None
    try:
        reel_manifest_mark_stage(marked, "cut", "d" * 64)
    except ValueError as exc:
        assert "already done" in str(exc)
    else:
        raise AssertionError(
            "re-marking a done stage was not refused")
    tampered = dict(plan)
    tampered["fingerprint"] = "0" * 64
    try:
        reel_manifest_resume(tampered)
    except ValueError as exc:
        assert "fingerprint mismatch" in str(exc)
    else:
        raise AssertionError("tampered manifest was not refused")


def test_reel_manifest_save_load_roundtrip():
    import json
    import os
    import tempfile

    from film_pipeline import (load_reel_manifest,
                               reel_manifest_mark_stage,
                               reel_manifest_plan,
                               save_reel_manifest)

    plan = reel_manifest_plan("Roundtrip", "tiktok", 2.0)
    marked = reel_manifest_mark_stage(plan, "cut", "a" * 64)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "reel.json")
        assert save_reel_manifest(marked, path) == path
        loaded = load_reel_manifest(path)
        assert loaded["fingerprint"] == marked["fingerprint"]
        assert loaded["stages"][0]["status"] == "done"
        # Editing the file on disk breaks the load.
        with open(path, encoding="utf-8") as fh:
            raw = json.load(fh)
        raw["stages"][0]["artifact_hash"] = "f" * 64
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(raw, fh, indent=2, sort_keys=True)
        try:
            load_reel_manifest(path)
        except ValueError as exc:
            assert "fingerprint mismatch" in str(exc)
        else:
            raise AssertionError("tampered file was not refused")
        # A tampered manifest is refused before any write.
        tampered = dict(marked)
        tampered["fingerprint"] = "0" * 64
        try:
            save_reel_manifest(
                tampered, os.path.join(tmp, "nope.json"))
        except ValueError as exc:
            assert "fingerprint mismatch" in str(exc)
        else:
            raise AssertionError("tampered save was not refused")
        assert not os.path.exists(os.path.join(tmp, "nope.json"))


def test_render_delivery_marks_manifest_render_stage():
    import os
    import tempfile

    import numpy as np

    from film_pipeline import (delivery_approval_plan,
                               delivery_preset_plan,
                               load_reel_manifest,
                               reel_manifest_mark_stage,
                               reel_manifest_plan,
                               reel_manifest_resume,
                               render_delivery)

    preset = delivery_preset_plan("instagram_reel", 1.0)
    assert preset["ok"], preset["errors"]
    approval = delivery_approval_plan(
        "instagram_reel", 1.0, preset["fingerprint"],
        [{"name": "draft", "decision": "approved",
          "approver": "owner",
          "approved_hash": preset["fingerprint"]}])
    assert approval["verdict"] == "deliver"
    manifest = reel_manifest_plan(
        "Manifest render", "instagram_reel", 1.0,
        stages=["cut", "captions", "scenes", "render",
                "verify"])

    def _draw(t):
        shade = int(t * 10) % 256
        return np.full((1920, 1080, 3), shade, dtype=np.uint8)

    with tempfile.TemporaryDirectory() as tmp:
        # Rendering before the earlier stages are done is refused.
        try:
            render_delivery(preset, _draw, tmp,
                            filename="too_early.mp4",
                            approval=approval, manifest=manifest)
        except ValueError as exc:
            assert "not ready to render" in str(exc)
            assert "'cut'" in str(exc)
        else:
            raise AssertionError(
                "render with pending stages was not refused")
        # A manifest for another preset is refused too.
        other = reel_manifest_plan(
            "Other", "tiktok", 1.0,
            stages=["cut", "captions", "scenes", "render",
                    "verify"])
        other = reel_manifest_mark_stage(other, "cut", "a" * 64)
        other = reel_manifest_mark_stage(
            other, "captions", "b" * 64)
        other = reel_manifest_mark_stage(other, "scenes", "c" * 64)
        try:
            render_delivery(preset, _draw, tmp,
                            filename="wrong_preset.mp4",
                            approval=approval, manifest=other)
        except ValueError as exc:
            assert "do not match" in str(exc)
        else:
            raise AssertionError(
                "preset-mismatched manifest was not refused")
        for stage, digest in (("cut", "a" * 64),
                              ("captions", "b" * 64),
                              ("scenes", "c" * 64)):
            manifest = reel_manifest_mark_stage(
                manifest, stage, digest)
        manifest_path = os.path.join(tmp, "reel.json")
        report = render_delivery(
            preset, _draw, tmp, filename="manifest.mp4",
            overwrite=True, approval=approval,
            manifest=manifest, manifest_path=manifest_path)
        assert report["ok"]
        assert report["manifest"]["stages"][3]["name"] == "render"
        assert report["manifest"]["stages"][3]["status"] == "done"
        assert report["manifest"]["stages"][3]["artifact_hash"] \
            == report["sha256"]
        assert report["manifest_path"] == manifest_path
        assert reel_manifest_resume(report["manifest"]) == "verify"
        saved = load_reel_manifest(manifest_path)
        assert saved["fingerprint"] \
            == report["manifest"]["fingerprint"]


def test_template_pack_plan_validates_and_badges():
    """A template pack validates style, shots, badge and fonts.

    The adu model: one pack carries a style, a shot group, safe
    margins, a corner badge and a font fallback chain. Shots tile
    from 0 with no gaps, each at most 30 s, the pack at most 90 s;
    the badge alternates the total length (even seconds) and the
    pack mark (odd seconds); the fingerprint is stable.
    """
    from film_pipeline import (TEMPLATE_PACK_STYLES,
                               template_pack_badge,
                               template_pack_plan)

    shots = [{"name": "Hook", "text": "The pen draws itself.",
              "duration": 2.0},
             {"name": "Body", "text": "Every frame is code.",
              "duration": 2.0},
             {"name": "Close", "text": "Watch it move.",
              "duration": 2.0}]
    plan = template_pack_plan("demo-pack", "vibrant", shots)
    assert plan["ok"], plan["errors"]
    assert plan["duration"] == 6.0
    assert plan["shot_count"] == 3
    assert plan["shots"][0]["start"] == 0.0
    assert plan["shots"][1]["start"] == 2.0
    assert plan["shots"][1]["end"] == 4.0
    assert plan["shots"][2]["end"] == 6.0
    assert plan["total_frames"] == 144
    assert plan["safe_margin_px"] == 64
    assert plan["fonts"] == ["Amiri", "DejaVu Sans"]
    assert plan["style_label"] == "Vibrant colour"
    again = template_pack_plan("demo-pack", "vibrant", shots)
    assert again["fingerprint"] == plan["fingerprint"]
    assert len(TEMPLATE_PACK_STYLES) == 6
    assert "modern-talk" in TEMPLATE_PACK_STYLES
    assert "paper-explainer" in TEMPLATE_PACK_STYLES
    # Badge: even seconds show the total length, odd seconds
    # show the pack mark.
    assert template_pack_badge(plan, 0.2) == {"kind": "time",
                                              "text": "00:06"}
    assert template_pack_badge(plan, 1.2) == {"kind": "logo",
                                              "text": "LIVING PEN"}
    assert template_pack_badge(plan, 5.9)["kind"] == "logo"
    # Refusals name the problem.
    assert template_pack_plan("x", "nope", shots)["ok"] is False
    assert template_pack_plan("x", "vibrant", [])["ok"] is False
    assert template_pack_plan(
        "x", "vibrant",
        [{"name": "A", "text": "t", "duration": 0}])["ok"] is False
    assert template_pack_plan(
        "x", "vibrant",
        [{"name": "A", "text": "t", "duration": 31}])["ok"] is False
    assert template_pack_plan(
        "x", "vibrant",
        [{"name": "A", "text": "t", "duration": 46},
         {"name": "B", "text": "t", "duration": 46}])["ok"] is False
    assert template_pack_plan("x", "vibrant", shots,
                              safe_margin_px=10)["ok"] is False
    assert template_pack_plan("x", "vibrant", shots,
                              badge_text="")["ok"] is False
    assert template_pack_plan("x", "vibrant", shots,
                              fonts=[])["ok"] is False


def test_template_pack_frame_respects_safe_margins():
    """A pack frame keeps its card inside the safe margins.

    Left and right of the card the frame is bare backdrop; the
    card's top edge strip, above any text, is card colour. The
    frame hash is stable at one instant and changes with the
    active shot.
    """
    from film_pipeline import (draw_template_pack_frame,
                               template_pack_frame_hash,
                               template_pack_plan)

    plan = template_pack_plan(
        "margin-pack", "modern-talk",
        [{"name": "Hook", "text": "The pen draws itself.",
          "duration": 2.0},
         {"name": "Body", "text": "Every frame is code.",
          "duration": 2.0}],
        safe_margin_px=64)
    assert plan["ok"], plan["errors"]
    frame = draw_template_pack_frame(plan, 0.5)
    assert frame.size == (540, 960) and frame.mode == "RGB"
    style_bg = (243, 239, 229)
    # Outside the card, left and right of it, is bare backdrop.
    assert frame.getpixel((32, 480)) == style_bg
    assert frame.getpixel((508, 480)) == style_bg
    # The card's top edge strip, above any text, is card colour.
    card_y0 = round(960 * 0.18)
    assert frame.getpixel((270, card_y0 + 6)) == (255, 255, 255)
    # Same instant, same pixels; a different shot, different
    # pixels.
    assert template_pack_frame_hash(plan, 0.5) \
        == template_pack_frame_hash(plan, 0.5)
    assert template_pack_frame_hash(plan, 0.5) \
        != template_pack_frame_hash(plan, 2.5)


def test_template_pack_render_is_deterministic_and_tamperproof():
    """A pack render is byte-stable and refuses a tampered plan.

    The render report carries a 64-hex sha256 and the
    determinism proof; verify_delivery confirms the exact
    duration, size and clean decode. Re-rendering the same
    pack lands on the same bytes; editing one shot's text
    after planning is caught and refused.
    """
    import copy
    import os
    import tempfile

    from film_pipeline import (render_template_pack_reel,
                               template_pack_plan, verify_delivery)

    plan = template_pack_plan(
        "render-pack", "vibrant",
        [{"name": "Hook", "text": "The pen draws itself.",
          "duration": 2.0},
         {"name": "Body", "text": "Every frame is code.",
          "duration": 2.0},
         {"name": "Close", "text": "Watch it move.",
          "duration": 2.0}])
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "template_pack")
        rep = render_template_pack_reel(plan, out_dir)
        assert rep["ok"] and rep["frames"] == 144, rep
        assert rep["duration"] == 6.0 and rep["fps"] == 24
        assert rep["style"] == "vibrant"
        assert rep["deterministic"] is True
        assert len(rep["sha256"]) == 64
        assert os.path.getsize(rep["out_mp4"]) > 1000
        check = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 6.0, "width": 540, "height": 960,
             "fps": 24, "expect_audio": False})
        assert check["ok"], check
        again = render_template_pack_reel(plan, out_dir,
                                          overwrite=True)
        assert again["sha256"] == rep["sha256"]
        tampered = copy.deepcopy(plan)
        tampered["shots"][0]["text"] = "Edited after planning."
        try:
            render_template_pack_reel(tampered, out_dir,
                                      overwrite=True)
        except ValueError as exc:
            assert "fingerprint mismatch" in str(exc)
        else:
            raise AssertionError("tampered pack rendered")



def _stage_story_words():
    """The 15-word demo transcript shared by the stage-story tests."""
    rows = [("The", 0.0, 0.3), ("pen", 0.3, 0.55),
            ("draws", 0.55, 0.9), ("every", 0.9, 1.15),
            ("frame", 1.15, 1.5), ("in", 1.5, 1.65),
            ("code.", 1.65, 2.0), ("No", 2.0, 2.25),
            ("camera,", 2.25, 2.6), ("no", 2.6, 2.75),
            ("studio,", 2.75, 3.15), ("just", 3.15, 3.4),
            ("rules", 3.4, 3.75), ("and", 3.75, 3.9),
            ("light.", 3.9, 4.3)]
    return [{"w": w, "s": s, "e": e} for w, s, e in rows]


def _stage_story_panels():
    """Two panels anchored to spoken words, card then hero."""
    return [{"anchor": "draws", "title": "Code-drawn frames",
             "body": "Every frame is Pillow and math.",
             "kind": "card"},
            {"anchor": "rules", "title": "Rules, not renders",
             "body": "The beat sheet is the script.",
             "kind": "hero"}]


def test_stage_story_plan_resolves_beats_from_words():
    """A stage story resolves its panels from spoken words.

    The video-from-code model: every cue comes from a spoken
    word, never a typed time -- a panel enters 0.25 s after its
    anchor word ends, panels resolve in spoken order, and the
    at() rule is case-insensitive, matches at the word start,
    treats punctuation as part of the match, and demands
    ``after`` for a repeated word. A silence longer than 1.2 s
    refuses the plan: nothing on screen would change.
    """
    from film_pipeline import (stage_story_beat,
                               stage_story_plan)

    plan = stage_story_plan(
        _stage_story_words(), _stage_story_panels(),
        speaker_name="Living Pen", speaker_role="Code animation",
        keywords=["pen", "code"])
    assert plan["ok"], plan["errors"]
    assert plan["duration"] == 4.3
    assert plan["panel_count"] == 2
    assert plan["cue_count"] == 5
    assert plan["total_frames"] == 103
    assert plan["panels"][0]["enter"] == 1.15
    assert plan["panels"][0]["exit"] == 4.0
    assert plan["panels"][1]["enter"] == 4.0
    assert plan["panels"][1]["exit"] == 4.3
    assert plan["theme"] == "stage-story"
    again = stage_story_plan(
        _stage_story_words(), _stage_story_panels(),
        speaker_name="Living Pen", speaker_role="Code animation",
        keywords=["pen", "code"])
    assert again["fingerprint"] == plan["fingerprint"]
    beat = stage_story_beat(plan, "draws")
    assert beat == {"word": "draws", "index": 2,
                    "start": 0.55, "end": 0.9}
    assert stage_story_beat(plan, "code.")["index"] == 6
    assert stage_story_beat(plan, "code")["index"] == 6
    # A repeated word needs ``after``; with it, the later one wins.
    bad = stage_story_plan(
        _stage_story_words(),
        [{"anchor": "no", "title": "T", "body": "B"}])
    assert bad["ok"] is False
    assert "occurs 2 times" in " ".join(bad["errors"])
    later = stage_story_plan(
        _stage_story_words(),
        [{"anchor": "no", "after": "camera,",
          "title": "T", "body": "B"}])
    assert later["ok"], later["errors"]
    assert later["panels"][0]["anchor_index"] == 9
    assert later["panels"][0]["enter"] == 3.0
    # Refusals name the problem.
    missing = stage_story_plan(
        _stage_story_words(),
        [{"anchor": "nope", "title": "T", "body": "B"}])
    assert missing["ok"] is False
    assert "word not found: 'nope'" in " ".join(missing["errors"])
    gap_words = [{"w": "One", "s": 0.0, "e": 0.3},
                 {"w": "two", "s": 2.5, "e": 2.8}]
    gap = stage_story_plan(
        gap_words, [{"anchor": "two", "title": "T", "body": "B"}])
    assert gap["ok"] is False
    assert "static for more than 1.2 s" in " ".join(gap["errors"])
    assert stage_story_plan(
        _stage_story_words(), _stage_story_panels(),
        width=100)["ok"] is False
    assert stage_story_plan(
        _stage_story_words(), [])["ok"] is False


def test_stage_story_frame_three_bands_and_captions():
    """A stage-story frame is three bands with live captions.

    Top: flat paper stage, bare before the first panel enters,
    the card white once it does, the hero card dark. Middle:
    the dark caption seam. Bottom: the speaker feed on ink.
    The frame hash is stable at one instant and changes when a
    panel enters; a face track moves the silhouette.
    """
    from film_pipeline import (STAGE_STORY_THEME,
                               draw_stage_story_frame,
                               stage_story_frame_hash,
                               stage_story_plan)

    plan = stage_story_plan(
        _stage_story_words(), _stage_story_panels(),
        speaker_name="Living Pen", speaker_role="Code animation",
        keywords=["pen", "code"])
    assert plan["ok"], plan["errors"]
    paper = STAGE_STORY_THEME["paper"]
    ink = STAGE_STORY_THEME["ink"]
    early = draw_stage_story_frame(plan, 0.1)
    assert early.size == (540, 960) and early.mode == "RGB"
    assert early.getpixel((20, 20)) == paper
    assert early.getpixel((20, 470)) == ink
    assert early.getpixel((10, 900)) == ink
    assert early.getpixel((270, 60)) == paper
    card = draw_stage_story_frame(plan, 1.5)
    assert card.getpixel((270, 52)) == (255, 255, 255)
    hero = draw_stage_story_frame(plan, 4.29)
    assert hero.getpixel((270, 52)) == ink
    assert stage_story_frame_hash(plan, 1.5) \
        == stage_story_frame_hash(plan, 1.5)
    assert stage_story_frame_hash(plan, 0.5) \
        != stage_story_frame_hash(plan, 1.5)
    tracked = stage_story_plan(
        _stage_story_words(), _stage_story_panels(),
        speaker_name="Living Pen", speaker_role="Code animation",
        face=[{"t": 0.0, "cx": 0.35, "cy": 0.42},
              {"t": 4.3, "cx": 0.65, "cy": 0.42}])
    assert tracked["ok"], tracked["errors"]
    assert tracked["face"][0] == {"t": 0.0, "cx": 0.35,
                                  "cy": 0.42}
    assert stage_story_frame_hash(tracked, 0.1) \
        != stage_story_frame_hash(plan, 0.1)


def test_stage_story_render_is_deterministic_and_tamperproof():
    """A stage-story render is byte-stable and refuses tampering.

    The render report carries a 64-hex sha256 and the
    determinism proof; verify_delivery confirms the exact
    duration, size and clean decode. Re-rendering the same
    story lands on the same bytes; editing one panel's body
    after planning is caught and refused.
    """
    import copy
    import os
    import tempfile

    from film_pipeline import (render_stage_story_reel,
                               stage_story_plan, verify_delivery)

    plan = stage_story_plan(
        _stage_story_words(), _stage_story_panels(),
        speaker_name="Living Pen", speaker_role="Code animation",
        keywords=["pen", "code"])
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "stage_story")
        rep = render_stage_story_reel(plan, out_dir,
                                      overwrite=True)
        assert rep["ok"]
        assert rep["frames"] == 103
        assert rep["panel_count"] == 2
        assert rep["cue_count"] == 5
        assert rep["deterministic"] is True
        assert len(rep["sha256"]) == 64
        assert os.path.getsize(rep["out_mp4"]) > 1000
        check = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 4.3, "width": 540, "height": 960,
             "fps": 24, "expect_audio": False})
        assert check["ok"], check
        again = render_stage_story_reel(plan, out_dir,
                                        overwrite=True)
        assert again["sha256"] == rep["sha256"]
        tampered = copy.deepcopy(plan)
        tampered["panels"][0]["body"] = "Edited after planning."
        try:
            render_stage_story_reel(tampered, out_dir,
                                    overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
def _split_talking_head_sections():
    """Two sections anchored to spoken words, card then counter."""
    return [{"name": "Code-drawn frames", "anchor": "draws",
             "text": "Every frame is Pillow and math.",
             "graphic": {"kind": "card", "band": "slot"}},
            {"name": "Count the beats", "anchor": "rules",
             "text": "The counter climbs on the word.",
             "graphic": {"kind": "counter", "band": "slot"},
             "punch_in": True}]


def test_split_talking_head_plan_word_anchored_and_lane_guard():
    """A split talking head cuts at spoken words, on the word.

    The open-edits model: every section cuts at its anchor
    word's start, its graphic lands on the word (at most 0.1 s
    early), and the one-moving-stream-per-band lane guard
    refuses two moving graphics in the same band whose windows
    overlap -- a graphic that starts 0.1 s early can collide
    with the previous section's moving stream. A missing anchor
    or a bad kind or band is refused with the problem named.
    """
    from film_pipeline import split_talking_head_plan

    plan = split_talking_head_plan(
        _stage_story_words(), _split_talking_head_sections(),
        speaker_name="Living Pen")
    assert plan["ok"], plan["errors"]
    assert plan["duration"] == 4.3
    assert plan["section_count"] == 2
    assert plan["cue_count"] == 5
    assert plan["total_frames"] == 103
    assert plan["sections"][0]["t0"] == 0.55
    assert plan["sections"][0]["exit"] == 3.4
    assert plan["sections"][1]["t0"] == 3.4
    assert plan["sections"][1]["exit"] == 4.3
    assert plan["sections"][1]["punch_in"] is True
    assert plan["theme"] == "split-talking-head"
    assert plan["band_w"] == 1056
    assert plan["band_h"] == 960
    assert plan["band_y"] == 936
    again = split_talking_head_plan(
        _stage_story_words(), _split_talking_head_sections(),
        speaker_name="Living Pen")
    assert again["fingerprint"] == plan["fingerprint"]
    # A graphic 0.2 s before its anchor word is too early.
    early = split_talking_head_plan(
        _stage_story_words(),
        [{"name": "Too early", "anchor": "draws",
          "graphic": {"kind": "card", "band": "slot",
                      "start": 0.35}}])
    assert early["ok"] is False
    assert "at most 0.1 s early" in " ".join(early["errors"])
    # Two moving streams in the slot overlap by the 0.1 s early
    # start of the second graphic.
    clash = split_talking_head_plan(
        _stage_story_words(),
        [{"name": "Counter one", "anchor": "draws",
          "graphic": {"kind": "counter", "band": "slot"}},
         {"name": "Gif two", "anchor": "rules",
          "graphic": {"kind": "gif", "band": "slot",
                      "start": 3.3}}])
    assert clash["ok"] is False
    assert "lane guard" in " ".join(clash["errors"])
    # The same two moving kinds in different bands are fine.
    split_lanes = split_talking_head_plan(
        _stage_story_words(),
        [{"name": "Counter one", "anchor": "draws",
          "graphic": {"kind": "counter", "band": "slot"}},
         {"name": "Gif two", "anchor": "rules",
          "graphic": {"kind": "gif", "band": "band",
                      "start": 3.3}}])
    assert split_lanes["ok"], split_lanes["errors"]
    # Refusals name the problem.
    missing = split_talking_head_plan(
        _stage_story_words(),
        [{"name": "Nope", "anchor": "nope",
          "graphic": {"kind": "card", "band": "slot"}}])
    assert missing["ok"] is False
    assert "word not found: 'nope'" in " ".join(missing["errors"])
    bad_kind = split_talking_head_plan(
        _stage_story_words(),
        [{"name": "Bad", "anchor": "draws",
          "graphic": {"kind": "explode", "band": "slot"}}])
    assert bad_kind["ok"] is False
    assert "graphic kind" in " ".join(bad_kind["errors"])
    bad_band = split_talking_head_plan(
        _stage_story_words(),
        [{"name": "Bad", "anchor": "draws",
          "graphic": {"kind": "card", "band": "middle"}}])
    assert bad_band["ok"] is False
    assert "graphic band" in " ".join(bad_band["errors"])
    assert split_talking_head_plan(
        _stage_story_words(), [])["ok"] is False


def test_split_talking_head_frame_slot_line_and_band():
    """A split frame is slot, accent line, live band.

    Top: the animation slot carries the active section's card.
    Middle: the accent split line, with captions resting on it.
    Bottom: the live band (1056x960 at y=936, PACK LOCK) with
    the speaker silhouette. A punch-in section zooms the band
    out by up to 10 px in its first 0.4 s, which a pixel just
    outside the resting band edge can see. The frame hash is
    stable at one instant and moves when the caption word does.
    """
    import numpy as np

    from film_pipeline import (SPLIT_TALKING_HEAD_THEME,
                               draw_split_talking_head_frame,
                               split_talking_head_frame_hash,
                               split_talking_head_plan)

    plan = split_talking_head_plan(
        _stage_story_words(), _split_talking_head_sections(),
        speaker_name="Living Pen")
    assert plan["ok"], plan["errors"]
    theme = SPLIT_TALKING_HEAD_THEME
    frame = np.asarray(draw_split_talking_head_frame(plan, 1.0))
    assert frame.shape == (960, 540, 3)
    # Slot background above the card.
    assert tuple(frame[30, 270]) == tuple(theme["slot"])
    # The section card is white.
    assert tuple(frame[100, 270]) == tuple(theme["card"])
    # The accent split line at y=936 scaled to 540x960.
    assert tuple(frame[469, 270]) == tuple(theme["accent"])
    # The face silhouette is paper, inside the band.
    assert tuple(frame[700, 270]) == tuple(theme["paper"])
    # Plain band fill away from the silhouette and the chip.
    assert tuple(frame[900, 100]) == tuple(theme["band"])
    # Deterministic at one instant; the caption word moves it.
    assert split_talking_head_frame_hash(plan, 1.0) \
        == split_talking_head_frame_hash(plan, 1.0)
    assert split_talking_head_frame_hash(plan, 1.0) \
        != split_talking_head_frame_hash(plan, 1.3)
    # Punch-in: a pixel just outside the resting band edge is
    # band fill while the zoom is on, slot fill once it is off.
    zoom = np.asarray(draw_split_talking_head_frame(plan, 3.45))
    assert tuple(zoom[700, 4]) == tuple(theme["band"])
    rest = np.asarray(draw_split_talking_head_frame(plan, 4.0))
    assert tuple(rest[700, 4]) == tuple(theme["slot"])


def test_split_talking_head_render_end_to_end():
    """A split talking head renders to a verified MP4.

    Two sections over the 4.3 s demo transcript: the report
    carries the section and cue counts and the determinism
    proof, the file verifies as a delivery, a re-render lands
    on identical bytes, and a plan edited after planning is
    refused instead of rendered.
    """
    import copy
    import os
    import tempfile

    from film_pipeline import (render_split_talking_head_reel,
                               split_talking_head_plan,
                               verify_delivery)

    plan = split_talking_head_plan(
        _stage_story_words(), _split_talking_head_sections(),
        speaker_name="Living Pen")
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "split")
        rep = render_split_talking_head_reel(plan, out_dir,
                                             overwrite=True)
        assert rep["ok"]
        assert rep["frames"] == 103
        assert rep["section_count"] == 2
        assert rep["cue_count"] == 5
        assert rep["deterministic"] is True
        assert len(rep["sha256"]) == 64
        assert os.path.getsize(rep["out_mp4"]) > 1000
        check = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 4.3, "width": 540, "height": 960,
             "fps": 24, "expect_audio": False})
        assert check["ok"], check
        again = render_split_talking_head_reel(plan, out_dir,
                                               overwrite=True)
        assert again["sha256"] == rep["sha256"]
        tampered = copy.deepcopy(plan)
        tampered["sections"][0]["name"] = "Edited after planning."
        try:
            render_split_talking_head_reel(tampered, out_dir,
                                           overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
        else:
            raise AssertionError("tampered split rendered")


def _story_short_words(n=220, duration=60.0):
    """220 distinct word tokens over 60 s (~3.67 words/s)."""
    step = duration / n
    words = []
    for i in range(n):
        words.append({"w": "w%03d" % i, "s": round(i * step, 3),
                      "e": round((i + 1) * step, 3)})
    words[-1]["e"] = round(duration, 3)
    return words


def _story_short_beats(words):
    """Ten beats tiling the narration, anchors inside each beat.

    Chunk weights follow the 220-word reference split
    (22-word beats, 30-word explanation, 18-word tail beats)
    and scale to any word count.
    """
    total = len(words)
    weights = [22, 22, 22, 22, 22, 22, 22, 30, 18, 18]
    bounds = [0]
    acc = 0
    for wgt in weights:
        acc += wgt
        bounds.append(round(total * acc / sum(weights)))
    bounds[-1] = total
    kinds = ["hook", "setting", "action", "action", "action",
             "snap", "deadpan", "explanation", "consequence",
             "callback"]
    frames_before = [3, 0, 1, 2, 0, 3, 1, 0, 2, 1]
    texts = ["A pen drew a bridge nobody could cross.",
             "In a small painted town beside a slow river.",
             "Every morning the pen added one more plank.",
             "Birds landed on the rails and sang to the river.",
             "Then a little wind came and tickled the ropes.",
             "The planks danced, the ropes sang, down it went.",
             "Luckily the river caught every plank.\n"
             "Unluckily the fish now charge a toll.",
             "A bridge falls when every step lands on the beat.",
             "So soldiers break step, and the pen draws each "
             "footstep on its own beat.",
             "And the fish still collect their toll, one crumb."]
    beats = []
    for i, (kind, before, text) in enumerate(
            zip(kinds, frames_before, texts)):
        start_i, end_i = bounds[i], bounds[i + 1]
        anchor_i = start_i + max(1, (end_i - start_i) // 4)
        beats.append({
            "kind": kind, "text": text,
            "start": words[start_i]["s"],
            "end": words[end_i - 1]["e"],
            "anchor": words[anchor_i]["w"],
            "reaction_frames_before": before})
    return beats


def _story_short_shots(duration=60.0):
    """Four shots tiling the short: glide, hold, glide, hold."""
    return [
        {"name": "Establish", "start": 0.0, "end": 15.0,
         "kind": "glide", "glide_frames": 24,
         "creep_pct_per_frame": 0.25, "roll_deg": 0,
         "kick": False, "dof": 0, "foreground": True,
         "character_x": 0.5},
        {"name": "Hook hold", "start": 15.0, "end": 30.0,
         "kind": "hold", "creep_pct_per_frame": 0.35,
         "roll_deg": 4.0, "kick": False, "dof": 12,
         "foreground": False, "character_x": 0.4},
        {"name": "Snap", "start": 30.0, "end": 45.0,
         "kind": "glide", "glide_frames": 30,
         "creep_pct_per_frame": 0.2, "roll_deg": -5.0,
         "kick": True, "dof": 0, "foreground": True,
         "character_x": 0.6},
        {"name": "Callback", "start": 45.0, "end": 60.0,
         "kind": "hold", "creep_pct_per_frame": 0.6,
         "punch": True, "roll_deg": 0, "kick": False,
         "dof": 0, "foreground": False, "character_x": 0.5},
    ]


def _story_short_inputs():
    import copy

    words = _story_short_words()
    return ("The Pen Draws a Bridge", _story_short_beats(words),
            words, _story_short_shots())


def test_story_short_plan_beat_formula_and_camera():
    """A story short plans the beat formula and camera rules.

    Ten beats in the hook/setting/action/snap/deadpan/
    explanation/consequence/callback order over a 60 s
    narration at ~3.67 words/s, reactions 0-3 frames before
    their words, glides 18-40 frames, holds creeping, rolls
    4-5 degrees, a 7-frame kick and a punch creep of 0.6.
    The fingerprint recomputes from the same inputs.
    """
    import copy

    from film_pipeline import story_short_plan

    title, beats, words, shots = _story_short_inputs()
    plan = story_short_plan(title, beats, words, shots)
    assert plan["ok"], plan["errors"]
    assert plan["beat_count"] == 10
    assert plan["shot_count"] == 4
    assert [b["kind"] for b in plan["beats"]] == [
        "hook", "setting", "action", "action", "action", "snap",
        "deadpan", "explanation", "consequence", "callback"]
    assert 3.0 <= plan["pace_words_per_s"] <= 4.4
    assert plan["duration"] == 60.0
    assert plan["beats"][0]["reaction_at"] == round(
        plan["beats"][0]["anchor_start"] - 3 / 24, 3)
    again = story_short_plan(title, copy.deepcopy(beats),
                             copy.deepcopy(words),
                             copy.deepcopy(shots))
    assert again["fingerprint"] == plan["fingerprint"]


def test_story_short_plan_refuses_broken_formula():
    """Each broken beat/camera rule is refused with its name."""
    import copy

    from film_pipeline import story_short_plan

    def _refused(mutator, needle):
        title, beats, words, shots = _story_short_inputs()
        mutator(beats, words, shots)
        plan = story_short_plan(title, beats, words, shots)
        assert not plan["ok"], plan
        assert needle in "; ".join(plan["errors"]), plan["errors"]

    _refused(lambda b, w, s: b.__setitem__(
        5, dict(b[5], kind="explanation")), "order")
    _refused(lambda b, w, s: b.pop(3), "3..4 action")
    _refused(lambda b, w, s: b[6].__setitem__(
        "text", "Only one line here."), "two lines")
    _refused(lambda b, w, s: b[0].__setitem__(
        "reaction_frames_before", 4), "0..3")
    _refused(lambda b, w, s: s[1].__setitem__(
        "creep_pct_per_frame", 0), "creep")
    _refused(lambda b, w, s: s[0].__setitem__(
        "glide_frames", 41), "18..40")
    _refused(lambda b, w, s: s[1].__setitem__(
        "roll_deg", 6), "4..5")
    _refused(lambda b, w, s: s[1].__setitem__(
        "start", 16.0), "previous shot ends")
    # Pace: 150 words over the same 60 s is 2.5 words/s.
    title, beats, words, shots = _story_short_inputs()
    slow_words = _story_short_words(n=150, duration=60.0)
    slow_beats = _story_short_beats(slow_words)
    plan = story_short_plan(title, slow_beats, slow_words, shots)
    assert not plan["ok"], plan
    assert "pace" in "; ".join(plan["errors"]), plan["errors"]
    # Duration: 146 words over 40 s is under 55 s.
    short_words = _story_short_words(n=146, duration=40.0)
    short_beats = _story_short_beats(short_words)
    short_shots = copy.deepcopy(shots)
    for shot in short_shots:
        shot["end"] = round(shot["end"] * 40.0 / 60.0, 3)
        shot["start"] = round(shot["start"] * 40.0 / 60.0, 3)
    plan = story_short_plan(title, short_beats, short_words,
                            short_shots)
    assert not plan["ok"], plan
    assert "55..70" in "; ".join(plan["errors"]), plan["errors"]


def test_story_short_frame_deterministic_and_moving():
    """Story-short frames are deterministic, moving, lit."""
    import numpy as np

    from film_pipeline import (draw_story_short_frame,
                               story_short_frame_hash,
                               story_short_plan)

    title, beats, words, shots = _story_short_inputs()
    plan = story_short_plan(title, beats, words, shots)
    assert plan["ok"], plan["errors"]
    assert story_short_frame_hash(plan, 1.0) \
        == story_short_frame_hash(plan, 1.0)
    frame = draw_story_short_frame(plan, 1.0)
    assert frame.shape == (960, 540, 3)
    assert frame.dtype == np.uint8
    later = draw_story_short_frame(plan, 3.0)
    assert not np.array_equal(frame, later)
    golden = story_short_plan(title, beats, words, shots,
                              light="golden")
    assert golden["ok"], golden["errors"]
    assert not np.array_equal(
        frame, draw_story_short_frame(golden, 1.0))


def test_story_short_render_window_end_to_end():
    """A story-short window renders to a verified MP4.

    The 0-6 s hook window (144 frames) verifies as a
    delivery, a re-render lands on identical bytes, a plan
    edited after planning is refused, and a window past the
    narration end is refused.
    """
    import copy
    import os
    import tempfile

    from film_pipeline import (render_story_short_reel,
                               story_short_plan, verify_delivery)

    title, beats, words, shots = _story_short_inputs()
    plan = story_short_plan(title, beats, words, shots)
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "story_short")
        rep = render_story_short_reel(plan, out_dir, t0=0.0,
                                      t1=6.0, overwrite=True)
        assert rep["ok"]
        assert rep["frames"] == 144
        assert rep["duration"] == 6.0
        assert rep["full_duration"] == 60.0
        assert rep["beat_count"] == 10
        assert rep["shot_count"] == 4
        assert rep["deterministic"] is True
        assert len(rep["sha256"]) == 64
        assert os.path.getsize(rep["out_mp4"]) > 1000
        check = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 6.0, "width": 540, "height": 960,
             "fps": 24, "expect_audio": False})
        assert check["ok"], check
        again = render_story_short_reel(plan, out_dir, t0=0.0,
                                        t1=6.0, overwrite=True)
        assert again["sha256"] == rep["sha256"]
        tampered = copy.deepcopy(plan)
        tampered["beats"][0]["text"] = "Edited after planning."
        try:
            render_story_short_reel(tampered, out_dir, t0=0.0,
                                    t1=6.0, overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
        else:
            raise AssertionError("tampered story short rendered")
        try:
            render_story_short_reel(plan, out_dir, t0=0.0,
                                    t1=61.0, overwrite=True)
        except ValueError as exc:
            assert "t0 < t1 <=" in str(exc) or "window" in str(exc)
        else:
            raise AssertionError("over-long window rendered")


def _green_screen_captions_words():
    """14 words over 4.5 s: sentence, comma, pause, glue traps.

    The traps: "on" would fill a 3-word chunk as a glue word
    (chunk 3 stops at two words instead), the 0.4 s pause after
    "bridge." breaks the caption and adds the 0.25 s hold, and
    "laughed." is left a lone word because the caption before
    it is already full.
    """
    rows = [
        ("The", 0.0, 0.3), ("pen", 0.35, 0.6), ("drew", 0.65, 0.95),
        ("a", 1.0, 1.15), ("bridge.", 1.2, 1.6),
        ("Birds", 2.0, 2.3), ("sang", 2.35, 2.6), ("on", 2.65, 2.8),
        ("the", 2.85, 3.0), ("rails,", 3.05, 3.4),
        ("and", 3.45, 3.6), ("the", 3.65, 3.8), ("river", 3.85, 4.1),
        ("laughed.", 4.15, 4.5)]
    return [{"w": w, "s": s, "e": e} for w, s, e in rows]


def test_green_screen_captions_plan_chunks_and_safe_zone():
    """Green-screen captions chunk, time and measure correctly.

    Six captions over 4.75 s: no caption crosses a sentence,
    a comma or the 0.4 s pause, none ends on a glue word, the
    pause adds the 0.25 s hold, the lone "LAUGHED." is recorded,
    key words are named, every caption's ink sits inside the
    Shorts safe zone, and the fingerprint recomputes.
    """
    import copy

    from film_pipeline import green_screen_captions_plan

    words = _green_screen_captions_words()
    plan = green_screen_captions_plan(words,
                                      key_words=["bridge", "river"])
    assert plan["ok"], plan["errors"]
    assert [c["text"] for c in plan["captions"]] == [
        "THE PEN DREW", "A BRIDGE.", "BIRDS SANG",
        "ON THE RAILS,", "AND THE RIVER", "LAUGHED."]
    assert plan["caption_count"] == 6
    assert plan["duration"] == 4.75
    assert plan["lone_word_captions"] == [5]
    assert plan["captions"][0]["start"] == 0.0
    assert plan["captions"][0]["end"] == 1.0
    assert plan["captions"][1]["end"] == 1.85
    assert plan["captions"][1]["key_words"] == ["BRIDGE."]
    assert plan["captions"][4]["key_words"] == ["RIVER"]
    assert plan["green"] == "#00FF00"
    for caption in plan["captions"]:
        assert caption["top_px"] >= 0.08 * 960
        assert caption["bottom_px"] <= 0.75 * 960
        assert caption["left_px"] >= 0
        assert caption["right_px"] <= 0.84 * 540
        assert len(caption["words"]) <= 3
    again = green_screen_captions_plan(copy.deepcopy(words),
                                       key_words=["bridge", "river"])
    assert again["fingerprint"] == plan["fingerprint"]
    assert again["captions"] == plan["captions"]
    # A kept phrase is never split, even across the word cap.
    words2 = [{"w": w, "s": round(i * 0.3, 3),
               "e": round(i * 0.3 + 0.25, 3)}
              for i, w in enumerate(
                  ["We", "saw", "Mona", "Lisa", "smile."])]
    kept = green_screen_captions_plan(words2,
                                      keep_phrases=["Mona Lisa"])
    assert kept["ok"], kept["errors"]
    assert [c["text"] for c in kept["captions"]] == [
        "WE SAW", "MONA LISA SMILE."]


def test_green_screen_captions_plan_refuses_broken_rules():
    """Each broken caption rule is refused with its name."""
    import copy

    from film_pipeline import green_screen_captions_plan

    def _refused(mutator, needle, words=None):
        if words is None:
            words = _green_screen_captions_words()
        plan = green_screen_captions_plan(copy.deepcopy(words),
                                          **mutator)
        assert not plan["ok"], plan
        assert needle in "; ".join(plan["errors"]), plan["errors"]

    _refused({"y": 0.9}, "y must be")
    _refused({"max_words": 4}, "max_words")
    _refused({"gap": 0.05}, "gap must be")
    _refused({"keep_phrases": ["Mona Lisa Van Gogh Smile"]},
             "at most 4")
    _refused({"keep_phrases": ["Zebra"]}, "does not occur")
    _refused({}, "non-empty list",
             words=[])
    _refused({}, "wider than max_width",
             words=[{"w": "x" * 60, "s": 0.0, "e": 1.0}])


def test_green_screen_captions_frame_deterministic_and_green():
    """Caption frames are deterministic, green, and keyed.

    The caption frame is ~99 % pure green with white ink, the
    key word draws in yellow, the gap between captions is a
    pure green frame, and the 5-frame pop makes the entry
    frame differ from the settled one.
    """
    import numpy as np

    from film_pipeline import (
        draw_green_screen_captions_frame,
        green_screen_captions_frame_hash,
        green_screen_captions_plan)

    plan = green_screen_captions_plan(
        _green_screen_captions_words(), key_words=["bridge"])
    assert plan["ok"], plan["errors"]
    assert green_screen_captions_frame_hash(plan, 0.5) \
        == green_screen_captions_frame_hash(plan, 0.5)
    frame = draw_green_screen_captions_frame(plan, 0.5)
    assert frame.shape == (960, 540, 3)
    assert frame.dtype == np.uint8
    green = np.all(frame == (0, 255, 0), axis=2)
    assert green.mean() > 0.95
    white = np.all(frame == (255, 255, 255), axis=2)
    assert white.any()
    gap = draw_green_screen_captions_frame(plan, 1.95)
    assert np.all(gap == (0, 255, 0))
    keyed = draw_green_screen_captions_frame(plan, 1.3)
    yellow = np.all(keyed == (255, 210, 31), axis=2)
    assert yellow.any()
    early = draw_green_screen_captions_frame(plan, 0.01)
    assert not np.array_equal(early, frame)


def test_green_screen_captions_render_window_end_to_end():
    """A green-screen caption window renders to a verified MP4.

    The full 4.75 s clip (114 frames) verifies as a delivery,
    a re-render lands on identical bytes, the captions.json
    next to it lists every caption's text and in/out seconds,
    a plan edited after planning is refused, and a window past
    the narration end is refused.
    """
    import copy
    import json
    import os
    import tempfile

    from film_pipeline import (green_screen_captions_plan,
                               render_green_screen_captions_reel,
                               verify_delivery)

    plan = green_screen_captions_plan(
        _green_screen_captions_words(), key_words=["bridge"])
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "green_screen_captions")
        rep = render_green_screen_captions_reel(
            plan, out_dir, t0=0.0, t1=4.75, overwrite=True)
        assert rep["ok"]
        assert rep["frames"] == 114
        assert rep["duration"] == 4.75
        assert rep["full_duration"] == 4.75
        assert rep["caption_count"] == 6
        assert rep["deterministic"] is True
        assert len(rep["sha256"]) == 64
        assert os.path.getsize(rep["out_mp4"]) > 1000
        check = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 4.75, "width": 540, "height": 960,
             "fps": 24, "expect_audio": False})
        assert check["ok"], check
        with open(rep["captions_json"], encoding="utf-8") as fh:
            caps = json.load(fh)
        assert [c["text"] for c in caps["captions"]] == [
            "THE PEN DREW", "A BRIDGE.", "BIRDS SANG",
            "ON THE RAILS,", "AND THE RIVER", "LAUGHED."]
        assert caps["captions"][0]["start"] == 0.0
        assert caps["captions"][0]["end"] == 1.0
        assert caps["captions"][1]["end"] == 1.85
        again = render_green_screen_captions_reel(
            plan, out_dir, t0=0.0, t1=4.75, overwrite=True)
        assert again["sha256"] == rep["sha256"]
        tampered = copy.deepcopy(plan)
        tampered["captions"][0]["text"] = "Edited after planning."
        try:
            render_green_screen_captions_reel(
                tampered, out_dir, t0=0.0, t1=4.75,
                overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
        else:
            raise AssertionError("tampered captions rendered")
        try:
            render_green_screen_captions_reel(
                plan, out_dir, t0=0.0, t1=5.0, overwrite=True)
        except ValueError as exc:
            assert "t0 < t1 <=" in str(exc) or "window" in str(exc)
        else:
            raise AssertionError("over-long window rendered")


def _probe_sine_wav(path, seconds, rate=44100, channels=1,
                    freq=440.0):
    """Write a deterministic sine tone WAV (stdlib only)."""
    import math
    import struct
    import wave

    frames = int(round(seconds * rate))
    with wave.open(path, "wb") as fh:
        fh.setnchannels(channels)
        fh.setsampwidth(2)
        fh.setframerate(rate)
        for i in range(frames):
            sample = int(12000 * math.sin(
                2.0 * math.pi * freq * i / rate))
            fh.writeframes(struct.pack(
                "<" + "h" * channels, *([sample] * channels)))


def test_probe_media_measures_a_real_wav():
    import tempfile

    from film_pipeline import probe_media
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "tone.wav")
        _probe_sine_wav(wav, 3.5)
        probe = probe_media(wav)
        assert probe["ok"] and probe["path"] == wav
        assert probe["has_audio"] is True
        assert probe["has_video"] is False
        assert abs(probe["duration_s"] - 3.5) < 0.02, probe
        assert abs((probe["audio_duration_s"] or 0) - 3.5) < 0.02
        assert probe["audio_codec"] == "pcm_s16le"
        assert probe["sample_rate_hz"] == 44100
        assert probe["channels"] == 1
        assert len(probe["fingerprint"]) == 64
        # Same file probed twice fingerprints identically.
        assert probe_media(wav)["fingerprint"] \
            == probe["fingerprint"]


def test_probe_media_measures_a_rendered_workprint():
    import tempfile

    from film_pipeline import (probe_media, probe_media_matches,
                               render_workprint)
    arc = _workprint_arc()
    doubt = _workprint_doubt(arc)
    with tempfile.TemporaryDirectory() as tmp:
        rep = render_workprint(arc, doubt, _workprint_draw,
                               os.path.join(tmp, "workprint"),
                               fps=24)
        probe = probe_media(rep["out_mp4"])
        assert probe["has_video"] is True
        assert probe["has_audio"] is False
        assert probe["width"] == 270 and probe["height"] == 480
        assert abs(probe["fps"] - 24) < 0.5
        assert probe["video_codec"] == "h264"
        assert abs(probe["duration_s"] - 3.0) < 0.02, probe
        assert "color_space" in probe
        match = probe_media_matches(probe, {
            "duration_s": 3.0, "width": 270, "height": 480,
            "fps": 24, "has_audio": False})
        assert match["ok"], match


def test_probe_media_refuses_missing_and_non_media():
    import tempfile

    from film_pipeline import probe_media
    try:
        probe_media("")
    except ValueError:
        pass
    else:
        raise AssertionError("empty media path probed")
    try:
        probe_media("/tmp/definitely-not-here-12345.wav")
    except ValueError as exc:
        assert "not found" in str(exc)
    else:
        raise AssertionError("missing media probed")
    with tempfile.TemporaryDirectory() as tmp:
        text = os.path.join(tmp, "notes.txt")
        with open(text, "w", encoding="utf-8") as fh:
            fh.write("not media at all\n")
        try:
            probe_media(text)
        except RuntimeError:
            pass
        else:
            raise AssertionError("text file probed as media")


def test_probe_media_matches_names_every_mismatch():
    import tempfile

    from film_pipeline import probe_media, probe_media_matches
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "tone.wav")
        _probe_sine_wav(wav, 3.5)
        probe = probe_media(wav)
        bad = probe_media_matches(probe, {
            "duration_s": 9.9, "sample_rate_hz": 48000,
            "channels": 2, "has_audio": False})
        assert not bad["ok"]
        joined = "; ".join(bad["mismatches"])
        for key in ("duration_s", "sample_rate_hz", "channels",
                    "has_audio"):
            assert key in joined, joined
        assert bad["checked"] == ["duration_s", "sample_rate_hz",
                                  "channels", "has_audio"]
        # A tampered probe is refused by its fingerprint.
        tampered = dict(probe)
        tampered["duration_s"] = 9.9
        refused = probe_media_matches(tampered, {"duration_s": 9.9})
        assert not refused["ok"]
        assert "fingerprint mismatch" in "; ".join(
            refused["mismatches"])


def test_render_workprint_probes_audio_first():
    import tempfile

    from film_pipeline import (probe_media, render_workprint,
                               verify_delivery)
    arc = _workprint_arc()
    doubt = _workprint_doubt(arc)
    with tempfile.TemporaryDirectory() as tmp:
        short = os.path.join(tmp, "short.wav")
        _probe_sine_wav(short, 0.5)
        try:
            render_workprint(arc, doubt, _workprint_draw,
                             os.path.join(tmp, "blocked-short"),
                             fps=24, audio_path=short)
        except ValueError as exc:
            assert "shorter" in str(exc), exc
        else:
            raise AssertionError("short audio muxed silently")
        # A video-only file as the audio track is refused.
        silent = render_workprint(arc, doubt, _workprint_draw,
                                  os.path.join(tmp, "silent"),
                                  fps=24)
        try:
            render_workprint(arc, doubt, _workprint_draw,
                             os.path.join(tmp, "blocked-noaudio"),
                             fps=24, audio_path=silent["out_mp4"])
        except ValueError as exc:
            assert "no audio stream" in str(exc), exc
        else:
            raise AssertionError("video-only file muxed as audio")
        # The output path must never be the probed input itself.
        out_dir = os.path.join(tmp, "self")
        os.makedirs(out_dir, exist_ok=True)
        self_path = os.path.join(out_dir, "workprint.mp4")
        _probe_sine_wav(self_path, 3.5)
        try:
            render_workprint(arc, doubt, _workprint_draw,
                             out_dir, fps=24,
                             audio_path=self_path)
        except ValueError as exc:
            assert "must not be the workprint output" in str(exc), exc
        else:
            raise AssertionError("output overwrote its own input")
        # A track longer than the picture muxes, and the report
        # carries the measured probe.
        tone = os.path.join(tmp, "tone.wav")
        _probe_sine_wav(tone, 3.5)
        rep = render_workprint(arc, doubt, _workprint_draw,
                               os.path.join(tmp, "with-audio"),
                               fps=24, audio_path=tone)
        assert rep["audio_present"] is True
        assert rep["audio_probe"]["duration_s"] is not None
        assert abs(rep["audio_probe"]["duration_s"] - 3.5) < 0.02
        assert rep["audio_probe"]["sample_rate_hz"] == 44100
        assert rep["audio_probe"]["channels"] == 1
        assert rep["audio_probe"]["fingerprint"] \
            == probe_media(tone)["fingerprint"]
        check = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 3.0, "width": 270, "height": 480,
             "fps": 24, "expect_audio": True})
        assert check["ok"], check
        assert check["audio_heard"] is True


def _reads_sheet_shots():
    return [
        {"shot_id": "hook", "duration": 2.0,
         "reads": [{"label": "the pen", "t0": 0.1, "t1": 0.95},
                   {"label": "draws a bridge", "t0": 1.05,
                    "t1": 1.95}]},
        {"shot_id": "body", "duration": 3.0,
         "reads": [{"label": "birds sing", "t0": 0.1, "t1": 0.95},
                   {"label": "river laughs", "t0": 1.05,
                    "t1": 1.95},
                   {"label": "bridge holds", "t0": 2.05,
                    "t1": 2.95}]},
    ]


def test_reads_sheet_plan_budgets_and_fingerprint():
    """A reads sheet budgets frames per read and fingerprints.

    Two shots, five reads: every read is 0.85 s, so 20 frames
    at 24 fps -- above the 12-frame minimum and the 18-frame
    comfortable line, so nothing is tight and no stretch is
    dead. The plan carries film-global start/end frames per
    read, and the same input fingerprints identically twice.
    """
    from film_pipeline import reads_sheet_plan

    plan = reads_sheet_plan(_reads_sheet_shots())
    assert plan["ok"], plan["errors"]
    assert plan["total_duration"] == 5.0
    assert plan["total_frames"] == 120
    assert plan["read_count"] == 5
    assert plan["tight_reads"] == []
    assert plan["dead_gaps"] == []
    first = plan["shots"][0]["reads"][0]
    assert first["label"] == "the pen"
    assert first["frames"] == 20
    assert first["tight"] is False
    assert first["start_frame"] == 2
    assert first["end_frame"] == 23
    assert plan["shots"][1]["start"] == 2.0
    assert plan["shots"][1]["end"] == 5.0
    again = reads_sheet_plan(_reads_sheet_shots())
    assert again["fingerprint"] == plan["fingerprint"]
    assert again["shots"] == plan["shots"]


def test_reads_sheet_plan_refuses_broken_rules():
    """The reads sheet refuses overlapping, short and stray reads.

    Two important reads may not overlap; an important read
    under 12 frames and a minor read under 6 frames are
    refused; a read past its shot, reads out of order, a
    repeated shot id and an empty label are refused too. A
    14-frame important read is kept but flagged tight, and a
    2.5 s stretch with no read is flagged as a dead gap.
    """
    from film_pipeline import reads_sheet_plan

    def _refused(shots, *needles):
        plan = reads_sheet_plan(shots)
        assert plan["ok"] is False, plan
        joined = "; ".join(plan["errors"])
        for needle in needles:
            assert needle in joined, joined

    _refused([{"shot_id": "s", "duration": 2.0,
               "reads": [{"label": "a", "t0": 0.1, "t1": 1.0},
                         {"label": "b", "t0": 0.9, "t1": 1.9}]}],
             "overlap")
    _refused([{"shot_id": "s", "duration": 2.0,
               "reads": [{"label": "a", "t0": 0.1, "t1": 0.5}]}],
             "12", "frames")
    _refused([{"shot_id": "s", "duration": 2.0,
               "reads": [{"label": "a", "t0": 0.1, "t1": 0.3,
                          "important": False}]}],
             "6", "frames")
    _refused([{"shot_id": "s", "duration": 2.0,
               "reads": [{"label": "a", "t0": 0.1, "t1": 2.5}]}],
             "t1")
    _refused([{"shot_id": "s", "duration": 2.0,
               "reads": [{"label": "b", "t0": 1.0, "t1": 1.9},
                         {"label": "a", "t0": 0.1, "t1": 0.9}]}],
             "time order")
    _refused([{"shot_id": "s", "duration": 1.0, "reads": []},
              {"shot_id": "s", "duration": 1.0, "reads": []}],
             "duplicate")
    _refused([{"shot_id": "s", "duration": 2.0,
               "reads": [{"label": "  ", "t0": 0.1, "t1": 1.0}]}],
             "label")
    tight = reads_sheet_plan(
        [{"shot_id": "s", "duration": 2.0,
          "reads": [{"label": "a", "t0": 0.1, "t1": 0.7},
                    {"label": "b", "t0": 0.8, "t1": 1.9}]}])
    assert tight["ok"], tight["errors"]
    assert tight["tight_reads"] == [
        {"shot_id": "s", "label": "a", "frames": 14}]
    assert tight["shots"][0]["reads"][0]["tight"] is True
    dead = reads_sheet_plan(
        [{"shot_id": "s", "duration": 3.0,
          "reads": [{"label": "a", "t0": 0.1, "t1": 0.7}]}])
    assert dead["ok"], dead["errors"]
    assert dead["dead_gaps"] == [
        {"shot_id": "s", "from": 0.7, "to": 3.0, "seconds": 2.3}]


def test_reads_sheet_frame_deterministic_and_playhead():
    """A reads-sheet frame is deterministic and moves with t.

    The same time hashes identically twice; a frame inside a
    read and a frame in the gap between reads hash
    differently -- the playhead moves and the live read lights
    up -- and the frame is a 540x960 uint8 image.
    """
    import numpy as np

    from film_pipeline import (draw_reads_sheet_frame,
                               reads_sheet_frame_hash,
                               reads_sheet_plan)

    plan = reads_sheet_plan(_reads_sheet_shots())
    assert plan["ok"], plan["errors"]
    frame = draw_reads_sheet_frame(plan, 0.5)
    assert frame.shape == (960, 540, 3)
    assert frame.dtype == np.uint8
    assert reads_sheet_frame_hash(plan, 0.5) \
        == reads_sheet_frame_hash(plan, 0.5)
    assert reads_sheet_frame_hash(plan, 0.5) \
        != reads_sheet_frame_hash(plan, 1.0)


def test_reads_sheet_render_window_end_to_end():
    """A reads-sheet window renders to a verified MP4 + JSON.

    A 2 s window (48 frames) renders, verifies as a delivery,
    re-renders on identical bytes, writes a reads_sheet.json
    whose fingerprint matches the plan, refuses a plan edited
    after planning, and refuses a window past the sheet end.
    """
    import copy
    import json
    import os
    import tempfile

    from film_pipeline import (reads_sheet_plan,
                               render_reads_sheet_reel,
                               verify_delivery)

    plan = reads_sheet_plan(_reads_sheet_shots())
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "reads_sheet")
        rep = render_reads_sheet_reel(
            plan, out_dir, t0=0.0, t1=2.0, overwrite=True)
        assert rep["ok"]
        assert rep["frames"] == 48
        assert rep["duration"] == 2.0
        assert rep["full_duration"] == 5.0
        assert rep["read_count"] == 5
        assert rep["deterministic"] is True
        assert len(rep["sha256"]) == 64
        assert os.path.getsize(rep["out_mp4"]) > 1000
        check = verify_delivery(
            rep["out_mp4"],
            {"duration_s": 2.0, "width": 540, "height": 960,
             "fps": 24, "expect_audio": False})
        assert check["ok"], check
        with open(rep["reads_sheet_json"], encoding="utf-8") as fh:
            sheet = json.load(fh)
        assert sheet["fingerprint"] == plan["fingerprint"]
        assert [r["label"] for r in sheet["shots"][0]["reads"]] == [
            "the pen", "draws a bridge"]
        again = render_reads_sheet_reel(
            plan, out_dir, t0=0.0, t1=2.0, overwrite=True)
        assert again["sha256"] == rep["sha256"]
        tampered = copy.deepcopy(plan)
        tampered["shots"][0]["reads"][0]["label"] = "Edited."
        try:
            render_reads_sheet_reel(
                tampered, out_dir, t0=0.0, t1=2.0, overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
        else:
            raise AssertionError("tampered sheet rendered")
        try:
            render_reads_sheet_reel(
                plan, out_dir, t0=0.0, t1=6.0, overwrite=True)
        except ValueError as exc:
            assert "window" in str(exc)
        else:
            raise AssertionError("over-long window rendered")

def test_review_sheet_plan_samples_and_geometry():
    """A review-sheet plan samples a real render at fixed steps.

    A 2 s reads-sheet window plans at 0.5 s steps to
    [0, 0.5, 1.0, 1.5] plus the end frame (2.0 - 1/24 s): the
    tail after the last fixed step is a full step, so the end
    sample is appended -- laid out 3 columns x 2 rows at
    180x320 cells, with a stable fingerprint across two plans
    of the same video.
    """
    import os
    import tempfile

    from film_pipeline import (reads_sheet_plan,
                               render_reads_sheet_reel,
                               review_sheet_plan)

    plan = reads_sheet_plan(_reads_sheet_shots())
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        rep = render_reads_sheet_reel(
            plan, os.path.join(tmp, "reel"),
            t0=0.0, t1=2.0, overwrite=True)
        sheet = review_sheet_plan(
            rep["out_mp4"], step_s=0.5, columns=3)
        assert sheet["ok"], sheet["errors"]
        assert sheet["sample_times"] == [0.0, 0.5, 1.0, 1.5,
                                         1.958333]
        assert sheet["end_sample"] is True
        assert sheet["sample_count"] == 5
        assert sheet["columns"] == 3 and sheet["rows"] == 2
        assert (sheet["thumb_w"], sheet["thumb_h"]) == (180, 320)
        assert (sheet["sheet_w"], sheet["sheet_h"]) == (580, 762)
        assert (sheet["strip_w"], sheet["strip_h"]) == (956, 412)
        assert len(sheet["cells"]) == 5
        assert sheet["cells"][3]["x"] == 12
        assert sheet["cells"][3]["y"] == 12 + 46 + 342 + 8
        assert sheet["cells"][3]["end"] is False
        assert sheet["cells"][4]["end"] is True
        assert len(sheet["video_sha256"]) == 64
        again = review_sheet_plan(
            rep["out_mp4"], step_s=0.5, columns=3)
        assert again["fingerprint"] == sheet["fingerprint"]


def test_review_sheet_plan_appends_end_sample():
    """The last frame is appended when over half a step is unreviewed.

    A 2 s reel at 0.7 s steps leaves a 0.6 s tail -- more than
    half a step -- so the final frame (2.0 - 1/24 s) is appended
    as an end sample, outlined on the sheet.
    """
    import os
    import tempfile

    from film_pipeline import (reads_sheet_plan,
                               render_reads_sheet_reel,
                               review_sheet_plan)

    plan = reads_sheet_plan(_reads_sheet_shots())
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        rep = render_reads_sheet_reel(
            plan, os.path.join(tmp, "reel"),
            t0=0.0, t1=2.0, overwrite=True)
        sheet = review_sheet_plan(
            rep["out_mp4"], step_s=0.7, columns=2)
        assert sheet["ok"], sheet["errors"]
        assert sheet["sample_times"] == [0.0, 0.7, 1.4, 1.958333]
        assert sheet["end_sample"] is True
        assert sheet["cells"][-1]["end"] is True
        assert sheet["rows"] == 2


def test_review_sheet_plan_refusals():
    """A review-sheet plan refuses missing, audio-only and bad inputs."""
    import os
    import tempfile
    import wave

    from film_pipeline import (reads_sheet_plan,
                               render_reads_sheet_reel,
                               review_sheet_plan)

    missing = review_sheet_plan(
        os.path.join(tempfile.gettempdir(), "no-such-reel.mp4"))
    assert missing["ok"] is False
    assert "not found" in "; ".join(missing["errors"])
    plan = reads_sheet_plan(_reads_sheet_shots())
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        # Audio-only: a generated 0.1 s silent wav, no fixture
        # file needed, so the test is self-contained in every
        # copy of the engine.
        audio_path = os.path.join(tmp, "tone.wav")
        with wave.open(audio_path, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(44100)
            wav.writeframes(b"\x00\x00" * 4410)
        audio = review_sheet_plan(audio_path)
        assert audio["ok"] is False
        assert "video stream" in "; ".join(audio["errors"])
        rep = render_reads_sheet_reel(
            plan, os.path.join(tmp, "reel"),
            t0=0.0, t1=2.0, overwrite=True)
        tiny = review_sheet_plan(
            rep["out_mp4"], step_s=0.1, max_samples=5)
        assert tiny["ok"] is False
        assert "max_samples" in "; ".join(tiny["errors"])
        bad_cols = review_sheet_plan(rep["out_mp4"], columns=0)
        assert bad_cols["ok"] is False
        assert "columns" in "; ".join(bad_cols["errors"])
        bad_thumb = review_sheet_plan(
            rep["out_mp4"], thumb_width=10)
        assert bad_thumb["ok"] is False
        assert "thumb_width" in "; ".join(bad_thumb["errors"])
        bad_step = review_sheet_plan(rep["out_mp4"], step_s=0.05)
        assert bad_step["ok"] is False
        assert "step_s" in "; ".join(bad_step["errors"])


def test_render_review_sheet_end_to_end():
    """A review sheet renders to a sheet + strip + manifest, deterministically.

    A 2 s reel reviews to a 580x762 sheet and a 956x412 strip,
    both on paper with real frame pixels inside the cells, a
    manifest whose hashes match the files, byte-identical
    re-renders, and refusals for a tampered plan and for
    overwriting without the flag.
    """
    import copy
    import json
    import os
    import tempfile

    from PIL import Image

    from film_pipeline import (reads_sheet_plan,
                               render_reads_sheet_reel,
                               review_sheet_plan,
                               render_review_sheet)

    plan = reads_sheet_plan(_reads_sheet_shots())
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        rep = render_reads_sheet_reel(
            plan, os.path.join(tmp, "reel"),
            t0=0.0, t1=2.0, overwrite=True)
        sheet_plan = review_sheet_plan(
            rep["out_mp4"], step_s=0.5, columns=3)
        assert sheet_plan["ok"], sheet_plan["errors"]
        out_dir = os.path.join(tmp, "review")
        report = render_review_sheet(
            sheet_plan, out_dir, overwrite=True)
        assert report["ok"]
        assert report["deterministic"] is True
        assert report["sample_count"] == 5
        assert os.path.getsize(report["out_sheet"]) > 1000
        assert os.path.getsize(report["out_strip"]) > 1000
        sheet_img = Image.open(report["out_sheet"])
        assert sheet_img.size == (580, 762)
        strip_img = Image.open(report["out_strip"])
        assert strip_img.size == (956, 412)
        assert sheet_img.getpixel((2, 2)) == (243, 239, 229)
        colours = sheet_img.getcolors(maxcolors=1000000)
        assert colours is not None and len(colours) > 50
        with open(report["review_sheet_json"],
                  encoding="utf-8") as fh:
            manifest = json.load(fh)
        assert manifest["sheet_sha256"] == report["sheet_sha256"]
        assert manifest["strip_sha256"] == report["strip_sha256"]
        assert manifest["sample_times"] == [0.0, 0.5, 1.0, 1.5,
                                            1.958333]
        assert manifest["fingerprint"] \
            == sheet_plan["fingerprint"]
        again = render_review_sheet(
            sheet_plan, out_dir, overwrite=True)
        assert again["sheet_sha256"] == report["sheet_sha256"]
        assert again["strip_sha256"] == report["strip_sha256"]
        tampered = copy.deepcopy(sheet_plan)
        tampered["fingerprint"] = "0" * 64
        try:
            render_review_sheet(tampered, out_dir, overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
        else:
            raise AssertionError("tampered review sheet rendered")
        try:
            render_review_sheet(sheet_plan, out_dir,
                                overwrite=False)
        except ValueError as exc:
            assert "exists" in str(exc)
        else:
            raise AssertionError("overwrite without flag rendered")


def test_watch_plan_intents():
    """A watch plan adapts window, step and resolution to the question.

    On a 5 s reads-sheet reel: "at 0:03" is a moment -- 1.5 s
    either side at high resolution (31 samples at 0.1 s steps,
    thumb 320); "first second" is an opening -- 0..1 s at the
    source fps (11 samples, thumb 240); "summarize" reads the
    whole video at a step sized to the frame budget (51 samples,
    thumb 180); "what text is on screen" reads the whole video
    at high resolution (thumb 320); anything else is balanced.
    The same question plans the same fingerprint twice; a
    different question plans a different one.
    """
    import os
    import tempfile

    from film_pipeline import (reads_sheet_plan,
                               render_reads_sheet_reel,
                               watch_plan)

    plan = reads_sheet_plan(_reads_sheet_shots())
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        rep = render_reads_sheet_reel(
            plan, os.path.join(tmp, "reel"),
            t0=0.0, t1=5.0, overwrite=True)
        video = rep["out_mp4"]
        moment = watch_plan(video, "what is on screen at 0:03?")
        assert moment["ok"], moment["errors"]
        assert moment["intent"] == "moment"
        assert (moment["t0_s"], moment["t1_s"]) == (1.5, 4.5)
        assert moment["step_s"] == 0.1
        assert moment["thumb_width"] == 320
        assert moment["frame_times"][0] == 1.5
        assert moment["frame_times"][-1] == 4.458333
        assert moment["sample_count"] == 31
        assert moment["end_sample"] is True
        opening = watch_plan(
            video, "what happens in the first second?")
        assert opening["ok"], opening["errors"]
        assert opening["intent"] == "opening"
        assert (opening["t0_s"], opening["t1_s"]) == (0.0, 1.0)
        assert opening["sample_count"] == 11
        assert opening["frame_times"][-1] == 0.958333
        assert opening["thumb_width"] == 240
        summary = watch_plan(video, "summarize this video")
        assert summary["ok"], summary["errors"]
        assert summary["intent"] == "summary"
        assert (summary["t0_s"], summary["t1_s"]) == (0.0, 5.0)
        assert summary["step_s"] == 0.1
        assert summary["sample_count"] == 51
        assert summary["frame_times"][-1] == 4.958333
        assert summary["thumb_width"] == 180
        text = watch_plan(video, "what text is on screen?")
        assert text["ok"], text["errors"]
        assert text["intent"] == "text"
        assert text["thumb_width"] == 320
        assert text["sample_count"] == 51
        balanced = watch_plan(video, "show me the middle")
        assert balanced["ok"], balanced["errors"]
        assert balanced["intent"] == "balanced"
        assert balanced["thumb_width"] == 180
        again = watch_plan(video, "summarize this video")
        assert again["fingerprint"] == summary["fingerprint"]
        other = watch_plan(video, "summarize the whole video")
        assert other["fingerprint"] != summary["fingerprint"]


def test_watch_plan_refusals():
    """A watch plan refuses bad questions, times and budgets.

    Missing video, empty question, a timestamp outside the
    video, and a window too long for max_frames at the 5 s
    review step (a 12 s video with max_frames 2 needs at least
    3 frames) are all refused with a named reason; the 5 s
    boundary itself (max_frames 1, step exactly 5 s) is refused
    by the nested review plan, because the end sample would
    push it to 2 frames over max_samples 1.
    """
    import os
    import subprocess
    import tempfile

    from film_pipeline import (reads_sheet_plan,
                               render_reads_sheet_reel,
                               watch_plan)

    missing = watch_plan(
        os.path.join(tempfile.gettempdir(), "no-such-reel.mp4"),
        "summarize this video")
    assert missing["ok"] is False
    assert "not found" in "; ".join(missing["errors"])
    plan = reads_sheet_plan(_reads_sheet_shots())
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        rep = render_reads_sheet_reel(
            plan, os.path.join(tmp, "reel"),
            t0=0.0, t1=5.0, overwrite=True)
        video = rep["out_mp4"]
        empty = watch_plan(video, "   ")
        assert empty["ok"] is False
        assert "question" in "; ".join(empty["errors"])
        outside = watch_plan(video, "what happens at 1:30?")
        assert outside["ok"] is False
        assert "outside" in "; ".join(outside["errors"])
        boundary = watch_plan(video, "summarize this video",
                              max_frames=1)
        assert boundary["ok"] is False
        assert "max_samples" in "; ".join(boundary["errors"])
        long_path = os.path.join(tmp, "long.mp4")
        made = subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi",
             "-i", "color=c=black:s=540x960:r=24:d=12",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", long_path],
            capture_output=True, timeout=60)
        assert made.returncode == 0, made.stderr.decode()
        too_long = watch_plan(long_path, "summarize this video",
                              max_frames=2)
        assert too_long["ok"] is False
        assert "at least 3 frames" in "; ".join(too_long["errors"])
        bad_frames = watch_plan(video, "summarize this video",
                                max_frames=0)
        assert bad_frames["ok"] is False
        assert "max_frames" in "; ".join(bad_frames["errors"])


def test_review_sheet_plan_window():
    """A review-sheet plan can review one window of a video.

    A 2 s reel reviewed over 0.5..1.5 s at 0.5 s steps samples
    [0.5, 1.0] plus the window's last frame (1.5 - 1/24 s);
    with no window the whole video is reviewed from 0.0; a
    window outside the video, or backwards, is refused.
    """
    import os
    import tempfile

    from film_pipeline import (reads_sheet_plan,
                               render_reads_sheet_reel,
                               review_sheet_plan)

    plan = reads_sheet_plan(_reads_sheet_shots())
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        rep = render_reads_sheet_reel(
            plan, os.path.join(tmp, "reel"),
            t0=0.0, t1=2.0, overwrite=True)
        video = rep["out_mp4"]
        window = review_sheet_plan(
            video, step_s=0.5, t0_s=0.5, t1_s=1.5)
        assert window["ok"], window["errors"]
        assert window["sample_times"] == [0.5, 1.0, 1.458333]
        assert window["end_sample"] is True
        assert (window["t0_s"], window["t1_s"]) == (0.5, 1.5)
        whole = review_sheet_plan(video, step_s=0.5)
        assert whole["ok"], whole["errors"]
        assert whole["sample_times"][0] == 0.0
        assert (whole["t0_s"], whole["t1_s"]) == (0.0, 2.0)
        before = review_sheet_plan(video, t0_s=-0.1)
        assert before["ok"] is False
        assert "window" in "; ".join(before["errors"])
        past = review_sheet_plan(video, t1_s=2.5)
        assert past["ok"] is False
        assert "window" in "; ".join(past["errors"])
        backwards = review_sheet_plan(
            video, t0_s=1.5, t1_s=1.0)
        assert backwards["ok"] is False
        assert "window" in "; ".join(backwards["errors"])


def test_watch_plan_render_end_to_end():
    """A watch sheet renders through the review-sheet path.

    The moment watch ("at 0:03") renders its 31-sample window
    to a sheet + strip + manifest whose sample times match the
    watch plan, byte-identically on a re-render; a tampered
    review plan is refused, as is overwriting without the flag.
    """
    import copy
    import json
    import os
    import tempfile

    from PIL import Image

    from film_pipeline import (reads_sheet_plan,
                               render_reads_sheet_reel,
                               render_review_sheet,
                               watch_plan)

    plan = reads_sheet_plan(_reads_sheet_shots())
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        rep = render_reads_sheet_reel(
            plan, os.path.join(tmp, "reel"),
            t0=0.0, t1=5.0, overwrite=True)
        watch = watch_plan(rep["out_mp4"],
                           "what is on screen at 0:03?")
        assert watch["ok"], watch["errors"]
        out_dir = os.path.join(tmp, "watch")
        report = render_review_sheet(
            watch["review_plan"], out_dir, overwrite=True)
        assert report["ok"]
        assert report["deterministic"] is True
        assert report["sample_count"] == 31
        assert report["sample_times"] == watch["frame_times"]
        assert report["sample_times"][0] == 1.5
        sheet_img = Image.open(report["out_sheet"])
        assert sheet_img.size == (report["sheet_w"],
                                  report["sheet_h"])
        assert sheet_img.getpixel((2, 2)) == (243, 239, 229)
        with open(report["review_sheet_json"],
                  encoding="utf-8") as fh:
            manifest = json.load(fh)
        assert manifest["sample_times"] == watch["frame_times"]
        assert manifest["fingerprint"] \
            == watch["review_plan"]["fingerprint"]
        again = render_review_sheet(
            watch["review_plan"], out_dir, overwrite=True)
        assert again["sheet_sha256"] == report["sheet_sha256"]
        assert again["strip_sha256"] == report["strip_sha256"]
        tampered = copy.deepcopy(watch["review_plan"])
        tampered["fingerprint"] = "0" * 64
        try:
            render_review_sheet(tampered, out_dir, overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
        else:
            raise AssertionError("tampered watch sheet rendered")
        try:
            render_review_sheet(watch["review_plan"], out_dir,
                                overwrite=False)
        except ValueError as exc:
            assert "exists" in str(exc)
        else:
            raise AssertionError("overwrite without flag rendered")

def _read_timing_reads():
    return [
        {"label": "the pen wakes", "t0": 0.1, "t1": 1.1,
         "importance": "important"},
        {"label": "a look toward the river", "t0": 1.2, "t1": 1.6,
         "importance": "minor", "kind": "lead"},
        {"label": "a small bird lands", "t0": 1.7, "t1": 2.7,
         "importance": "important", "findability": "small"},
        {"label": "the pen smiles", "t0": 2.8, "t1": 3.6,
         "importance": "important",
         "after": "a small bird lands"},
        {"label": "the bridge holds", "t0": 3.7, "t1": 4.9,
         "importance": "important"},
        {"label": "the pen rests", "t0": 5.0, "t1": 6.9,
         "importance": "minor"},
    ]


def test_read_timing_plan_budgets_and_fingerprint():
    """A read-timing plan scales budgets by findability.

    On a 7 s shot: the small important bird (1.0 s, 24 frames)
    needs 18 frames (12 x 1.5) and is tight against its
    comfortable 27; the look is its lead cue (ends 0.1 s
    before the bird starts); the smile is a reaction that
    starts only after its cause ends. The same reads plan the
    same fingerprint twice; a different duration plans a
    different one; no dead tail (the last read ends 0.1 s
    before the shot).
    """
    from film_pipeline import read_timing_plan

    plan = read_timing_plan(_read_timing_reads(), 7.0)
    assert plan["ok"], plan["errors"]
    assert plan["read_count"] == 6
    bird = [r for r in plan["reads"]
            if r["label"] == "a small bird lands"][0]
    assert bird["required_frames"] == 18
    assert bird["comfortable_frames"] == 27
    assert bird["tight"] is True
    assert plan["tight_reads"] == [
        {"label": "a small bird lands", "frames": 24,
         "comfortable_frames": 27}]
    smile = [r for r in plan["reads"]
             if r["label"] == "the pen smiles"][0]
    assert smile["after"] == "a small bird lands"
    assert plan["dead_tail"] is None
    again = read_timing_plan(_read_timing_reads(), 7.0)
    assert again["fingerprint"] == plan["fingerprint"]
    other = read_timing_plan(_read_timing_reads(), 8.2)
    assert other["ok"], other["errors"]
    assert other["fingerprint"] != plan["fingerprint"]
    assert other["dead_tail"] is not None
    assert other["dead_tail"]["seconds"] == 1.3


def test_read_timing_plan_refusals():
    """A read-timing plan refuses bad timing, with named reasons.

    A subtle important read of 0.4 s (10 frames) needs 24; two
    important reads may not overlap; a reaction that starts
    before its cause ends is refused (a minor reaction, so the
    overlap rule does not fire first); a distant important read
    with no lead cue is refused; an `after` naming an unknown
    read is refused; a lead cue marked important is refused;
    and the guide's own worked example is caught -- its payoff
    read "it arrives" (7.9-8.35 s) gets 11 frames against the
    12-frame minimum, exactly the too-fast moment the guide
    warns about (its 0.15 s wind-up is motion, not a read, so
    the fixture starts at 7.1 s).
    """
    from film_pipeline import read_timing_plan

    subtle = read_timing_plan(
        [{"label": "a whisper", "t0": 0.1, "t1": 0.5,
          "importance": "important", "findability": "subtle"}],
        2.0)
    assert subtle["ok"] is False
    assert "whisper" in "; ".join(subtle["errors"])
    assert "24" in "; ".join(subtle["errors"])
    overlap = read_timing_plan(
        [{"label": "one", "t0": 0.1, "t1": 1.0,
          "importance": "important"},
         {"label": "two", "t0": 0.9, "t1": 1.8,
          "importance": "important"}],
        2.0)
    assert overlap["ok"] is False
    assert "overlaps" in "; ".join(overlap["errors"])
    early = read_timing_plan(
        [{"label": "cause", "t0": 0.1, "t1": 1.0,
          "importance": "important"},
         {"label": "reaction", "t0": 0.9, "t1": 1.8,
          "importance": "minor", "after": "cause"}],
        2.0)
    assert early["ok"] is False
    assert "before its cause ends" in "; ".join(early["errors"])
    no_lead = read_timing_plan(
        [{"label": "a far bird", "t0": 0.1, "t1": 1.1,
          "importance": "important", "findability": "distant"}],
        2.0)
    assert no_lead["ok"] is False
    assert "led to it first" in "; ".join(no_lead["errors"])
    unknown = read_timing_plan(
        [{"label": "reaction", "t0": 0.1, "t1": 1.0,
          "importance": "minor", "after": "no such read"}],
        2.0)
    assert unknown["ok"] is False
    assert "unknown read" in "; ".join(unknown["errors"])
    big_lead = read_timing_plan(
        [{"label": "a look", "t0": 0.1, "t1": 0.5,
          "importance": "important", "kind": "lead"}],
        2.0)
    assert big_lead["ok"] is False
    assert "must be minor" in "; ".join(big_lead["errors"])
    guide = read_timing_plan(
        [{"label": "the star flies home", "t0": 7.1, "t1": 7.9,
          "importance": "important"},
         {"label": "it arrives", "t0": 7.9, "t1": 8.35,
          "importance": "important"}],
        11.0)
    assert guide["ok"] is False
    assert "arrives" in "; ".join(guide["errors"])
    assert "11 frames" in "; ".join(guide["errors"])


def test_read_timing_frame_hash_deterministic():
    """A read-timing frame is a pure function of (plan, t).

    The same plan at t=2.0 hashes the same twice; t=5.0 hashes
    differently (the playhead moves and a different read is
    live); the drawn frame is a 540x960 uint8 array.
    """
    import numpy as np

    from film_pipeline import (draw_read_timing_frame,
                               read_timing_frame_hash,
                               read_timing_plan)

    plan = read_timing_plan(_read_timing_reads(), 7.0)
    assert plan["ok"], plan["errors"]
    assert read_timing_frame_hash(plan, 2.0) \
        == read_timing_frame_hash(plan, 2.0)
    assert read_timing_frame_hash(plan, 2.0) \
        != read_timing_frame_hash(plan, 5.0)
    arr = draw_read_timing_frame(plan, 2.0)
    assert arr.shape == (960, 540, 3)
    assert arr.dtype == np.uint8


def test_read_timing_render_end_to_end():
    """A read-timing reel renders, refuses tampering and overwrites.

    The 7 s fixture renders 168 frames with a deterministic
    mid-frame hash; the manifest carries the fingerprint, the
    tight bird and no dead tail; a plan with a changed label
    is refused as a fingerprint mismatch; rendering again
    without overwrite is refused.
    """
    import copy
    import json
    import os
    import tempfile

    from film_pipeline import (read_timing_plan,
                               render_read_timing_reel)

    plan = read_timing_plan(_read_timing_reads(), 7.0)
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "timing")
        rep = render_read_timing_reel(plan, out_dir, overwrite=True)
        assert rep["ok"]
        assert rep["frames"] == 168
        assert rep["duration"] == 7.0
        assert rep["deterministic"] is True
        assert rep["read_count"] == 6
        assert rep["tight_reads"] == [
            {"label": "a small bird lands", "frames": 24,
             "comfortable_frames": 27}]
        assert rep["dead_tail"] is None
        assert os.path.exists(rep["out_mp4"])
        with open(rep["read_timing_json"],
                  encoding="utf-8") as fh:
            manifest = json.load(fh)
        assert manifest["fingerprint"] == plan["fingerprint"]
        assert manifest["reads"] == plan["reads"]
        import hashlib

        file_digest = hashlib.sha256()
        with open(rep["read_timing_json"], "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                file_digest.update(chunk)
        assert rep["read_timing_json_sha256"] \
            == file_digest.hexdigest()
        tampered = copy.deepcopy(plan)
        tampered["reads"][0]["label"] = "the pen sleeps"
        try:
            render_read_timing_reel(tampered, out_dir,
                                    overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
        else:
            raise AssertionError("tampered timing rendered")
        try:
            render_read_timing_reel(plan, out_dir,
                                    overwrite=False)
        except ValueError as exc:
            assert "exists" in str(exc)
        else:
            raise AssertionError("overwrite without flag rendered")


def _pov_shot_lines():
    return [
        {"id": "gold-at-last", "text": "We struck gold at last",
         "t0": 0.0, "t1": 2.5, "look": "golden",
         "face": {"expression": "neutral", "x": 0.5, "y": 0.30,
                  "r": 0.15},
         "hands": [{"x": 0.30, "y": 0.88}, {"x": 0.70, "y": 0.88}],
         "prop": {"name": "pan", "x": 0.5, "y": 0.84, "grip": "both",
                  "grip_points": [[0.38, 0.86], [0.62, 0.86]]},
         "caption": {"x": 0.5, "y": 0.72},
         "reactions": [{"word": "gold", "at": 0.92,
                        "expression": "shock"}]},
        {"id": "river-secret",
         "text": "The river keeps its secret still",
         "t0": 2.5, "t1": 6.0, "look": "dusk",
         "face": {"expression": "tired", "x": 0.5, "y": 0.30,
                  "r": 0.15},
         "hands": [{"x": 0.30, "y": 0.88}, {"x": 0.56, "y": 0.88}],
         "prop": {"name": "letter", "x": 0.5, "y": 0.86,
                  "grip": "right"},
         "caption": {"x": 0.5, "y": 0.70},
         "reactions": [{"word": "secret", "at": 4.78,
                        "expression": "smile"}]},
    ]


def test_pov_shot_plan_ok_and_fingerprint():
    """A POV shot plan tiles lines and times word reactions.

    Two Gold Rush lines over 6 s: the first speaks at 2.0
    words/s, the second at 1.71; "gold" is spoken at 1.0 s and
    the face changes to shock 2 frames before it, "secret"
    is spoken at 4.25 s and the face changes to smile 1 frame
    before it; the pan is gripped by both hands, the letter
    by the right hand. The same lines plan the same
    fingerprint twice; a different fps plans a different one.
    """
    from film_pipeline import pov_shot_plan

    plan = pov_shot_plan(_pov_shot_lines(), 6.0)
    assert plan["ok"], plan["errors"]
    assert plan["line_count"] == 2
    assert plan["reaction_count"] == 2
    first, second = plan["lines"]
    assert first["pace_wps"] == 2.0
    assert second["pace_wps"] == 1.714
    assert first["words"][2] == {"word": "gold", "t0": 1.0,
                                 "t1": 1.5}
    assert first["reactions"][0]["word_t"] == 1.0
    assert first["reactions"][0]["lead_frames"] == 2
    assert second["words"][4]["word"] == "secret"
    assert second["reactions"][0]["word_t"] == 4.833333
    assert second["reactions"][0]["lead_frames"] == 1
    assert first["expression_timeline"] == [
        {"at": 0.0, "expression": "neutral"},
        {"at": 0.92, "expression": "shock"}]
    again = pov_shot_plan(_pov_shot_lines(), 6.0)
    assert again["fingerprint"] == plan["fingerprint"]
    other = pov_shot_plan(_pov_shot_lines(), 6.0, fps=30)
    assert other["ok"], other["errors"]
    assert other["fingerprint"] != plan["fingerprint"]


def test_pov_shot_plan_refusals():
    """A POV shot plan refuses bad geometry and bad timing.

    A face cut by the frame edge; a grip point out of the
    hand's reach; a reaction naming a word the line never
    speaks; a reaction after its word starts; two reactions
    closer than 6 frames; a line spoken too fast; a gap
    between lines; an unknown look; a caption outside the
    safe area; and a reaction that repeats the face the
    character already wears.
    """
    import copy

    from film_pipeline import pov_shot_plan

    cut = copy.deepcopy(_pov_shot_lines())
    cut[0]["face"]["x"] = 0.9
    bad = pov_shot_plan(cut, 6.0)
    assert bad["ok"] is False
    assert "cut by the frame edge" in "; ".join(bad["errors"])
    far = copy.deepcopy(_pov_shot_lines())
    far[0]["prop"]["grip_points"] = [[0.10, 0.86], [0.90, 0.86]]
    bad = pov_shot_plan(far, 6.0)
    assert bad["ok"] is False
    assert "grip too far" in "; ".join(bad["errors"])
    unknown_word = copy.deepcopy(_pov_shot_lines())
    unknown_word[0]["reactions"] = [
        {"word": "diamond", "at": 0.92, "expression": "shock"}]
    bad = pov_shot_plan(unknown_word, 6.0)
    assert bad["ok"] is False
    assert "0 time(s)" in "; ".join(bad["errors"])
    late = copy.deepcopy(_pov_shot_lines())
    late[0]["reactions"] = [
        {"word": "gold", "at": 1.1, "expression": "shock"}]
    bad = pov_shot_plan(late, 6.0)
    assert bad["ok"] is False
    assert "never follow it" in "; ".join(bad["errors"])
    snap = [{"id": "fast-talk",
             "text": "One two three four five six",
             "t0": 0.0, "t1": 1.2, "look": "day",
             "face": {"expression": "neutral", "x": 0.5,
                      "y": 0.30, "r": 0.15},
             "hands": [{"x": 0.30, "y": 0.88},
                       {"x": 0.70, "y": 0.88}],
             "prop": {"name": "mug", "x": 0.5, "y": 0.86,
                      "grip": "both",
                      "grip_points": [[0.38, 0.86], [0.62, 0.86]]},
             "caption": {"x": 0.5, "y": 0.72},
             "reactions": [
                 {"word": "two", "at": 0.15,
                  "expression": "smile"},
                 {"word": "three", "at": 0.35,
                  "expression": "shock"}]}]
    bad = pov_shot_plan(snap, 1.2)
    assert bad["ok"] is False
    assert "never snap" in "; ".join(bad["errors"])
    rushed = copy.deepcopy(_pov_shot_lines())
    rushed[0]["text"] = "One two three four five six seven eight"
    rushed[0]["t1"] = 1.0
    rushed[1]["t0"] = 1.0
    bad = pov_shot_plan(rushed, 6.0)
    assert bad["ok"] is False
    assert "neither mumbled nor rushed" in "; ".join(
        bad["errors"])
    gap = copy.deepcopy(_pov_shot_lines())
    gap[1]["t0"] = 2.6
    bad = pov_shot_plan(gap, 6.0)
    assert bad["ok"] is False
    assert "no gaps" in "; ".join(bad["errors"])
    look = copy.deepcopy(_pov_shot_lines())
    look[0]["look"] = "neon"
    bad = pov_shot_plan(look, 6.0)
    assert bad["ok"] is False
    assert "look must be one of" in "; ".join(bad["errors"])
    caption = copy.deepcopy(_pov_shot_lines())
    caption[0]["caption"]["x"] = 0.02
    bad = pov_shot_plan(caption, 6.0)
    assert bad["ok"] is False
    assert "outside safe area" in "; ".join(bad["errors"])
    same = copy.deepcopy(_pov_shot_lines())
    same[0]["reactions"] = [
        {"word": "gold", "at": 0.92, "expression": "neutral"}]
    bad = pov_shot_plan(same, 6.0)
    assert bad["ok"] is False
    assert "repeats the expression" in "; ".join(bad["errors"])


def test_pov_shot_frame_deterministic_and_reaction():
    """A POV frame is deterministic and the face reacts.

    The same instant draws the same pixels twice; the frame
    at 0.5 s (neutral face, one word spoken) differs from
    the frame at 1.5 s (shocked face, three words spoken);
    the frame is a 540x960 uint8 image.
    """
    from film_pipeline import (draw_pov_shot_frame,
                               pov_shot_frame_hash,
                               pov_shot_plan)

    plan = pov_shot_plan(_pov_shot_lines(), 6.0)
    assert plan["ok"], plan["errors"]
    frame = draw_pov_shot_frame(plan, 0.5)
    assert frame.shape == (960, 540, 3)
    assert str(frame.dtype) == "uint8"
    assert pov_shot_frame_hash(plan, 0.5) \
        == pov_shot_frame_hash(plan, 0.5)
    assert pov_shot_frame_hash(plan, 0.5) \
        != pov_shot_frame_hash(plan, 1.5)
    assert pov_shot_frame_hash(plan, 1.5) \
        != pov_shot_frame_hash(plan, 4.5)


def test_pov_shot_render_end_to_end():
    """A POV reel renders, refuses tampering and overwrites.

    The 6 s fixture renders 144 frames with a deterministic
    mid-frame hash; the manifest carries the fingerprint, the
    2 lines and the 2 reactions; a plan with a changed word
    is refused as a fingerprint mismatch; rendering again
    without overwrite is refused.
    """
    import copy
    import hashlib
    import json
    import os
    import tempfile

    from film_pipeline import pov_shot_plan, render_pov_shot_reel

    plan = pov_shot_plan(_pov_shot_lines(), 6.0)
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "pov")
        rep = render_pov_shot_reel(plan, out_dir, overwrite=True)
        assert rep["ok"]
        assert rep["frames"] == 144
        assert rep["duration"] == 6.0
        assert rep["deterministic"] is True
        assert rep["line_count"] == 2
        assert rep["reaction_count"] == 2
        assert os.path.exists(rep["out_mp4"])
        with open(rep["pov_shot_json"], encoding="utf-8") as fh:
            manifest = json.load(fh)
        assert manifest["fingerprint"] == plan["fingerprint"]
        assert manifest["lines"] == plan["lines"]
        file_digest = hashlib.sha256()
        with open(rep["pov_shot_json"], "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                file_digest.update(chunk)
        assert rep["pov_shot_json_sha256"] \
            == file_digest.hexdigest()
        tampered = copy.deepcopy(plan)
        tampered["lines"][0]["text"] = "We struck silver at last"
        try:
            render_pov_shot_reel(tampered, out_dir,
                                 overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
        else:
            raise AssertionError("tampered pov shot rendered")
        try:
            render_pov_shot_reel(plan, out_dir, overwrite=False)
        except ValueError as exc:
            assert "exists" in str(exc)
        else:
            raise AssertionError("overwrite without flag rendered")


def _cel_story_lines():
    return [
        {"id": "mail-run",
         "text": "Mara mushed her team through the storm",
         "t0": 0.0, "t1": 3.5, "look": "storm", "set": "alaska",
         "ground": "snow",
         "cast": {"kind": "dog_team", "action": "pull",
                  "x": 0.5, "y": 0.82, "s": 0.20},
         "camera": {"move": "track",
                    "from": [0.42, 0.50, 1.0],
                    "to": [0.58, 0.50, 1.15]},
         "caption": {"x": 0.5, "y": 0.64}, "snow": 400},
        {"id": "nine-villages",
         "text": "9 villages waited for the mail",
         "t0": 3.5, "t1": 7.0, "look": "night", "set": "map",
         "ground": "snow",
         "cast": {"kind": "person", "action": "idle",
                  "x": 0.5, "y": 0.86, "s": 0.14},
         "camera": {"move": "pan",
                    "from": [0.44, 0.50, 1.0],
                    "to": [0.56, 0.50, 1.0]},
         "caption": {"x": 0.5, "y": 0.06},
         "callout": {"text": "9", "at_word": "9",
                     "x": 0.5, "y": 0.30},
         "map": {"route": [[0.2, 0.3], [0.4, 0.55],
                           [0.6, 0.4], [0.8, 0.6]]}},
    ]


def _cel_story_splits():
    return [{"line_id": "mail-run", "word": "team",
             "occurrence": 1, "new_id": "storm-close",
             "look": "storm", "set": "alaska", "ground": "snow",
             "cast": {"kind": "person", "action": "mush",
                      "x": 0.5, "y": 0.80, "s": 0.18},
             "camera": {"move": "dolly",
                        "from": [0.5, 0.5, 1.0],
                        "to": [0.5, 0.45, 1.5]},
             "caption": {"x": 0.5, "y": 0.64}, "snow": 400}]


def test_cel_story_plan_ok_and_fingerprint():
    """A cel-story plan cuts one line on a word and times a callout.

    Two lines over 7 s: the first speaks at 2.0 words/s and is
    cut on "team" (word 4, at 1.5 s) into a dog-team shot and a
    musher close-up; the second speaks at 1.71 words/s, says
    the number "9" at 3.5 s and pops a "9" callout on it while
    a map route draws itself. The same lines plan the same
    fingerprint twice; a different fps plans a different one.
    """
    from film_pipeline import cel_story_plan

    plan = cel_story_plan(_cel_story_lines(),
                          _cel_story_splits(), 7.0)
    assert plan["ok"], plan["errors"]
    assert plan["shot_count"] == 3
    assert plan["split_count"] == 1
    assert plan["callout_count"] == 1
    assert plan["map_count"] == 1
    first, second, third = plan["shots"]
    assert first["id"] == "mail-run"
    assert first["t0"] == 0.0 and first["t1"] == 1.5
    assert first["text"] == "Mara mushed her"
    assert first["words"][2] == {"word": "her", "t0": 1.0,
                                 "t1": 1.5}
    assert first["split_from"] is False
    assert second["id"] == "storm-close"
    assert second["t0"] == 1.5 and second["t1"] == 3.5
    assert second["text"] == "team through the storm"
    assert second["words"][0] == {"word": "team", "t0": 1.5,
                                  "t1": 2.0}
    assert second["split_from"] is True
    assert third["id"] == "nine-villages"
    assert third["words"][0] == {"word": "9", "t0": 3.5,
                                 "t1": 4.083333}
    assert third["callout"]["word_t"] == 3.5
    assert third["map"]["route"] == [[0.2, 0.3], [0.4, 0.55],
                                     [0.6, 0.4], [0.8, 0.6]]
    again = cel_story_plan(_cel_story_lines(),
                           _cel_story_splits(), 7.0)
    assert again["fingerprint"] == plan["fingerprint"]
    other = cel_story_plan(_cel_story_lines(),
                           _cel_story_splits(), 7.0, fps=30)
    assert other["ok"], other["errors"]
    assert other["fingerprint"] != plan["fingerprint"]


def test_cel_story_plan_refusals():
    """A cel-story plan refuses bad cameras, zones and splits.

    A camera that does not move; a spoken number with no
    callout popping on it; a caption in the bottom fifth; a
    callout under the right-side buttons; an unknown look; an
    unknown cast action; a split word the line never speaks;
    a split that leaves a piece shorter than 0.5 s; a gap
    between lines; and a map route point outside the frame.
    """
    import copy

    from film_pipeline import cel_story_plan

    static = copy.deepcopy(_cel_story_splits())
    static[0]["camera"]["to"] = [0.5, 0.5, 1.0]
    bad = cel_story_plan(_cel_story_lines(), static, 7.0)
    assert bad["ok"] is False
    assert "camera must move" in "; ".join(bad["errors"])
    no_callout = copy.deepcopy(_cel_story_lines())
    del no_callout[1]["callout"]
    bad = cel_story_plan(no_callout, _cel_story_splits(), 7.0)
    assert bad["ok"] is False
    assert "no callout pops on it" in "; ".join(bad["errors"])
    low_caption = copy.deepcopy(_cel_story_lines())
    low_caption[0]["caption"]["y"] = 0.85
    bad = cel_story_plan(low_caption, _cel_story_splits(), 7.0)
    assert bad["ok"] is False
    assert "outside the Shorts safe zone" in "; ".join(
        bad["errors"])
    right_callout = copy.deepcopy(_cel_story_lines())
    right_callout[1]["callout"]["x"] = 0.90
    bad = cel_story_plan(right_callout, _cel_story_splits(),
                         7.0)
    assert bad["ok"] is False
    assert "outside the Shorts safe zone" in "; ".join(
        bad["errors"])
    look = copy.deepcopy(_cel_story_lines())
    look[0]["look"] = "neon"
    bad = cel_story_plan(look, _cel_story_splits(), 7.0)
    assert bad["ok"] is False
    assert "look must be one of" in "; ".join(bad["errors"])
    action = copy.deepcopy(_cel_story_lines())
    action[1]["cast"]["action"] = "fly"
    bad = cel_story_plan(action, _cel_story_splits(), 7.0)
    assert bad["ok"] is False
    assert "action must be one of" in "; ".join(bad["errors"])
    unknown_word = copy.deepcopy(_cel_story_splits())
    unknown_word[0]["word"] = "banana"
    bad = cel_story_plan(_cel_story_lines(), unknown_word, 7.0)
    assert bad["ok"] is False
    assert "0 time(s)" in "; ".join(bad["errors"])
    short_piece = copy.deepcopy(_cel_story_splits())
    short_piece[0]["word"] = "Mara"
    bad = cel_story_plan(_cel_story_lines(), short_piece, 7.0)
    assert bad["ok"] is False
    assert "shorter than 0.5 s" in "; ".join(bad["errors"])
    gap = copy.deepcopy(_cel_story_lines())
    gap[1]["t0"] = 3.6
    bad = cel_story_plan(gap, _cel_story_splits(), 7.0)
    assert bad["ok"] is False
    assert "no gaps" in "; ".join(bad["errors"])
    off_map = copy.deepcopy(_cel_story_lines())
    off_map[1]["map"]["route"] = [[0.2, 0.3], [1.2, 0.5]]
    bad = cel_story_plan(off_map, _cel_story_splits(), 7.0)
    assert bad["ok"] is False
    assert "outside the frame" in "; ".join(bad["errors"])


def test_cel_story_frame_deterministic_and_moving():
    """A cel-story frame is deterministic and the world moves.

    The same instant draws the same pixels twice; the frame
    at 0.5 s (dog team, two words spoken) differs from the
    frame at 2.5 s (musher close-up, dolly zoom) and from the
    frame at 5.0 s (map board, callout popped, route drawn);
    one frame later the snow has fallen a little further, so
    the hash changes. The frame is a 540x960 uint8 image.
    """
    from film_pipeline import (cel_story_frame_hash,
                               cel_story_plan,
                               draw_cel_story_frame)

    plan = cel_story_plan(_cel_story_lines(),
                          _cel_story_splits(), 7.0)
    assert plan["ok"], plan["errors"]
    frame = draw_cel_story_frame(plan, 0.5)
    assert frame.shape == (960, 540, 3)
    assert str(frame.dtype) == "uint8"
    assert cel_story_frame_hash(plan, 0.5) \
        == cel_story_frame_hash(plan, 0.5)
    assert cel_story_frame_hash(plan, 0.5) \
        != cel_story_frame_hash(plan, 2.5)
    assert cel_story_frame_hash(plan, 2.5) \
        != cel_story_frame_hash(plan, 5.0)
    assert cel_story_frame_hash(plan, 5.0) \
        != cel_story_frame_hash(plan, 5.0 + 1 / 24)


def test_cel_story_render_end_to_end():
    """A cel-story reel renders, refuses tampering and overwrites.

    The 7 s fixture renders 168 frames with a deterministic
    mid-frame hash; the manifest carries the fingerprint, the
    3 shots, the split, the callout and the map; a plan with
    a changed word is refused as a mismatch; rendering again
    without overwrite is refused.
    """
    import copy
    import hashlib
    import json
    import os
    import tempfile

    from film_pipeline import (cel_story_plan,
                               render_cel_story_reel)

    plan = cel_story_plan(_cel_story_lines(),
                          _cel_story_splits(), 7.0)
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "cel")
        rep = render_cel_story_reel(plan, out_dir,
                                    overwrite=True)
        assert rep["ok"]
        assert rep["frames"] == 168
        assert rep["duration"] == 7.0
        assert rep["deterministic"] is True
        assert rep["shot_count"] == 3
        assert rep["split_count"] == 1
        assert rep["callout_count"] == 1
        assert rep["map_count"] == 1
        assert os.path.exists(rep["out_mp4"])
        with open(rep["cel_story_json"], encoding="utf-8") as fh:
            manifest = json.load(fh)
        assert manifest["fingerprint"] == plan["fingerprint"]
        assert manifest["shots"] == plan["shots"]
        file_digest = hashlib.sha256()
        with open(rep["cel_story_json"], "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                file_digest.update(chunk)
        assert rep["cel_story_json_sha256"] \
            == file_digest.hexdigest()
        tampered = copy.deepcopy(plan)
        tampered["shots"][0]["text"] = "Mara mushed her dogs"
        try:
            render_cel_story_reel(tampered, out_dir,
                                  overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
        else:
            raise AssertionError("tampered cel story rendered")
        try:
            render_cel_story_reel(plan, out_dir,
                                  overwrite=False)
        except ValueError as exc:
            assert "exists" in str(exc)
        else:
            raise AssertionError("overwrite without flag rendered")


def _papercraft_lines():
    return [
        {"id": "forest-page",
         "text": "Paper trees fold up from the page",
         "t0": 0.0, "t1": 3.5, "world": "forest",
         "pieces": [
             {"kind": "flat", "x": 0.12, "y": 0.55, "w": 0.16,
              "h": 0.22, "colour": (52, 96, 62),
              "accent": (214, 130, 62), "rise": 0.5},
             {"kind": "cross", "x": 0.32, "y": 0.50, "w": 0.18,
              "h": 0.30, "colour": (40, 80, 52),
              "accent": (240, 220, 180), "rise": 0.7},
             {"kind": "box", "x": 0.58, "y": 0.48, "w": 0.24,
              "h": 0.32, "colour": (168, 120, 86),
              "accent": (255, 214, 120), "rise": 0.9,
              "hero": True}],
         "caption": {"x": 0.5, "y": 0.10}},
        {"id": "snow-town",
         "text": "Snow falls on the paper town",
         "t0": 3.5, "t1": 7.0, "world": "snow",
         "pieces": [
             {"kind": "dome", "x": 0.15, "y": 0.58, "w": 0.20,
              "h": 0.22, "colour": (200, 216, 232),
              "accent": (190, 60, 60), "rise": 0.6},
             {"kind": "bridge", "x": 0.40, "y": 0.55, "w": 0.26,
              "h": 0.18, "colour": (150, 120, 90),
              "accent": (58, 92, 140), "rise": 0.8},
             {"kind": "flat", "x": 0.72, "y": 0.50, "w": 0.12,
              "h": 0.30, "colour": (240, 200, 90),
              "accent": (255, 240, 200), "rise": 0.5,
              "hero": True}],
         "caption": {"x": 0.5, "y": 0.10}},
    ]


def test_papercraft_scene_plan_ok_and_fingerprint():
    """A papercraft plan folds two spreads up on hinges.

    Two lines over 7 s: a forest spread (flat tree, slotted
    pine, cottage hero) then a snow spread (igloo dome,
    bridge, lamp hero); both speak inside 1.5-5.0 words/s,
    each spread has exactly one hero and it stands last.
    The same lines plan the same fingerprint twice; a
    different seed plans a different one.
    """
    from film_pipeline import papercraft_scene_plan

    plan = papercraft_scene_plan(_papercraft_lines(), 7.0)
    assert plan["ok"], plan["errors"]
    assert plan["shot_count"] == 2
    assert plan["piece_count"] == 6
    assert plan["hero_count"] == 2
    assert plan["shots"][0]["pieces"][-1]["hero"] is True
    assert plan["shots"][0]["pieces"][-1]["kind"] == "box"
    assert plan["shots"][1]["world"] == "snow"
    assert plan["shots"][0]["words"][0]["t0"] == 0.0
    assert plan["shots"][0]["words"][-1]["t1"] == 3.5
    again = papercraft_scene_plan(_papercraft_lines(), 7.0)
    assert again["fingerprint"] == plan["fingerprint"]
    other = papercraft_scene_plan(_papercraft_lines(), 7.0,
                                  seed=8)
    assert other["fingerprint"] != plan["fingerprint"]


def test_papercraft_scene_plan_refusals():
    """A papercraft plan refuses bad worlds, heroes and geometry.

    Eleven cases: an unknown world, no hero, two heroes, a
    hero that is not last, a caption off the top paper margin,
    a piece past the ground's bottom edge, a hinge faster
    than 0.2 s, a line speaking too fast, a gap between the
    lines, thirteen pieces, and an empty pieces list.
    """
    import copy

    from film_pipeline import papercraft_scene_plan

    bad = papercraft_scene_plan(_papercraft_lines(), 7.0)
    assert bad["ok"]
    world = copy.deepcopy(_papercraft_lines())
    world[0]["world"] = "ocean"
    bad = papercraft_scene_plan(world, 7.0)
    assert bad["ok"] is False
    assert "world" in "; ".join(bad["errors"])
    no_hero = copy.deepcopy(_papercraft_lines())
    no_hero[0]["pieces"][2]["hero"] = False
    bad = papercraft_scene_plan(no_hero, 7.0)
    assert bad["ok"] is False
    assert "exactly one hero" in "; ".join(bad["errors"])
    two_heroes = copy.deepcopy(_papercraft_lines())
    two_heroes[0]["pieces"][0]["hero"] = True
    bad = papercraft_scene_plan(two_heroes, 7.0)
    assert bad["ok"] is False
    assert "exactly one hero" in "; ".join(bad["errors"])
    hero_first = copy.deepcopy(_papercraft_lines())
    pieces = hero_first[0]["pieces"]
    pieces.insert(0, pieces.pop(2))
    bad = papercraft_scene_plan(hero_first, 7.0)
    assert bad["ok"] is False
    assert "must be last" in "; ".join(bad["errors"])
    low_caption = copy.deepcopy(_papercraft_lines())
    low_caption[0]["caption"]["y"] = 0.50
    bad = papercraft_scene_plan(low_caption, 7.0)
    assert bad["ok"] is False
    assert "top paper margin" in "; ".join(bad["errors"])
    off_ground = copy.deepcopy(_papercraft_lines())
    off_ground[0]["pieces"][2]["h"] = 0.45
    bad = papercraft_scene_plan(off_ground, 7.0)
    assert bad["ok"] is False
    assert "bottom edge" in "; ".join(bad["errors"])
    fast_hinge = copy.deepcopy(_papercraft_lines())
    fast_hinge[0]["pieces"][0]["rise"] = 0.1
    bad = papercraft_scene_plan(fast_hinge, 7.0)
    assert bad["ok"] is False
    assert "rise" in "; ".join(bad["errors"])
    rushed = [{"id": "fast",
               "text": "Paper trees fold up from the page",
               "t0": 0.0, "t1": 1.0, "world": "forest",
               "pieces": _papercraft_lines()[0]["pieces"],
               "caption": {"x": 0.5, "y": 0.10}}]
    bad = papercraft_scene_plan(rushed, 1.0)
    assert bad["ok"] is False
    assert "words/s" in "; ".join(bad["errors"])
    gap = copy.deepcopy(_papercraft_lines())
    gap[1]["t0"] = 3.6
    bad = papercraft_scene_plan(gap, 7.0)
    assert bad["ok"] is False
    assert "no gaps" in "; ".join(bad["errors"])
    crowded = copy.deepcopy(_papercraft_lines())
    crowded[0]["pieces"] = \
        [copy.deepcopy(crowded[0]["pieces"][0])
         for _ in range(12)] \
        + [copy.deepcopy(crowded[0]["pieces"][2])]
    bad = papercraft_scene_plan(crowded, 7.0)
    assert bad["ok"] is False
    assert "over the max" in "; ".join(bad["errors"])
    empty = copy.deepcopy(_papercraft_lines())
    empty[0]["pieces"] = []
    bad = papercraft_scene_plan(empty, 7.0)
    assert bad["ok"] is False
    assert "non-empty pieces" in "; ".join(bad["errors"])


def test_papercraft_frame_deterministic_and_rising():
    """A papercraft frame is deterministic and the hinges move.

    The same instant draws the same pixels twice; the frame
    at 0.2 s (pieces still folding up) differs from the frame
    at 2.0 s (all three pieces standing); one frame later the
    shot label has ticked, so the hash changes. The hero
    cottage's front face reads
    its own colour at its centre, and the page below the
    ground reads the forest paper colour. The frame is a
    540x960 uint8 image.
    """
    from film_pipeline import (draw_papercraft_frame,
                               papercraft_frame_hash,
                               papercraft_scene_plan)

    plan = papercraft_scene_plan(_papercraft_lines(), 7.0)
    assert plan["ok"], plan["errors"]
    frame = draw_papercraft_frame(plan, 2.0)
    assert frame.shape == (960, 540, 3)
    assert str(frame.dtype) == "uint8"
    assert papercraft_frame_hash(plan, 2.0) \
        == papercraft_frame_hash(plan, 2.0)
    assert papercraft_frame_hash(plan, 0.2) \
        != papercraft_frame_hash(plan, 2.0)
    assert papercraft_frame_hash(plan, 2.0) \
        != papercraft_frame_hash(plan, 2.0 + 1 / 24)
    assert tuple(frame[614, 378]) == (168, 120, 86)
    assert tuple(frame[850, 500]) == (244, 238, 222)


def test_papercraft_render_end_to_end():
    """A papercraft reel renders, refuses tampering and overwrites.

    The 7 s fixture renders 168 frames with a deterministic
    mid-frame hash; the manifest carries the fingerprint, the
    2 spreads, the 6 pieces and the 2 heroes; a plan with a
    changed word is refused as a mismatch; rendering again
    without overwrite is refused. A 2 s window renders 48
    frames first.
    """
    import copy
    import hashlib
    import json
    import os
    import tempfile

    from film_pipeline import (papercraft_scene_plan,
                               render_papercraft_reel)

    plan = papercraft_scene_plan(_papercraft_lines(), 7.0)
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "paper")
        window = render_papercraft_reel(
            plan, out_dir, filename="window.mp4",
            t0=0.0, t1=2.0, overwrite=True)
        assert window["frames"] == 48
        assert window["duration"] == 2.0
        rep = render_papercraft_reel(plan, out_dir,
                                     overwrite=True)
        assert rep["ok"]
        assert rep["frames"] == 168
        assert rep["duration"] == 7.0
        assert rep["deterministic"] is True
        assert rep["shot_count"] == 2
        assert rep["piece_count"] == 6
        assert rep["hero_count"] == 2
        assert os.path.exists(rep["out_mp4"])
        with open(rep["papercraft_json"], encoding="utf-8") as fh:
            manifest = json.load(fh)
        assert manifest["fingerprint"] == plan["fingerprint"]
        # The manifest is JSON: piece colour/accent tuples
        # round-trip as lists, so compare against the JSON
        # form of the shots.
        assert manifest["shots"] == json.loads(
            json.dumps(plan["shots"]))
        file_digest = hashlib.sha256()
        with open(rep["papercraft_json"], "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                file_digest.update(chunk)
        assert rep["papercraft_json_sha256"] \
            == file_digest.hexdigest()
        tampered = copy.deepcopy(plan)
        tampered["shots"][0]["text"] = "Paper trees fold down"
        try:
            render_papercraft_reel(tampered, out_dir,
                                   overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
        else:
            raise AssertionError("tampered papercraft rendered")
        try:
            render_papercraft_reel(plan, out_dir,
                                   overwrite=False)
        except ValueError as exc:
            assert "exists" in str(exc)
        else:
            raise AssertionError("overwrite without flag rendered")

def _doodle_lines():
    return [
        {"id": "circles",
         "text": "Two circles, the body and the head",
         "t0": 0.0, "t1": 1.75,
         "caption": {"x": 0.5, "y": 0.10}},
        {"id": "pencil",
         "text": "Pencil finds the wings, the beak, the feet",
         "t0": 1.75, "t1": 3.5,
         "caption": {"x": 0.5, "y": 0.10}},
        {"id": "wash",
         "text": "A light wash warms the belly",
         "t0": 3.5, "t1": 5.25,
         "caption": {"x": 0.5, "y": 0.10}},
        {"id": "dark",
         "text": "Dark wash, and the owl wakes up",
         "t0": 5.25, "t1": 7.0,
         "caption": {"x": 0.5, "y": 0.10}},
    ]


def test_doodle_draw_plan_ok_and_fingerprint():
    """A doodle plan draws one owl in four pencil steps.

    Four lines over 7 s: construction, pencil outline, light
    wash, dark wash; each step is one spoken line, the
    strokes resolve to their step (23 strokes, the seal
    stamp only for sumi-e). The same lines plan the same
    fingerprint twice; a different seed plans a different
    one; woodblock draws the same owl in 3 steps.
    """
    from film_pipeline import doodle_draw_plan

    plan = doodle_draw_plan(_doodle_lines(), duration_s=7.0)
    assert plan["ok"], plan["errors"]
    assert plan["step_count"] == 4
    assert plan["shot_count"] == 4
    assert plan["stroke_count"] == 23
    assert plan["shots"][0]["step_label"] == "construction"
    assert plan["shots"][1]["step_label"] == "pencil outline"
    assert plan["shots"][2]["step_label"] == "light wash"
    assert plan["shots"][3]["step_label"] == "dark wash"
    assert plan["shots"][0]["words"][0]["t0"] == 0.0
    assert plan["shots"][0]["words"][-1]["t1"] == 1.75
    assert plan["strokes"][0]["step"] == 0
    assert plan["strokes"][-1]["step"] == 3
    again = doodle_draw_plan(_doodle_lines(), duration_s=7.0)
    assert again["fingerprint"] == plan["fingerprint"]
    other = doodle_draw_plan(_doodle_lines(), duration_s=7.0,
                             seed=8)
    assert other["fingerprint"] != plan["fingerprint"]
    wood = doodle_draw_plan(_doodle_lines()[:3],
                            style="woodblock", duration_s=5.25)
    assert wood["ok"], wood["errors"]
    assert wood["step_count"] == 3
    assert wood["shots"][0]["step_label"] == "keyblock"
    sumi = doodle_draw_plan(_doodle_lines()[:3],
                            style="sumi_e", duration_s=5.25)
    assert sumi["ok"], sumi["errors"]
    assert sumi["stroke_count"] == 24


def test_doodle_draw_plan_refusals():
    """A doodle plan refuses bad styles, steps and timing.

    Nine cases: an unknown style, an unknown subject, three
    lines for a four-step style, five lines for it, a gap
    between the lines, a line speaking too fast, a caption
    off the top paper margin, an empty lines list, and a
    bad fps.
    """
    import copy

    from film_pipeline import doodle_draw_plan

    bad = doodle_draw_plan(_doodle_lines(), duration_s=7.0)
    assert bad["ok"]
    style = doodle_draw_plan(_doodle_lines(), style="oil",
                             duration_s=7.0)
    assert style["ok"] is False
    assert "style" in "; ".join(style["errors"])
    subject = doodle_draw_plan(_doodle_lines(), subject="cat",
                               duration_s=7.0)
    assert subject["ok"] is False
    assert "subject" in "; ".join(subject["errors"])
    short = doodle_draw_plan(_doodle_lines()[:3],
                             duration_s=5.25)
    assert short["ok"] is False
    assert "4 steps" in "; ".join(short["errors"])
    long = doodle_draw_plan(_doodle_lines()
                            + [_doodle_lines()[0]],
                            duration_s=8.75)
    assert long["ok"] is False
    assert "4 steps" in "; ".join(long["errors"])
    gap = copy.deepcopy(_doodle_lines())
    gap[1]["t0"] = 1.8
    bad = doodle_draw_plan(gap, duration_s=7.0)
    assert bad["ok"] is False
    assert "no gaps" in "; ".join(bad["errors"])
    fast = copy.deepcopy(_doodle_lines())
    fast[0]["t1"] = 1.0
    fast[1]["t0"] = 1.0
    bad = doodle_draw_plan(fast, duration_s=7.0)
    assert bad["ok"] is False
    assert "words/s" in "; ".join(bad["errors"])
    low_caption = copy.deepcopy(_doodle_lines())
    low_caption[0]["caption"]["y"] = 0.50
    bad = doodle_draw_plan(low_caption, duration_s=7.0)
    assert bad["ok"] is False
    assert "top paper margin" in "; ".join(bad["errors"])
    empty = doodle_draw_plan([], duration_s=7.0)
    assert empty["ok"] is False
    assert "non-empty" in "; ".join(empty["errors"])
    fps = doodle_draw_plan(_doodle_lines(), duration_s=7.0,
                           fps=8)
    assert fps["ok"] is False
    assert "fps" in "; ".join(fps["errors"])


def test_doodle_frame_deterministic_and_growing():
    """A doodle frame is deterministic and the drawing grows.

    The same instant draws the same pixels twice; the frame
    at 0.2 s (construction circles only) differs from the
    frame at 6.5 s (washes down). The pupil is still paper
    at 0.5 s and solid dark ink at the end; the paper corner
    reads the pencil-watercolour paper colour. The film's
    last frame is the still: the picture crop at the duration
    equals the crop one frame earlier, and differs one frame
    before that. The frame is a 540x960 uint8 image.
    """
    import hashlib

    from film_pipeline import (doodle_draw_plan,
                               doodle_frame_hash,
                               draw_doodle_frame)

    plan = doodle_draw_plan(_doodle_lines(), duration_s=7.0)
    assert plan["ok"], plan["errors"]
    frame = draw_doodle_frame(plan, 2.0)
    assert frame.shape == (960, 540, 3)
    assert str(frame.dtype) == "uint8"
    assert doodle_frame_hash(plan, 2.0) \
        == doodle_frame_hash(plan, 2.0)
    assert doodle_frame_hash(plan, 0.2) \
        != doodle_frame_hash(plan, 6.5)
    early = draw_doodle_frame(plan, 0.5)
    assert all(c > 200 for c in early[384, 238])
    assert tuple(early[5, 5]) == (250, 244, 230)
    last = draw_doodle_frame(plan, 7.0)
    assert tuple(last[384, 238]) == (30, 30, 30) \
        or all(c < 110 for c in last[384, 238])
    one_before = draw_doodle_frame(plan, 7.0 - 1 / 24)
    two_before = draw_doodle_frame(plan, 7.0 - 2 / 24)
    crop = lambda arr: hashlib.sha256(
        arr[150:900].tobytes()).hexdigest()
    assert crop(last) == crop(one_before)
    assert crop(last) != crop(two_before)


def test_doodle_render_end_to_end():
    """A doodle reel renders, refuses tampering and overwrites.

    The 7 s fixture renders 168 frames with a deterministic
    mid-frame hash; the manifest carries the fingerprint, the
    4 steps, the 23 strokes and the pencil_watercolour style;
    a plan with a changed word is refused as a mismatch;
    rendering again without overwrite is refused. A 2 s
    window renders 48 frames first.
    """
    import copy
    import hashlib
    import json
    import os
    import tempfile

    from film_pipeline import (doodle_draw_plan,
                               render_doodle_reel)

    plan = doodle_draw_plan(_doodle_lines(), duration_s=7.0)
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "doodle")
        window = render_doodle_reel(
            plan, out_dir, filename="window.mp4",
            t0=0.0, t1=2.0, overwrite=True)
        assert window["frames"] == 48
        assert window["duration"] == 2.0
        rep = render_doodle_reel(plan, out_dir,
                                 overwrite=True)
        assert rep["ok"]
        assert rep["frames"] == 168
        assert rep["duration"] == 7.0
        assert rep["deterministic"] is True
        assert rep["shot_count"] == 4
        assert rep["step_count"] == 4
        assert rep["stroke_count"] == 23
        assert rep["style"] == "pencil_watercolour"
        assert os.path.exists(rep["out_mp4"])
        with open(rep["doodle_json"], encoding="utf-8") as fh:
            manifest = json.load(fh)
        assert manifest["fingerprint"] == plan["fingerprint"]
        assert manifest["shots"] == json.loads(
            json.dumps(plan["shots"]))
        assert manifest["strokes"] == json.loads(
            json.dumps(plan["strokes"]))
        file_digest = hashlib.sha256()
        with open(rep["doodle_json"], "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                file_digest.update(chunk)
        assert rep["doodle_json_sha256"] \
            == file_digest.hexdigest()
        tampered = copy.deepcopy(plan)
        tampered["shots"][0]["text"] = "Two squares, the body"
        try:
            render_doodle_reel(tampered, out_dir,
                               overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
        else:
            raise AssertionError("tampered doodle rendered")
        try:
            render_doodle_reel(plan, out_dir,
                               overwrite=False)
        except ValueError as exc:
            assert "exists" in str(exc)
        else:
            raise AssertionError("overwrite without flag rendered")

def _handdraw_lines():
    return [
        {"id": "snake",
         "text": "The snake met the saw today",
         "t0": 1.0, "t1": 4.0,
         "caption": {"x": 0.5, "y": 0.10},
         "subject": "snake", "key_phrase": "the snake"},
        {"id": "saw",
         "text": "Anger only doubles the hurt",
         "t0": 4.0, "t1": 7.0,
         "caption": {"x": 0.5, "y": 0.10},
         "subject": "saw", "key_phrase": "the saw"},
    ]


def test_handdraw_narration_plan_ok_and_fingerprint():
    """A hand-drawn narration plan budgets pictures from words.

    Two lines over 7.45 s (1 s cover + 3 s + 3 s + 0.45 s
    tail): the snake picture takes 8 strokes against a
    budget of 8 at 3.9 strokes/s over its 2.1 s drawing
    window, the saw 7 against 8; the drawing window ends
    at 3.1 s and the writing window runs 3.1..4.0 s. The
    strokes resolve object by object in the order
    construction, contour, internal, fills light then dark.
    The same lines plan the same fingerprint twice; a
    different seed plans a different one; the crayon style
    skips construction (13 strokes) and budgets 12 at
    6.0 strokes/s.
    """
    from film_pipeline import handdraw_narration_plan

    plan = handdraw_narration_plan(_handdraw_lines(),
                                   duration_s=7.45)
    assert plan["ok"], plan["errors"]
    assert plan["shot_count"] == 2
    assert plan["stroke_count"] == 15
    assert plan["total_frames"] == 179
    assert plan["shots"][0]["draw_t0"] == 1.0
    assert plan["shots"][0]["draw_t1"] == 3.1
    assert plan["shots"][0]["write_t0"] == 3.1
    assert plan["shots"][0]["write_t1"] == 4.0
    assert plan["shots"][0]["stroke_count"] == 8
    assert plan["shots"][0]["stroke_budget"] == 8
    assert plan["shots"][0]["rate"] == 3.9
    assert plan["shots"][1]["stroke_count"] == 7
    assert plan["shots"][1]["stroke_budget"] == 8
    kinds = [(s["object"], s["kind"], s.get("shade", ""))
             for s in plan["strokes"]]
    assert kinds == [
        ("body", "construction", ""),
        ("body", "contour", ""),
        ("body", "fill", "light"),
        ("body", "fill", "dark"),
        ("head", "contour", ""),
        ("head", "internal", ""),
        ("head", "internal", ""),
        ("head", "fill", "light"),
        ("blade", "construction", ""),
        ("blade", "contour", ""),
        ("blade", "internal", ""),
        ("blade", "fill", "light"),
        ("handle", "contour", ""),
        ("handle", "internal", ""),
        ("handle", "fill", "dark"),
    ]
    again = handdraw_narration_plan(_handdraw_lines(),
                                    duration_s=7.45)
    assert again["fingerprint"] == plan["fingerprint"]
    other = handdraw_narration_plan(_handdraw_lines(),
                                    duration_s=7.45, seed=8)
    assert other["fingerprint"] != plan["fingerprint"]
    crayon = handdraw_narration_plan(_handdraw_lines(),
                                     style="crayon",
                                     duration_s=7.45)
    assert crayon["ok"], crayon["errors"]
    assert crayon["stroke_count"] == 13
    assert crayon["shots"][0]["stroke_budget"] == 12
    assert crayon["shots"][0]["rate"] == 6.0


def test_handdraw_narration_plan_refusals():
    """A hand-drawn narration plan refuses bad budgets and timing.

    Ten cases: an unknown style, an unknown subject, a
    picture over its stroke budget (2 s lines pay for 5
    strokes, the snake needs 8), a gap between the lines, a
    line speaking too fast, a caption off the top paper
    margin, an empty key phrase, a key phrase over 40
    characters, an empty lines list, and a bad fps.
    """
    import copy

    from film_pipeline import handdraw_narration_plan

    bad = handdraw_narration_plan(_handdraw_lines(),
                                  duration_s=7.45)
    assert bad["ok"]
    style = handdraw_narration_plan(_handdraw_lines(),
                                    style="oil",
                                    duration_s=7.45)
    assert style["ok"] is False
    assert "style" in "; ".join(style["errors"])
    subject = copy.deepcopy(_handdraw_lines())
    subject[0]["subject"] = "cat"
    bad = handdraw_narration_plan(subject, duration_s=7.45)
    assert bad["ok"] is False
    assert "subject" in "; ".join(bad["errors"])
    short = [dict(_handdraw_lines()[0], t1=3.0),
             dict(_handdraw_lines()[1], t0=3.0, t1=5.0)]
    bad = handdraw_narration_plan(short, duration_s=5.45)
    assert bad["ok"] is False
    assert "budget" in "; ".join(bad["errors"])
    gap = copy.deepcopy(_handdraw_lines())
    gap[1]["t0"] = 4.1
    bad = handdraw_narration_plan(gap, duration_s=7.45)
    assert bad["ok"] is False
    assert "no gaps" in "; ".join(bad["errors"])
    fast = [dict(_handdraw_lines()[0], t1=2.0),
            dict(_handdraw_lines()[1], t0=2.0, t1=5.0)]
    bad = handdraw_narration_plan(fast, duration_s=5.45)
    assert bad["ok"] is False
    assert "words/s" in "; ".join(bad["errors"])
    low_caption = copy.deepcopy(_handdraw_lines())
    low_caption[0]["caption"]["y"] = 0.50
    bad = handdraw_narration_plan(low_caption, duration_s=7.45)
    assert bad["ok"] is False
    assert "top paper margin" in "; ".join(bad["errors"])
    no_key = copy.deepcopy(_handdraw_lines())
    no_key[0]["key_phrase"] = "  "
    bad = handdraw_narration_plan(no_key, duration_s=7.45)
    assert bad["ok"] is False
    assert "key_phrase" in "; ".join(bad["errors"])
    long_key = copy.deepcopy(_handdraw_lines())
    long_key[0]["key_phrase"] = "a" * 41
    bad = handdraw_narration_plan(long_key, duration_s=7.45)
    assert bad["ok"] is False
    assert "40 chars" in "; ".join(bad["errors"])
    empty = handdraw_narration_plan([], duration_s=7.45)
    assert empty["ok"] is False
    assert "non-empty" in "; ".join(empty["errors"])
    fps = handdraw_narration_plan(_handdraw_lines(),
                                  duration_s=7.45, fps=8)
    assert fps["ok"] is False
    assert "fps" in "; ".join(fps["errors"])


def test_handdraw_frame_deterministic_and_growing():
    """A hand-drawn frame is deterministic and the drawing grows.

    The same instant draws the same pixels twice; the frame
    at 0.2 s (cover) differs from the frame at 6.5 s (the saw
    nearly done). Mid-way through the first stroke the pen
    tip sits at the bottom of the body's construction
    ellipse, so that pixel is ink, not paper; the paper
    corner reads the ink-sketch paper colour. The film's
    last frame is the still: the picture crop at the duration
    equals the crop one frame earlier, and differs two
    frames before the last line's writing window ends (the
    final letter of "the saw" is not yet written). The frame
    is a 540x960 uint8 image.
    """
    import hashlib

    from film_pipeline import (draw_handdraw_frame,
                               handdraw_frame_hash,
                               handdraw_narration_plan)

    plan = handdraw_narration_plan(_handdraw_lines(),
                                   duration_s=7.45)
    assert plan["ok"], plan["errors"]
    frame = draw_handdraw_frame(plan, 2.0)
    assert frame.shape == (960, 540, 3)
    assert str(frame.dtype) == "uint8"
    assert handdraw_frame_hash(plan, 2.0) \
        == handdraw_frame_hash(plan, 2.0)
    assert handdraw_frame_hash(plan, 0.2) \
        != handdraw_frame_hash(plan, 6.5)
    assert tuple(frame[5, 5]) == (250, 244, 230)
    tip_frame = draw_handdraw_frame(plan, 1.0 + 0.5 * 2.1 / 8)
    assert tuple(tip_frame[595, 243]) != (250, 244, 230)
    last = draw_handdraw_frame(plan, 7.45)
    one_before = draw_handdraw_frame(plan, 7.45 - 1 / 24)
    writing = draw_handdraw_frame(plan, 7.0 - 2 / 24)
    crop = lambda arr: hashlib.sha256(
        arr[150:900].tobytes()).hexdigest()
    assert crop(last) == crop(one_before)
    assert crop(last) != crop(writing)


def test_handdraw_render_end_to_end():
    """A hand-drawn reel renders, refuses tampering and overwrites.

    The 7.45 s fixture renders 179 frames with a deterministic
    mid-frame hash; the manifest carries the fingerprint, the
    2 pictures, the 15 strokes and the ink_sketch style; a plan
    with a changed word is refused as a mismatch; rendering
    again without overwrite is refused. A 2 s window renders
    48 frames first.
    """
    import copy
    import hashlib
    import json
    import os
    import tempfile

    from film_pipeline import (handdraw_narration_plan,
                               render_handdraw_reel)

    plan = handdraw_narration_plan(_handdraw_lines(),
                                   duration_s=7.45)
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "handdraw")
        window = render_handdraw_reel(
            plan, out_dir, filename="window.mp4",
            t0=0.0, t1=2.0, overwrite=True)
        assert window["frames"] == 48
        assert window["duration"] == 2.0
        rep = render_handdraw_reel(plan, out_dir,
                                   overwrite=True)
        assert rep["ok"]
        assert rep["frames"] == 179
        assert rep["duration"] == 7.45
        assert rep["deterministic"] is True
        assert rep["shot_count"] == 2
        assert rep["stroke_count"] == 15
        assert rep["style"] == "ink_sketch"
        assert rep["subjects"] == ["snake", "saw"]
        assert os.path.exists(rep["out_mp4"])
        with open(rep["handdraw_json"], encoding="utf-8") as fh:
            manifest = json.load(fh)
        assert manifest["fingerprint"] == plan["fingerprint"]
        assert manifest["shots"] == json.loads(
            json.dumps(plan["shots"]))
        assert manifest["strokes"] == json.loads(
            json.dumps(plan["strokes"]))
        file_digest = hashlib.sha256()
        with open(rep["handdraw_json"], "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                file_digest.update(chunk)
        assert rep["handdraw_json_sha256"] \
            == file_digest.hexdigest()
        tampered = copy.deepcopy(plan)
        tampered["shots"][0]["text"] = "The snake met the fox today"
        try:
            render_handdraw_reel(tampered, out_dir,
                                 overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
        else:
            raise AssertionError("tampered handdraw rendered")
        try:
            render_handdraw_reel(plan, out_dir,
                                 overwrite=False)
        except ValueError as exc:
            assert "exists" in str(exc)
        else:
            raise AssertionError("overwrite without flag rendered")

def _anatomy_lines():
    return [
        {"id": "block-a",
         "text": "The block stands twenty five millimetres tall",
         "t0": 1.0, "t1": 3.0,
         "caption": {"x": 0.5, "y": 0.10},
         "block": 0, "value_mm": 25.00},
        {"id": "block-b",
         "text": "The needle swings to the mark",
         "t0": 3.0, "t1": 5.0,
         "caption": {"x": 0.5, "y": 0.10},
         "block": 1, "value_mm": 25.02},
        {"id": "block-c",
         "text": "Every reading comes from one model",
         "t0": 5.0, "t1": 7.0,
         "caption": {"x": 0.5, "y": 0.10},
         "block": 2, "value_mm": 24.98},
    ]


def test_anatomy_figure_plan_ok_and_fingerprint():
    """An Anatomy figure plan builds one model, 43 parts, 3 shots.

    Three lines over 7.45 s (1 s cover + 3 x 2 s + 0.45 s
    tail): block 0 reads 25.00 mm with the needle at 0 deg
    and the carriage at x 129, block 1 reads 25.02 mm at
    +24 deg with the carriage at 105, block 2 reads 24.98 mm
    at -24 deg with the carriage at 81; the plunger rests on
    each block's top (43.00 / 43.02 / 42.98). The stored
    painter's order is non-decreasing in depth. The same
    lines plan the same fingerprint twice; a different seed
    plans a different one; the dark theme plans the same 43
    parts with a different fingerprint.
    """
    from film_pipeline import anatomy_figure_plan

    plan = anatomy_figure_plan(_anatomy_lines(),
                               duration_s=7.45)
    assert plan["ok"], plan["errors"]
    assert plan["shot_count"] == 3
    assert plan["part_count"] == 43
    assert plan["total_frames"] == 179
    assert plan["block_heights"] == [25.0, 25.02, 24.98]
    assert plan["shots"][0]["needle_deg"] == 0.0
    assert plan["shots"][0]["carriage_x"] == 129.0
    assert plan["shots"][0]["plunger_top_z"] == 43.0
    assert plan["shots"][0]["readout"] == "25.00 mm"
    assert plan["shots"][0]["readout_full"] == "25.00 mm \u00b7 0\u00b0"
    assert plan["shots"][1]["needle_deg"] == 24.0
    assert plan["shots"][1]["carriage_x"] == 105.0
    assert plan["shots"][1]["plunger_top_z"] == 43.02
    assert plan["shots"][1]["readout_full"] == "25.02 mm \u00b7 +24\u00b0"
    assert plan["shots"][2]["needle_deg"] == -24.0
    assert plan["shots"][2]["carriage_x"] == 81.0
    assert plan["shots"][2]["plunger_top_z"] == 42.98
    assert plan["shots"][2]["readout_full"] == "24.98 mm \u00b7 -24\u00b0"
    # The longest line wraps into two caption lines; the
    # short lines stay on one.
    assert plan["shots"][0]["caption_lines"] == [[0, 4], [5, 6]]
    assert plan["shots"][1]["caption_lines"] == [[0, 5]]
    assert plan["shots"][2]["caption_lines"] == [[0, 4], [5, 5]]
    by_name = {p["name"]: p for p in plan["parts"]}
    order = plan["shots"][0]["paint_order"]
    assert sorted(by_name) == sorted(order)
    depths = []
    for name in order:
        box = plan["shots"][0]["moving_boxes"].get(
            name, by_name[name]["box"])
        depths.append(((box[0] + box[3]) / 2.0
                       + (box[1] + box[4]) / 2.0,
                       (box[2] + box[5]) / 2.0))
    assert depths == sorted(depths)
    again = anatomy_figure_plan(_anatomy_lines(),
                                duration_s=7.45)
    assert again["fingerprint"] == plan["fingerprint"]
    other = anatomy_figure_plan(_anatomy_lines(),
                                duration_s=7.45, seed=8)
    assert other["fingerprint"] != plan["fingerprint"]
    dark = anatomy_figure_plan(_anatomy_lines(),
                               duration_s=7.45, theme="dark")
    assert dark["ok"], dark["errors"]
    assert dark["part_count"] == 43
    assert dark["fingerprint"] != plan["fingerprint"]


def test_anatomy_figure_plan_refusals():
    """An Anatomy figure plan refuses bad machines and models.

    Ten plan cases: an unknown machine, a value outside the
    dial range, a block index outside 0..2, one block read at
    two different heights, a gap between the lines, a line
    speaking too fast, a caption off the top paper margin, a
    caption too long for two lines, an empty lines list, a
    bad fps, and an unknown theme. Plus
    the geometry audit itself: the built rig passes, a block
    moved onto the post is refused as passing through it,
    and a foot lifted off the base is refused as not sitting
    on its mount.
    """
    import copy

    from film_pipeline import (_ANATOMY_THEMES,
                               _anatomy_audit,
                               _anatomy_parts_for_shot,
                               anatomy_figure_plan)

    machine = anatomy_figure_plan(_anatomy_lines(),
                                  machine="lathe",
                                  duration_s=7.45)
    assert machine["ok"] is False
    assert "machine" in "; ".join(machine["errors"])
    high = copy.deepcopy(_anatomy_lines())
    high[0]["value_mm"] = 25.50
    bad = anatomy_figure_plan(high, duration_s=7.45)
    assert bad["ok"] is False
    assert "dial range" in "; ".join(bad["errors"])
    block = copy.deepcopy(_anatomy_lines())
    block[0]["block"] = 3
    bad = anatomy_figure_plan(block, duration_s=7.45)
    assert bad["ok"] is False
    assert "block" in "; ".join(bad["errors"])
    twice = copy.deepcopy(_anatomy_lines())
    twice[1]["block"] = 0
    twice[1]["value_mm"] = 25.01
    bad = anatomy_figure_plan(twice, duration_s=7.45)
    assert bad["ok"] is False
    assert "one height" in "; ".join(bad["errors"])
    gap = copy.deepcopy(_anatomy_lines())
    gap[1]["t0"] = 3.1
    bad = anatomy_figure_plan(gap, duration_s=7.45)
    assert bad["ok"] is False
    assert "no gaps" in "; ".join(bad["errors"])
    fast = [dict(_anatomy_lines()[0], t1=2.0),
            dict(_anatomy_lines()[1], t0=2.0, t1=5.0),
            dict(_anatomy_lines()[2], t0=5.0, t1=7.0)]
    bad = anatomy_figure_plan(fast, duration_s=7.45)
    assert bad["ok"] is False
    assert "words/s" in "; ".join(bad["errors"])
    low_caption = copy.deepcopy(_anatomy_lines())
    low_caption[0]["caption"]["y"] = 0.50
    bad = anatomy_figure_plan(low_caption, duration_s=7.45)
    assert bad["ok"] is False
    assert "top paper margin" in "; ".join(bad["errors"])
    long_caption = [{
        "id": "long",
        "text": "The block stands twenty five millimetres tall "
                "and true and square and",
        "t0": 1.0, "t1": 7.0,
        "caption": {"x": 0.5, "y": 0.10},
        "block": 0, "value_mm": 25.00}]
    bad = anatomy_figure_plan(long_caption, duration_s=7.45)
    assert bad["ok"] is False
    assert "lines" in "; ".join(bad["errors"])
    empty = anatomy_figure_plan([], duration_s=7.45)
    assert empty["ok"] is False
    assert "non-empty" in "; ".join(empty["errors"])
    fps = anatomy_figure_plan(_anatomy_lines(),
                              duration_s=7.45, fps=8)
    assert fps["ok"] is False
    assert "fps" in "; ".join(fps["errors"])
    theme = anatomy_figure_plan(_anatomy_lines(),
                                duration_s=7.45, theme="sepia")
    assert theme["ok"] is False
    assert "theme" in "; ".join(theme["errors"])
    parts = _anatomy_parts_for_shot(
        [25.0, 25.02, 24.98], 129.0, 43.0,
        _ANATOMY_THEMES["light"])
    assert len(parts) == 43
    assert _anatomy_audit(parts) == []
    through = copy.deepcopy(parts)
    for part in through:
        if part["name"] == "block_0":
            part["box"] = [104.0, 66.0, 6.0, 114.0, 76.0, 68.0]
    audit = _anatomy_audit(through)
    assert any("passes through" in e for e in audit)
    floating = copy.deepcopy(parts)
    for part in floating:
        if part["name"] == "foot_0":
            part["box"] = [8.0, 8.0, 10.0, 20.0, 20.0, 16.0]
    audit = _anatomy_audit(floating)
    assert any("does not sit on its mount" in e for e in audit)


def test_anatomy_frame_deterministic_and_moving():
    """An Anatomy frame is deterministic and the needle moves.

    The same instant draws the same pixels twice; the frame
    at 0.2 s (cover) differs from the frame at 6.9 s (the
    third block settled). Mid-way through the first shot the
    needle stands at 0 deg, so the pixel halfway up the
    needle is the needle red, not the face cream; the paper
    corner reads the light paper colour. The film's last
    frame is the still: the figure crop at the duration
    equals the crop one frame earlier. The settled second
    shot (needle +24 deg) differs from the settled third
    (needle -24 deg). The frame is a 540x960 uint8 image.
    """
    import hashlib

    from film_pipeline import (anatomy_figure_plan,
                               anatomy_frame_hash,
                               draw_anatomy_frame)

    plan = anatomy_figure_plan(_anatomy_lines(),
                               duration_s=7.45)
    assert plan["ok"], plan["errors"]
    frame = draw_anatomy_frame(plan, 2.5)
    assert frame.shape == (960, 540, 3)
    assert str(frame.dtype) == "uint8"
    assert anatomy_frame_hash(plan, 2.5) \
        == anatomy_frame_hash(plan, 2.5)
    assert anatomy_frame_hash(plan, 0.2) \
        != anatomy_frame_hash(plan, 6.9)
    assert tuple(frame[5, 5]) == (250, 244, 230)
    assert tuple(frame[324, 379]) == (178, 52, 40)
    assert anatomy_frame_hash(plan, 4.9) \
        != anatomy_frame_hash(plan, 6.9)
    last = draw_anatomy_frame(plan, 7.45)
    one_before = draw_anatomy_frame(plan, 7.45 - 1 / 24)
    crop = lambda arr: hashlib.sha256(
        arr[150:900].tobytes()).hexdigest()
    assert crop(last) == crop(one_before)


def test_anatomy_render_end_to_end():
    """An Anatomy reel renders, refuses tampering and overwrites.

    The 7.45 s fixture renders 179 frames with a deterministic
    mid-frame hash; the manifest carries the fingerprint, the
    3 shots, the 43 parts and the block heights; a plan with a
    changed word is refused as a mismatch; rendering again
    without overwrite is refused. A 2 s window renders
    48 frames first.
    """
    import copy
    import hashlib
    import json
    import os
    import tempfile

    from film_pipeline import (anatomy_figure_plan,
                               render_anatomy_reel)

    plan = anatomy_figure_plan(_anatomy_lines(),
                               duration_s=7.45)
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "anatomy")
        window = render_anatomy_reel(
            plan, out_dir, filename="window.mp4",
            t0=0.0, t1=2.0, overwrite=True)
        assert window["frames"] == 48
        assert window["duration"] == 2.0
        rep = render_anatomy_reel(plan, out_dir,
                                  overwrite=True)
        assert rep["ok"]
        assert rep["frames"] == 179
        assert rep["duration"] == 7.45
        assert rep["deterministic"] is True
        assert rep["shot_count"] == 3
        assert rep["part_count"] == 43
        assert rep["machine"] == "dial_indicator"
        assert rep["blocks"] == [0, 1, 2]
        assert os.path.exists(rep["out_mp4"])
        with open(rep["anatomy_json"], encoding="utf-8") as fh:
            manifest = json.load(fh)
        assert manifest["fingerprint"] == plan["fingerprint"]
        assert manifest["shots"] == json.loads(
            json.dumps(plan["shots"]))
        assert manifest["parts"] == json.loads(
            json.dumps(plan["parts"]))
        assert manifest["block_heights"] == [25.0, 25.02, 24.98]
        file_digest = hashlib.sha256()
        with open(rep["anatomy_json"], "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                file_digest.update(chunk)
        assert rep["anatomy_json_sha256"] \
            == file_digest.hexdigest()
        tampered = copy.deepcopy(plan)
        tampered["shots"][0]["text"] = "The block stands tall today"
        try:
            render_anatomy_reel(tampered, out_dir,
                                overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
        else:
            raise AssertionError("tampered anatomy rendered")
        try:
            render_anatomy_reel(plan, out_dir,
                                overwrite=False)
        except ValueError as exc:
            assert "exists" in str(exc)
        else:
            raise AssertionError("overwrite without flag rendered")


def _evidence_wall_lines():
    return [
        {"id": "brothers",
         "text": "Two brothers built a flying machine",
         "t0": 1.0, "t1": 3.0,
         "caption": {"x": 0.5, "y": 0.10},
         "hero": "flyer",
         "marks": [{"word": "brothers", "kind": "circle",
                    "item": "flyer"}]},
        {"id": "twelve",
         "text": "It stayed up twelve seconds in the air",
         "t0": 3.0, "t1": 5.0,
         "caption": {"x": 0.5, "y": 0.10},
         "hero": "seconds",
         "marks": [{"word": "twelve", "kind": "counter",
                    "item": "seconds", "value": 12}]},
        {"id": "never",
         "text": "The world never looked back",
         "t0": 5.0, "t1": 7.0,
         "caption": {"x": 0.5, "y": 0.10},
         "hero": "kitty",
         "marks": [{"word": "never", "kind": "stamp",
                    "item": "verified"}]},
    ]


def _evidence_wall_items():
    return [
        {"id": "flyer", "kind": "photo",
         "x": 0.06, "y": 0.16, "w": 0.40, "h": 0.20,
         "label": "The Flyer, 1903", "year": 1903, "rot": -2},
        {"id": "headline", "kind": "clipping",
         "x": 0.54, "y": 0.16, "w": 0.40, "h": 0.20,
         "headline": "MEN FLY", "body": 3, "year": 1903,
         "rot": 2},
        {"id": "title", "kind": "title",
         "x": 0.06, "y": 0.365, "w": 0.44, "h": 0.05,
         "text": "TWELVE SECONDS", "year": 1903},
        {"id": "letter", "kind": "document",
         "x": 0.06, "y": 0.42, "w": 0.40, "h": 0.22,
         "quote": "We have done it. The machine flew twelve "
                  "seconds, and the world will never be the same.",
         "source": "Telegram, Dec 17 1903", "year": 1903,
         "rot": -1},
        {"id": "seconds", "kind": "counter",
         "x": 0.54, "y": 0.42, "w": 0.40, "h": 0.18,
         "label": "SECONDS IN THE AIR", "year": 1903},
        {"id": "kitty", "kind": "map",
         "x": 0.06, "y": 0.66, "w": 0.40, "h": 0.18,
         "region": "Kitty Hawk", "year": 1903,
         "markers": [{"label": "Kill Devil Hill",
                      "fx": 0.3, "fy": 0.7}]},
        {"id": "verified", "kind": "stamp",
         "x": 0.06, "y": 0.86, "w": 0.40, "h": 0.12,
         "text": "VERIFIED", "year": 1903, "rot": 3},
    ]


def _evidence_wall_strings():
    return [
        {"a": "flyer", "b": "headline"},
        {"a": "letter", "b": "seconds"},
        {"a": "kitty", "b": "verified"},
    ]


def test_evidence_wall_plan_ok_and_fingerprint():
    """An evidence-wall plan builds one wall, 7 items, 3 shots.

    Three lines over 7.45 s (1 s cover + 3 x 2 s + 0.45 s
    tail): the camera centres on the photo at (416, 640),
    the counter at (1184, 1224) and the map at (416, 1760)
    -- the map's centre is clamped so the window stays on
    the wall. The counter rolls 0 -> 12 landing exactly on
    "twelve" at 3.75 s; the stamp pops on "never" at 5.8 s;
    the first shot's hero circle is skipped because a circle
    mark already targets its hero. The same lines plan the
    same fingerprint twice; a different seed plans a
    different one; the night look plans the same 7 items
    with a different fingerprint.
    """
    from film_pipeline import (_ew_counter_value,
                               evidence_wall_plan)

    plan = evidence_wall_plan(_evidence_wall_lines(),
                              _evidence_wall_items(),
                              _evidence_wall_strings(),
                              duration_s=7.45)
    assert plan["ok"], plan["errors"]
    assert plan["shot_count"] == 3
    assert plan["item_count"] == 7
    assert plan["string_count"] == 3
    assert plan["total_frames"] == 179
    assert plan["shots"][0]["hero"] == "flyer"
    assert plan["shots"][0]["camera"] == [416.0, 640.0]
    assert plan["shots"][1]["hero"] == "seconds"
    assert plan["shots"][1]["camera"] == [1184.0, 1224.0]
    assert plan["shots"][2]["hero"] == "kitty"
    assert plan["shots"][2]["camera"] == [416.0, 1760.0]
    assert plan["shots"][0]["caption_lines"] == [[0, 4], [5, 5]]
    assert plan["shots"][1]["caption_lines"] == [[0, 5], [6, 7]]
    assert plan["shots"][2]["caption_lines"] == [[0, 4]]
    assert plan["counter_rolls"] == [
        {"item": "seconds", "land_t": 3.75,
         "value_from": 0, "value_to": 12.0}]
    assert plan["stamp_pops"] == [
        {"item": "verified", "land_t": 5.8}]
    assert plan["pen_circles"] == [
        {"item": "flyer", "land_t": 1.333333,
         "word_t1": 1.666667}]
    assert plan["shots"][0]["hero_circle"]["skip"] is True
    assert plan["shots"][1]["hero_circle"]["skip"] is False
    assert plan["shots"][2]["hero_circle"]["skip"] is False
    assert _ew_counter_value(plan["counter_rolls"],
                             "seconds", 3.0) == 0
    assert round(_ew_counter_value(plan["counter_rolls"],
                                   "seconds", 3.5), 2) == 7.49
    assert _ew_counter_value(plan["counter_rolls"],
                             "seconds", 3.75) == 12.0
    assert _ew_counter_value(plan["counter_rolls"],
                             "seconds", 4.5) == 12.0
    again = evidence_wall_plan(_evidence_wall_lines(),
                               _evidence_wall_items(),
                               _evidence_wall_strings(),
                               duration_s=7.45)
    assert again["fingerprint"] == plan["fingerprint"]
    other = evidence_wall_plan(_evidence_wall_lines(),
                               _evidence_wall_items(),
                               _evidence_wall_strings(),
                               duration_s=7.45, seed=8)
    assert other["fingerprint"] != plan["fingerprint"]
    night = evidence_wall_plan(_evidence_wall_lines(),
                               _evidence_wall_items(),
                               _evidence_wall_strings(),
                               duration_s=7.45, look="night")
    assert night["ok"], night["errors"]
    assert night["item_count"] == 7
    assert night["fingerprint"] != plan["fingerprint"]


def test_evidence_wall_plan_refusals():
    """An evidence-wall plan refuses bad walls and beats.

    Twelve plan cases: an unknown look, a hero that is not
    a pinned item, a string endpoint that is not a pinned
    item, a hero year running backwards (the chronology
    lint), a mark word that is not spoken, a counter mark on
    a photo, a highlight mark on a photo, an item running
    off the wall, a gap between the lines, a line speaking
    too fast, a caption off the top paper margin, and a
    duplicate item id.
    """
    import copy

    from film_pipeline import evidence_wall_plan

    look = evidence_wall_plan(_evidence_wall_lines(),
                              _evidence_wall_items(),
                              _evidence_wall_strings(),
                              duration_s=7.45, look="sepia")
    assert look["ok"] is False
    assert "look" in "; ".join(look["errors"])
    hero = copy.deepcopy(_evidence_wall_lines())
    hero[0]["hero"] = "nope"
    bad = evidence_wall_plan(hero, _evidence_wall_items(),
                             _evidence_wall_strings(),
                             duration_s=7.45)
    assert bad["ok"] is False
    assert "hero" in "; ".join(bad["errors"])
    strings = [{"a": "flyer", "b": "nope"}]
    bad = evidence_wall_plan(_evidence_wall_lines(),
                             _evidence_wall_items(), strings,
                             duration_s=7.45)
    assert bad["ok"] is False
    assert "endpoint" in "; ".join(bad["errors"])
    years = copy.deepcopy(_evidence_wall_items())
    for item in years:
        if item["id"] == "kitty":
            item["year"] = 1900
    bad = evidence_wall_plan(_evidence_wall_lines(), years,
                             _evidence_wall_strings(),
                             duration_s=7.45)
    assert bad["ok"] is False
    assert "chronological" in "; ".join(bad["errors"])
    word = copy.deepcopy(_evidence_wall_lines())
    word[0]["marks"] = [{"word": "airplane", "kind": "circle",
                        "item": "flyer"}]
    bad = evidence_wall_plan(word, _evidence_wall_items(),
                             _evidence_wall_strings(),
                             duration_s=7.45)
    assert bad["ok"] is False
    assert "not spoken" in "; ".join(bad["errors"])
    counter = copy.deepcopy(_evidence_wall_lines())
    counter[1]["marks"] = [{"word": "twelve",
                           "kind": "counter", "item": "flyer",
                           "value": 12}]
    bad = evidence_wall_plan(counter, _evidence_wall_items(),
                             _evidence_wall_strings(),
                             duration_s=7.45)
    assert bad["ok"] is False
    assert "counter" in "; ".join(bad["errors"])
    highlight = copy.deepcopy(_evidence_wall_lines())
    highlight[0]["marks"] = [{"word": "brothers",
                             "kind": "highlight",
                             "item": "flyer"}]
    bad = evidence_wall_plan(highlight, _evidence_wall_items(),
                             _evidence_wall_strings(),
                             duration_s=7.45)
    assert bad["ok"] is False
    assert "highlight" in "; ".join(bad["errors"])
    off = copy.deepcopy(_evidence_wall_items())
    off[1]["x"] = 0.9
    bad = evidence_wall_plan(_evidence_wall_lines(), off,
                             _evidence_wall_strings(),
                             duration_s=7.45)
    assert bad["ok"] is False
    assert "off the wall" in "; ".join(bad["errors"])
    gap = copy.deepcopy(_evidence_wall_lines())
    gap[1]["t0"] = 3.1
    bad = evidence_wall_plan(gap, _evidence_wall_items(),
                             _evidence_wall_strings(),
                             duration_s=7.45)
    assert bad["ok"] is False
    assert "no gaps" in "; ".join(bad["errors"])
    fast = [dict(_evidence_wall_lines()[0], t1=1.5),
            dict(_evidence_wall_lines()[1], t0=1.5, t1=5.0),
            dict(_evidence_wall_lines()[2], t0=5.0, t1=7.0)]
    bad = evidence_wall_plan(fast, _evidence_wall_items(),
                             _evidence_wall_strings(),
                             duration_s=7.45)
    assert bad["ok"] is False
    assert "words/s" in "; ".join(bad["errors"])
    low_caption = copy.deepcopy(_evidence_wall_lines())
    low_caption[0]["caption"]["y"] = 0.50
    bad = evidence_wall_plan(low_caption,
                             _evidence_wall_items(),
                             _evidence_wall_strings(),
                             duration_s=7.45)
    assert bad["ok"] is False
    assert "top paper margin" in "; ".join(bad["errors"])
    dup = copy.deepcopy(_evidence_wall_items())
    dup.append(dict(dup[0]))
    bad = evidence_wall_plan(_evidence_wall_lines(), dup,
                             _evidence_wall_strings(),
                             duration_s=7.45)
    assert bad["ok"] is False
    assert "duplicate" in "; ".join(bad["errors"])


def test_evidence_wall_frame_deterministic_and_moving():
    """An evidence-wall frame is deterministic and moves.

    The same instant draws the same pixels twice; the frame
    at 0.2 s (cover) differs from the frame at 6.9 s (the
    third shot settled), and the settled second shot differs
    from the settled third. The hero's sky reads at full
    brightness (the spotlight is centred on it) while the
    wall corner reads dimmed; the pen circle's top arc is
    the pen red; at 4.0 s the counter shows gold "12"
    (thousands of gold pixels in the counter's region); the
    stamp is hidden before its word and popped after it.
    The film's last frame is the still: the frame at the
    duration equals the frame one frame earlier. The frame
    is a 540x960 uint8 image.
    """
    import hashlib

    import numpy as np

    from film_pipeline import (_ew_stamp_pop,
                               draw_evidence_wall_frame,
                               evidence_wall_frame_hash,
                               evidence_wall_plan)

    plan = evidence_wall_plan(_evidence_wall_lines(),
                              _evidence_wall_items(),
                              _evidence_wall_strings(),
                              duration_s=7.45)
    assert plan["ok"], plan["errors"]
    frame = draw_evidence_wall_frame(plan, 1.5)
    assert frame.shape == (960, 540, 3)
    assert str(frame.dtype) == "uint8"
    assert evidence_wall_frame_hash(plan, 1.5) \
        == evidence_wall_frame_hash(plan, 1.5)
    assert evidence_wall_frame_hash(plan, 0.2) \
        != evidence_wall_frame_hash(plan, 6.9)
    assert evidence_wall_frame_hash(plan, 4.9) \
        != evidence_wall_frame_hash(plan, 6.9)
    assert tuple(frame[468, 270]) == (126, 146, 168)
    assert tuple(frame[5, 5]) == (148, 117, 78)
    assert tuple(frame[280, 270]) == (178, 52, 40)
    counter = draw_evidence_wall_frame(plan, 4.0)
    gold = np.array([176, 124, 20])
    region = counter[330:630, 40:500]
    assert int((region == gold).all(axis=2).sum()) > 1000
    visible, pop = _ew_stamp_pop(plan, "verified", 5.7)
    assert visible is False
    assert pop == 1.0
    visible, pop = _ew_stamp_pop(plan, "verified", 5.85)
    assert visible is True
    assert pop > 1.0
    last = draw_evidence_wall_frame(plan, 7.45)
    one_before = draw_evidence_wall_frame(plan, 7.45 - 1 / 24)
    crop = lambda arr: hashlib.sha256(
        arr[150:900].tobytes()).hexdigest()
    assert crop(last) == crop(one_before)


def test_evidence_wall_render_end_to_end():
    """An evidence-wall reel renders, refuses tampering and overwrites.

    The 7.45 s fixture renders 179 frames with a deterministic
    mid-frame hash; the manifest carries the fingerprint, the
    3 shots, the 7 items, the 3 strings and the counter roll;
    a plan with a changed word is refused as a mismatch;
    rendering again without overwrite is refused. A 2 s
    window renders 48 frames first.
    """
    import copy
    import hashlib
    import json
    import os
    import tempfile

    from film_pipeline import (evidence_wall_plan,
                               render_evidence_wall_reel)

    plan = evidence_wall_plan(_evidence_wall_lines(),
                              _evidence_wall_items(),
                              _evidence_wall_strings(),
                              duration_s=7.45)
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "evidence_wall")
        window = render_evidence_wall_reel(
            plan, out_dir, filename="window.mp4",
            t0=0.0, t1=2.0, overwrite=True)
        assert window["frames"] == 48
        assert window["duration"] == 2.0
        rep = render_evidence_wall_reel(plan, out_dir,
                                        overwrite=True)
        assert rep["ok"]
        assert rep["frames"] == 179
        assert rep["duration"] == 7.45
        assert rep["deterministic"] is True
        assert rep["shot_count"] == 3
        assert rep["item_count"] == 7
        assert rep["string_count"] == 3
        assert rep["look"] == "cork"
        assert rep["title"] == "Twelve seconds"
        assert os.path.exists(rep["out_mp4"])
        with open(rep["evidence_wall_json"],
                  encoding="utf-8") as fh:
            manifest = json.load(fh)
        assert manifest["fingerprint"] == plan["fingerprint"]
        assert manifest["shots"] == json.loads(
            json.dumps(plan["shots"]))
        assert manifest["items"] == json.loads(
            json.dumps(plan["items"]))
        assert manifest["counter_rolls"] == [
            {"item": "seconds", "land_t": 3.75,
             "value_from": 0, "value_to": 12.0}]
        file_digest = hashlib.sha256()
        with open(rep["evidence_wall_json"], "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                file_digest.update(chunk)
        assert rep["evidence_wall_json_sha256"] \
            == file_digest.hexdigest()
        tampered = copy.deepcopy(plan)
        tampered["shots"][0]["text"] = "Two sisters built a kite"
        try:
            render_evidence_wall_reel(tampered, out_dir,
                                      overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
        else:
            raise AssertionError("tampered wall rendered")
        try:
            render_evidence_wall_reel(plan, out_dir,
                                      overwrite=False)
        except ValueError as exc:
            assert "exists" in str(exc)
        else:
            raise AssertionError("overwrite without flag rendered")


def _painting_reveal_painting():
    """A morning landscape: sun, hill, tree, bird.

    Strokes are listed hill-first and washes canopy-first
    on purpose, so the plan's top-first / order sorting is
    actually exercised. Three lines, 17 words, 7.45 s.
    """
    sun = [(150, 150), (138, 178), (110, 190), (82, 178),
           (70, 150), (82, 122), (110, 110), (138, 122)]
    return {
        "lines": [
            {"text": "A pencil draws the morning hills"},
            {"text": "Colour rises from the valley floor"},
            {"text": "The painting wakes and breathes"}],
        "strokes": [
            {"points": [[40, 700], [180, 600], [320, 680],
                        [500, 600]], "width": 3},
            {"points": [[x, y] for x, y in sun], "width": 3},
            {"points": [[400, 650], [400, 520]], "width": 4},
            {"points": [[300, 250], [320, 270], [340, 250]],
             "width": 3}],
        "washes": [
            {"kind": "ellipse", "rect": [350, 430, 470, 540],
             "fill": (70, 140, 80), "order": 3},
            {"kind": "rect", "rect": [0, 0, 540, 500],
             "fill": (173, 216, 230), "order": 0},
            {"kind": "ellipse", "rect": [70, 110, 150, 190],
             "fill": (250, 210, 90), "order": 2},
            {"kind": "polygon",
             "points": [[0, 700], [180, 600], [360, 680],
                        [540, 600], [540, 960], [0, 960]],
             "fill": (120, 180, 110), "order": 1}],
        "living": [
            {"kind": "sway",
             "shape": {"kind": "ellipse",
                       "rect": [350, 430, 470, 540],
                       "fill": (70, 140, 80)},
             "amplitude": 6.0, "period_s": 2.0},
            {"kind": "shimmer",
             "shape": {"kind": "ellipse",
                       "rect": [70, 110, 150, 190],
                       "fill": (250, 210, 90)},
             "amplitude": 0.0, "period_s": 1.5}],
    }


def _pr_box(frame, cx, cy, r=2):
    """Mean RGB + darkest channel-sum of a small box."""
    box = frame[cy - r:cy + r + 1, cx - r:cx + r + 1]
    flat = box.reshape(-1, 3)
    return (tuple(int(v) for v in flat.mean(axis=0)),
            int(flat.sum(axis=1).min()))


def test_painting_reveal_plan_ok_and_fingerprint():
    """A painting-reveal plan phases pencil, colour, dissolve,
    living -- and fingerprints its inputs.

    17 words over a 6.0 s story speak at 2.833333 w/s; the
    phases are pencil [1.0, 3.1], colour [3.1, 5.2],
    dissolve [5.2, 6.1], living [6.1, 7.0]. Strokes sort
    top-first (sun, bird, trunk, hill) whatever order they
    were listed in, each island drawing over 0.525 s and
    dissolving over 0.225 s; washes sort by order (sky,
    hill, sun, canopy) and rise over staggered 1.05 s
    windows. Captions wrap into two lines. The same
    painting plans the same fingerprint twice; a different
    seed or look plans a different one.
    """
    from film_pipeline import painting_reveal_plan

    plan = painting_reveal_plan(_painting_reveal_painting(),
                                duration_s=7.45)
    assert plan["ok"], plan["errors"]
    assert plan["shot_count"] == 3
    assert plan["line_count"] == 3
    assert plan["stroke_count"] == 4
    assert plan["wash_count"] == 4
    assert plan["living_count"] == 2
    assert plan["total_frames"] == 179
    assert plan["pace_wps"] == 2.833333
    assert plan["phases"] == {"pencil": [1.0, 3.1],
                              "colour": [3.1, 5.2],
                              "dissolve": [5.2, 6.1],
                              "living": [6.1, 7.0]}
    assert plan["shots"][0]["t0"] == 1.0
    assert plan["shots"][0]["t1"] == 3.117647
    assert plan["shots"][1]["t0"] == 3.117647
    assert plan["shots"][1]["t1"] == 5.235294
    assert plan["shots"][2]["t0"] == 5.235294
    assert plan["shots"][2]["t1"] == 7.0
    assert plan["shots"][0]["caption_lines"] == [[0, 4],
                                                 [5, 5]]
    assert plan["shots"][1]["caption_lines"] == [[0, 4],
                                                 [5, 5]]
    assert plan["shots"][2]["caption_lines"] == [[0, 3],
                                                 [4, 4]]
    assert plan["shots"][0]["word_times"][0] == {
        "word": "A", "t0": 1.0, "t1": 1.352941}
    assert plan["shots"][0]["word_times"][5] == {
        "word": "hills", "t0": 2.764706, "t1": 3.117647}
    assert [s["index"] for s in plan["strokes"]] == [1, 3, 2, 0]
    assert plan["strokes"][0]["reveal_t0"] == 1.0
    assert plan["strokes"][0]["reveal_t1"] == 1.525
    assert plan["strokes"][0]["dissolve_t0"] == 5.2
    assert plan["strokes"][0]["dissolve_t1"] == 5.425
    assert plan["strokes"][3]["reveal_t0"] == 2.575
    assert plan["strokes"][3]["reveal_t1"] == 3.1
    assert plan["strokes"][3]["dissolve_t0"] == 5.875
    assert plan["strokes"][3]["dissolve_t1"] == 6.1
    assert [w["index"] for w in plan["washes"]] == [1, 3, 2, 0]
    assert plan["washes"][0]["rise_t0"] == 3.1
    assert plan["washes"][0]["rise_t1"] == 4.15
    assert plan["washes"][3]["rise_t0"] == 3.8875
    assert plan["washes"][3]["rise_t1"] == 4.9375
    assert [lv["kind"] for lv in plan["living"]] == [
        "sway", "shimmer"]
    assert plan["living"][0]["phase"] != plan["living"][1]["phase"]
    again = painting_reveal_plan(_painting_reveal_painting(),
                                 duration_s=7.45)
    assert again["fingerprint"] == plan["fingerprint"]
    other = painting_reveal_plan(_painting_reveal_painting(),
                                 duration_s=7.45, seed=8)
    assert other["fingerprint"] != plan["fingerprint"]
    night = painting_reveal_plan(_painting_reveal_painting(),
                                 duration_s=7.45,
                                 look="canvas")
    assert night["ok"], night["errors"]
    assert night["fingerprint"] != plan["fingerprint"]


def test_painting_reveal_plan_refusals():
    """A painting-reveal plan refuses bad geometry, bad
    timing and bad phases instead of rendering them."""
    import copy

    from film_pipeline import painting_reveal_plan

    def bad(mutate, **kw):
        p = _painting_reveal_painting()
        mutate(p)
        return painting_reveal_plan(p, duration_s=7.45, **kw)

    assert painting_reveal_plan("not a dict")["ok"] is False
    assert painting_reveal_plan(
        _painting_reveal_painting(), duration_s=7.45,
        fps=0)["ok"] is False
    assert painting_reveal_plan(
        _painting_reveal_painting(), duration_s=7.45,
        width=200)["ok"] is False
    assert painting_reveal_plan(
        _painting_reveal_painting(), duration_s=0)["ok"] is False
    assert painting_reveal_plan(
        _painting_reveal_painting(), duration_s=7.45,
        look="oil")["ok"] is False
    assert painting_reveal_plan(
        _painting_reveal_painting(), duration_s=7.45,
        pencil_frac=0.4, colour_frac=0.4,
        dissolve_frac=0.4)["ok"] is False
    assert painting_reveal_plan(
        _painting_reveal_painting(), duration_s=7.45,
        zoom_end=1.5)["ok"] is False
    assert bad(lambda p: p.update(lines=[]))["ok"] is False
    assert bad(lambda p: p["lines"].__setitem__(
        0, {"text": "  "}))["ok"] is False
    # 17 words over an 18.55 s story mumble; over a 1.55 s
    # story they rush.
    assert painting_reveal_plan(
        _painting_reveal_painting(),
        duration_s=20.0)["ok"] is False
    assert painting_reveal_plan(
        _painting_reveal_painting(),
        duration_s=3.0)["ok"] is False
    assert bad(lambda p: p["strokes"].__setitem__(
        0, {"points": [[10, 10]], "width": 2}))["ok"] is False
    assert bad(lambda p: p["strokes"][0]["points"].__setitem__(
        0, [600, 700]))["ok"] is False
    assert bad(lambda p: p["washes"].__setitem__(
        0, {"kind": "triangle", "rect": [0, 0, 10, 10],
            "fill": (1, 2, 3), "order": 0}))["ok"] is False
    assert bad(lambda p: p["washes"][1].__setitem__(
        "rect", [100, 100, 50, 200]))["ok"] is False
    assert bad(lambda p: p["living"].__setitem__(
        0, {"kind": "spin",
            "shape": {"kind": "rect", "rect": [0, 0, 10, 10],
                      "fill": (1, 2, 3)},
            "amplitude": 1.0, "period_s": 1.0}))["ok"] is False
    assert bad(lambda p: p["living"][0].__setitem__(
        "amplitude", 50.0))["ok"] is False
    # A 17-word line at 270 px wide needs more than two
    # caption lines.
    tiny = {"lines": [{"text": "A very long line of many "
                               "small words that keeps going "
                               "on and on and on"}],
            "strokes": [{"points": [[10, 100], [50, 120]],
                         "width": 2}],
            "washes": [{"kind": "rect", "rect": [0, 0, 270, 400],
                        "fill": (173, 216, 230), "order": 0}]}
    assert painting_reveal_plan(
        tiny, duration_s=7.45, width=270)["ok"] is False


def test_painting_reveal_frame_deterministic_and_moving():
    """A painting-reveal frame is deterministic, and the
    painting really changes phase by phase.

    The sky box is still paper at 3.5 s and sky blue at
    4.5 s; the sun box holds dark pencil at 2.0 s, yellow
    wash at 4.5 s and no pencil at all at 6.5 s; the hill
    box is green at 4.5 s. The living phase moves (6.5 s
    against 6.9 s) and the push-in zooms from 1.0x to
    1.12x across it.
    """
    from film_pipeline import (_pr_zoom,
                               draw_painting_reveal_frame,
                               painting_reveal_frame_hash,
                               painting_reveal_plan)

    plan = painting_reveal_plan(_painting_reveal_painting(),
                                duration_s=7.45)
    assert plan["ok"], plan["errors"]
    a = draw_painting_reveal_frame(plan, 4.0)
    b = draw_painting_reveal_frame(plan, 4.0)
    assert a.tobytes() == b.tobytes()
    assert a.shape == (960, 540, 3)
    assert str(a.dtype) == "uint8"
    assert painting_reveal_frame_hash(plan, 4.0) \
        == painting_reveal_frame_hash(plan, 4.0)
    sky_early, _ = _pr_box(
        draw_painting_reveal_frame(plan, 3.5), 270, 200)
    assert sky_early[0] > 240, sky_early
    sky = draw_painting_reveal_frame(plan, 4.5)
    sky_late, _ = _pr_box(sky, 270, 200)
    assert sky_late[0] < 190 and sky_late[1] > 200, sky_late
    pencil = draw_painting_reveal_frame(plan, 2.0)
    _, pencil_dark = _pr_box(pencil, 144, 164)
    # A pure pencil pixel sums to 58 + 52 + 48 = 158.
    assert pencil_dark < 200, pencil_dark
    yellow, _ = _pr_box(
        draw_painting_reveal_frame(plan, 4.5), 110, 150)
    assert yellow[0] > 230 and 180 < yellow[1] < 230, yellow
    dissolved = draw_painting_reveal_frame(plan, 6.5)
    _, dissolved_dark = _pr_box(dissolved, 144, 164)
    # No pencil left: the darkest pixel in the box is sky
    # blue (173 + 216 + 230 = 619) or brighter.
    assert dissolved_dark > 400, dissolved_dark
    hill, _ = _pr_box(
        draw_painting_reveal_frame(plan, 4.5), 270, 800)
    assert hill[0] < 140 and hill[1] > 160, hill
    assert draw_painting_reveal_frame(plan, 0.5).tobytes() \
        != draw_painting_reveal_frame(plan, 2.0).tobytes()
    assert draw_painting_reveal_frame(plan, 6.5).tobytes() \
        != draw_painting_reveal_frame(plan, 6.9).tobytes()
    assert _pr_zoom(plan, 1.0) == 1.0
    assert _pr_zoom(plan, 7.0) == 1.12
    assert 1.0 < _pr_zoom(plan, 6.5) < 1.12


def test_painting_reveal_render_end_to_end():
    """A painting-reveal reel renders, refuses tampering
    and overwrites.

    The 7.45 s fixture renders 179 frames with a
    deterministic mid-frame hash; the manifest carries the
    fingerprint, the 3 shots, the 4 strokes, the 4 washes
    and the 2 living shapes; a plan with a changed word is
    refused as a mismatch; rendering again without
    overwrite is refused. A 2 s window renders 48 frames
    first.
    """
    import copy
    import hashlib
    import json
    import os
    import tempfile

    from film_pipeline import (painting_reveal_plan,
                               render_painting_reveal_reel)

    plan = painting_reveal_plan(_painting_reveal_painting(),
                                duration_s=7.45)
    assert plan["ok"], plan["errors"]
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = os.path.join(tmp, "painting_reveal")
        window = render_painting_reveal_reel(
            plan, out_dir, filename="window.mp4",
            t0=0.0, t1=2.0, overwrite=True)
        assert window["frames"] == 48
        assert window["duration"] == 2.0
        rep = render_painting_reveal_reel(plan, out_dir,
                                          overwrite=True)
        assert rep["ok"]
        assert rep["frames"] == 179
        assert rep["duration"] == 7.45
        assert rep["deterministic"] is True
        assert rep["shot_count"] == 3
        assert rep["stroke_count"] == 4
        assert rep["wash_count"] == 4
        assert rep["living_count"] == 2
        assert rep["look"] == "paper"
        assert rep["title"] == "A morning in the hills"
        assert os.path.exists(rep["out_mp4"])
        with open(rep["painting_reveal_json"],
                  encoding="utf-8") as fh:
            manifest = json.load(fh)
        assert manifest["fingerprint"] == plan["fingerprint"]
        assert manifest["shots"] == json.loads(
            json.dumps(plan["shots"]))
        assert manifest["strokes"] == json.loads(
            json.dumps(plan["strokes"]))
        assert manifest["phases"] == {"pencil": [1.0, 3.1],
                                      "colour": [3.1, 5.2],
                                      "dissolve": [5.2, 6.1],
                                      "living": [6.1, 7.0]}
        file_digest = hashlib.sha256()
        with open(rep["painting_reveal_json"], "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                file_digest.update(chunk)
        assert rep["painting_reveal_json_sha256"] \
            == file_digest.hexdigest()
        tampered = copy.deepcopy(plan)
        tampered["shots"][0]["text"] = "Two sisters built a kite"
        try:
            render_painting_reveal_reel(tampered, out_dir,
                                        overwrite=True)
        except ValueError as exc:
            assert "mismatch" in str(exc)
        else:
            raise AssertionError("tampered painting rendered")
        try:
            render_painting_reveal_reel(plan, out_dir,
                                        overwrite=False)
        except ValueError as exc:
            assert "exists" in str(exc)
        else:
            raise AssertionError("overwrite without flag rendered")


def test_smoothstep_single_canonical():
    # Audit 2026-12-07: four byte-identical smoothstep copies merged into
    # one _smoothstep; the old section names must not come back.
    import film_pipeline
    assert film_pipeline._smoothstep(0.0) == 0.0
    assert film_pipeline._smoothstep(0.5) == 0.5
    assert film_pipeline._smoothstep(1.0) == 1.0
    assert film_pipeline._smoothstep(-2.0) == 0.0
    assert film_pipeline._smoothstep(3.0) == 1.0
    for gone in ("_walkthrough_smoothstep", "_doodle_smoothstep",
                 "_ew_smoothstep", "_pr_smoothstep"):
        assert not hasattr(film_pipeline, gone), gone


def _acme_brief(**overrides):
    brief = {"id": "acme-walkthrough", "mode": "narrated-devrel",
             "audience": "developers",
             "message": "Acme syncs your work in one click, even offline.",
             "cta": {"title": "Try Acme free",
                     "url": "https://example.invalid/acme"},
             "duration_target_seconds": 24,
             "brand": {"name": "Acme",
                       "tokens": {"primary": "#0f172a",
                                  "accent": "#14b8a6",
                                  "paper": "#f8fafc"}},
             "capture": {"url": "https://example.invalid/acme",
                         "viewport": "1280x720"},
             "beats": [{"label": "Acme dashboard opens", "at_seconds": 0.0,
                        "kind": "visual"},
                       {"label": "Sync in one click", "at_seconds": 3.0},
                       {"label": "Works offline", "at_seconds": 9.0},
                       {"label": "Try Acme free", "at_seconds": 18.0}],
             "approved_claims": ["Acme syncs in one click",
                                 "Acme works offline", "Try Acme free"],
             "outputs": [{"name": "master", "width": 1080,
                          "height": 1920, "fps": 30}],
             "audio": {"music": "corporate", "narration": "leah",
                       "subtitles": ["en", "es"]}}
    brief.update(overrides)
    return brief


def test_brief_manifest_plan_ok():
    plan = brief_manifest_plan(_acme_brief())
    assert plan["ok"] is True and plan["errors"] == []
    direction = plan["direction"]
    assert direction["id"] == "acme-walkthrough"
    assert direction["mode"] == "narrated-devrel"
    assert direction["idea"] == direction["message"]
    assert direction["palette"] == ["#0f172a", "#14b8a6", "#f8fafc"]
    assert [(s["shot"], s["start_seconds"], s["duration_seconds"])
            for s in direction["shots"]] == [
        ("s01", 0.0, 3.0), ("s02", 3.0, 6.0),
        ("s03", 9.0, 9.0), ("s04", 18.0, 6.0)]
    assert [s["stage"] for s in plan["stages"]] == [
        "brief", "explore", "brand", "capture", "compose", "layers",
        "render", "qa", "thumbnail"]
    # One inspectable artifact per stage; narrated mode mixes audio.
    assert plan["stages"][5]["artifact"] == "audio_mix.wav"
    assert plan["claims"]["ok"] is True
    assert plan["claims"]["covered_claims"] == [
        "Acme syncs in one click", "Acme works offline", "Try Acme free"]


def test_brief_manifest_plan_silent_track_first():
    brief = _acme_brief(mode="silent-demo")
    brief["audio"] = {"music": "", "narration": "", "subtitles": []}
    plan = brief_manifest_plan(brief)
    assert plan["ok"] is True
    layers = [s for s in plan["stages"] if s["stage"] == "layers"][0]
    assert layers["artifact"] == "silent.wav"
    assert layers["produces"] == "silent.wav"


def test_brief_manifest_plan_refusals():
    base = _acme_brief()
    cases = [
        ("bad mode", {"mode": "live"}),
        ("missing message", {"message": "  "}),
        ("missing brand", {"brand": {}}),
        ("no beats", {"beats": []}),
        ("beat out of order",
         {"beats": [{"label": "Sync in one click", "at_seconds": 3.0},
                    {"label": "Acme dashboard opens", "at_seconds": 0.0}]}),
        ("beat past duration",
         {"beats": [{"label": "Acme dashboard opens", "at_seconds": 0.0},
                    {"label": "Try Acme free", "at_seconds": 24.0}]}),
        ("duration too short", {"duration_target_seconds": 1}),
        ("promo without cta",
         {"mode": "promo", "cta": {}}),
        ("narrated without narration",
         {"audio": {"music": "corporate", "narration": "",
                    "subtitles": []}}),
        ("empty id", {"id": ""}),
    ]
    for name, override in cases:
        plan = brief_manifest_plan(_acme_brief(**override))
        assert plan["ok"] is False, name
        assert plan["errors"], name
        assert plan["direction"] == {} and plan["stages"] == [], name


def test_brief_claims_check_findings():
    # Claim never stated anywhere + beat stating nothing approved.
    brief = _acme_brief(
        message="Acme syncs your work in one click.",
        beats=[{"label": "The sky is blue", "at_seconds": 0.0},
               {"label": "Sync in one click", "at_seconds": 3.0}],
        approved_claims=["Acme syncs in one click",
                         "Acme works offline"])
    check = brief_claims_check(brief)
    assert check["ok"] is False
    assert check["uncovered_claims"] == ["Acme works offline"]
    assert check["uncovered_beats"] == ["The sky is blue"]
    assert len(check["findings"]) == 2
    # A visual beat states nothing by design and is not flagged.
    brief["beats"].append({"label": "Logo sting", "at_seconds": 9.0,
                           "kind": "visual"})
    check = brief_claims_check(brief)
    assert check["uncovered_beats"] == ["The sky is blue"]
    # The full plan carries the same findings as errors.
    plan = brief_manifest_plan(brief)
    assert plan["ok"] is False
    assert any("never stated" in e for e in plan["errors"])
    assert any("states nothing" in e for e in plan["errors"])


def test_brief_manifest_plan_deterministic():
    import json
    first = brief_manifest_plan(_acme_brief())
    second = brief_manifest_plan(_acme_brief())
    assert json.dumps(first, sort_keys=True) == \
        json.dumps(second, sort_keys=True)
    assert BRIEF_MODES == ("silent-demo", "narrated-devrel", "promo")


# --- Relative-position diagram layout (reladraw model) ----------------

REL_GOOD = """# lyric-video pipeline
node idea "Idea"
node words "Words" right of idea (gap: tight)
node frames "Frames" right of words
node video "Video" below frames (gap: wide)
edge idea -> words "reads"
edge words -> frames "draws"
edge frames -> video "renders"
canvas 60 x 20"""

REL_BAD_OVERLAP = """node a "Alpha"
node b "Beta" right of a (gap: none)
node c "Gamma" right of a (gap: none)
edge a -> b
edge b -> c
canvas 40 x 20"""

REL_BAD_EDGE = """node a "Alpha"
node b "Beta" right of a (gap: none)
edge a -> a
canvas 8 x 6"""

REL_CROSS = """node a "A"
node b "B" right of a (gap: normal)
node c "C" below a (gap: normal)
node d "D" right of c (gap: normal)
edge a -> d
edge b -> c"""


def test_rel_layout_parse_statements():
    from film_pipeline import rel_layout_parse
    st = rel_layout_parse(REL_GOOD)
    assert st[0] == {"kind": "node", "id": "idea", "label": "Idea",
                     "relation": None, "other": None, "gap": None,
                     "shape": "rectangle", "line": 2}
    assert st[1]["relation"] == "right of" and st[1]["other"] == "idea"
    assert st[1]["gap"] == "tight"
    assert st[3]["relation"] == "below" and st[3]["gap"] == "wide"
    assert st[4] == {"kind": "edge", "from": "idea", "to": "words",
                     "label": "reads", "line": 6}
    assert st[-1] == {"kind": "canvas", "w": 60.0, "h": 20.0, "line": 9}
    assert rel_layout_parse("# only a comment\n\n") == []


def test_rel_layout_gap_words_and_px():
    from film_pipeline import (REL_BOX_HEIGHT_UNITS, REL_GAP_WORDS,
                               REL_UNIT_PX, rel_layout_plan)
    assert REL_UNIT_PX == 12
    assert REL_GAP_WORDS == {"none": 0, "tight": 2, "normal": 4,
                             "wide": 8}
    assert REL_BOX_HEIGHT_UNITS == 4
    plan = rel_layout_plan('node a "Idea"\n'
                           'node b "Words" right of a (gap: tight)')
    assert plan["nodes"]["a"]["h_px"] == 48  # 4 units * 12 px
    assert plan["nodes"]["b"]["x_px"] == (5 + 2) * 12
    assert plan["unit_px"] == 12


def test_rel_layout_resolve_positions():
    from film_pipeline import rel_layout_plan
    plan = rel_layout_plan(REL_GOOD)
    n = plan["nodes"]
    assert (n["idea"]["x"], n["idea"]["y"]) == (0.0, 0.0)
    assert n["words"]["x"] == n["idea"]["w"] + 2  # tight gap
    assert n["frames"]["x"] == n["words"]["x"] + n["words"]["w"] + 4
    assert n["video"]["y"] == n["frames"]["y"] + 4 + 8  # wide gap
    assert n["video"]["x"] == n["frames"]["x"]
    assert plan["edges"][0]["x1"] == n["idea"]["x"] + n["idea"]["w"] / 2.0
    assert plan["edges"][0]["x2"] == n["words"]["x"] + n["words"]["w"] / 2.0


def test_rel_layout_even_with_aligns_top():
    from film_pipeline import rel_layout_plan
    plan = rel_layout_plan('node a "Alpha"\n'
                           'node b "Beta" below a (gap: normal)\n'
                           'node c "Gamma" even with b')
    n = plan["nodes"]
    assert n["c"]["y"] == n["b"]["y"]
    assert n["c"]["x"] == n["b"]["x"] + n["b"]["w"] + 4


def test_rel_layout_shape_sizes():
    from film_pipeline import rel_layout_plan
    plan = rel_layout_plan('node a "Hi"\n'
                           'node b "Yo" right of a (shape: diamond)\n'
                           'node c "Yo" right of b (shape: triangle)')
    n = plan["nodes"]
    # diamond is twice the padded text each way
    assert n["b"]["w"] == 2 * n["a"]["w"] and n["b"]["h"] == 2 * n["a"]["h"]
    # triangle keeps the rectangle box; its text sits 1/3 from the base
    assert (n["c"]["w"], n["c"]["h"]) == (n["a"]["w"], n["a"]["h"])
    assert n["c"]["shape"] == "triangle"


def test_rel_layout_rejects_negative_gap():
    from film_pipeline import rel_layout_plan
    try:
        rel_layout_plan('node a "A"\n'
                        'node b "B" right of a (gap: -4)')
    except ValueError as err:
        assert "opposite direction" in str(err)
    else:
        raise AssertionError("negative gap must be refused")


def test_rel_layout_rejects_unknowns():
    from film_pipeline import rel_layout_plan
    cases = [
        ('node a "A"\nnode b "B" right of missing',
         "unknown node"),
        ('node a "A"\nnode b "B" right of a (shape: star)',
         "unknown shape"),
        ('node a "A"\nnode b "B" beside a', "unknown relation"),
        ('node a "A"\nnode b "B" right of a (gap: huge)',
         "unknown gap word"),
    ]
    for text, needle in cases:
        try:
            rel_layout_plan(text)
        except ValueError as err:
            assert needle in str(err), (needle, str(err))
        else:
            raise AssertionError(f"{text!r} must be refused")


def test_rel_layout_rejects_cycle_and_duplicates():
    from film_pipeline import rel_layout_plan
    for text in (
        'node a "A" right of b\nnode b "B" right of a',
        'node a "A"\nnode a "A2"',
        'node a "A"\nnode b "B"\nnode c "C" right of a',
    ):
        try:
            rel_layout_plan(text)
        except ValueError:
            pass
        else:
            raise AssertionError(f"{text!r} must be refused")


def test_rel_layout_deterministic_and_dict_input():
    from film_pipeline import rel_layout_plan
    first = rel_layout_plan(REL_GOOD)
    assert rel_layout_plan(REL_GOOD)["nodes"] == first["nodes"]
    dicts = [{"kind": "node", "id": "a", "label": "Alpha",
              "relation": None, "other": None, "gap": None,
              "shape": "rectangle", "line": 1},
             {"kind": "node", "id": "b", "label": "Beta",
              "relation": "right of", "other": "a", "gap": "tight",
              "shape": "rectangle", "line": 2}]
    plan = rel_layout_plan(dicts)
    assert plan["nodes"]["b"]["x"] == plan["nodes"]["a"]["w"] + 2


def test_rel_layout_check_overlap_kinds():
    from film_pipeline import rel_layout_check, rel_layout_plan
    result = rel_layout_check(rel_layout_plan(REL_BAD_OVERLAP))
    assert result["ok"] is False
    kinds = {f["kind"] for f in result["findings"]}
    assert {"node-overlap", "text-overlap",
            "edge-node-overlap"} <= kinds
    overlap = next(f for f in result["findings"]
                   if f["kind"] == "node-overlap")
    assert overlap["severity"] == "error"
    assert overlap["amount_units"] == 5 * 4  # 5 wide, 4 tall
    assert overlap["ways"]  # findings list ways, never choose one
    assert result["errors"] == 3


def test_rel_layout_check_overflow_and_no_length():
    from film_pipeline import rel_layout_check, rel_layout_plan
    result = rel_layout_check(rel_layout_plan(REL_BAD_EDGE))
    kinds = {f["kind"] for f in result["findings"]}
    assert {"node-overflow", "edge-no-length"} <= kinds
    overflow = next(f for f in result["findings"]
                    if f["kind"] == "node-overflow")
    assert overflow["amount_units"] == 3  # node b ends at 11, canvas 8
    assert "diagram.reladraw:3:" in next(
        f["message"] for f in result["findings"]
        if f["kind"] == "edge-no-length")


def test_rel_layout_check_text_overflow():
    from film_pipeline import rel_layout_check, rel_layout_plan
    plan = rel_layout_plan([{"kind": "node", "id": "a",
                             "label": "Long label here",
                             "relation": None, "other": None,
                             "gap": None, "shape": "rectangle",
                             "line": 1, "w_units": 2}])
    result = rel_layout_check(plan)
    assert any(f["kind"] == "text-overflow"
               for f in result["findings"])


def test_rel_layout_check_crossings_modes():
    from film_pipeline import rel_layout_check, rel_layout_plan
    for mode, expected in (("off", 0), ("warn", 1), ("strict", 1)):
        result = rel_layout_check(rel_layout_plan(REL_CROSS,
                                                  crossings=mode))
        hits = [f for f in result["findings"]
                if f["kind"] == "edge-crossings"]
        assert len(hits) == expected, (mode, hits)
        if hits:
            assert hits[0]["severity"] == (
                "warning" if mode == "warn" else "error")


def test_rel_layout_check_crowded_ends():
    from film_pipeline import rel_layout_check, rel_layout_plan
    # Both edges leave node a through the same right-border point:
    # q sits straight behind p, so the two line ends coincide.
    plan = rel_layout_plan('node a "Alpha"\n'
                           'node p "P" right of a (gap: none)\n'
                           'node q "Q" right of p (gap: none)\n'
                           'edge a -> p\nedge a -> q')
    result = rel_layout_check(plan)
    hits = [f for f in result["findings"]
            if f["kind"] == "crowded-edge-ends"]
    assert hits
    assert hits[0]["severity"] == "warning"
    assert hits[0]["amount_units"] == 0.0
    assert "1/3 unit" in hits[0]["message"]


def test_rel_layout_report_text():
    from film_pipeline import (rel_layout_plan, rel_layout_report,
                               rel_layout_text)
    good = rel_layout_plan(REL_GOOD)
    assert rel_layout_report(good)["passed"] is True
    assert "No findings" in rel_layout_text(good)
    assert "12 px" in rel_layout_text(good)
    bad = rel_layout_report(rel_layout_plan(REL_BAD_OVERLAP))
    assert bad["passed"] is False and bad["errors"] > 0
    assert bad["nodes"]["a"]["x_px"] == 0.0

# --- State-machine step-through replay (visual-explainer model) ------

def _replay_states():
    return [{"id": s, "label": s} for s in
            ("queued", "fetching", "beats", "frames", "captions", "mux",
             "qa", "published")]


def _replay_events():
    return [
        {"from": "queued", "to": "fetching",
         "what": "the job is fetched",
         "why": "the queue hands it to a worker",
         "guard": "queue.ts:112", "token": "job"},
        {"from": "fetching", "to": "beats",
         "what": "beats are detected",
         "why": "the cut needs the tempo first",
         "guard": "beat_sync.py:88", "token": "job"},
        {"from": "beats", "to": "frames",
         "what": "frames are drawn",
         "why": "every beat gets its picture",
         "guard": "film_pipeline.py:214", "token": "clip"},
        {"from": "frames", "to": "captions",
         "what": "captions are timed",
         "why": "words must land on the beat",
         "guard": "beat_sync.py:301", "token": "clip"},
        {"from": "captions", "to": "mux",
         "what": "sound is muxed",
         "why": "the reel needs its voice",
         "guard": "film_export.py:167", "token": "reel"},
        {"from": "mux", "to": "qa",
         "what": "the reel is checked",
         "why": "a bad frame must not ship",
         "guard": "film_check.py:240", "token": "reel"},
        {"from": "qa", "to": "published",
         "what": "the reel ships",
         "why": "every check passed",
         "guard": "film_check.py:512", "token": "reel"},
    ]


def _replay_refuses(needle, fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except ValueError as err:
        assert needle in str(err), (needle, str(err))
    else:
        raise AssertionError("expected ValueError with %r" % needle)


def test_state_replay_plan_timing():
    from film_pipeline import (REPLAY_CAPTION_MIN_S,
                               REPLAY_CAPTION_WPS, REPLAY_MAX_EVENTS,
                               REPLAY_MIN_EVENTS, REPLAY_SETTLE_S,
                               REPLAY_TOKEN_BURST_MS,
                               REPLAY_TOKEN_R, REPLAY_TOKEN_RUN_MS,
                               state_replay_plan)
    assert (REPLAY_MIN_EVENTS, REPLAY_MAX_EVENTS) == (6, 12)
    assert REPLAY_TOKEN_RUN_MS == 900
    assert REPLAY_TOKEN_BURST_MS == 150
    assert REPLAY_TOKEN_R == 5
    assert REPLAY_CAPTION_WPS == 2.5
    assert REPLAY_CAPTION_MIN_S == 1.5
    assert REPLAY_SETTLE_S == 1.5
    plan = state_replay_plan(_replay_states(), _replay_events())
    assert plan["kind"] == "state_replay"
    assert plan["autoplay"] is False
    assert len(plan["events"]) == 7 and len(plan["states"]) == 8
    start = 0.0
    for ev in plan["events"]:
        words = len(ev["caption"].split())
        assert ev["words"] == words
        assert ev["duration_s"] == max(1.5, words / 2.5, 1.5)
        assert ev["start_s"] == start
        assert ev["token_run_s"] == 0.9
        assert ev["caption"].startswith(ev["what"])
        assert "because" in ev["caption"] and ev["guard"] in ev["caption"]
        start += ev["duration_s"]
    assert plan["total_s"] == start
    assert plan["events"][0]["n"] == 1


def test_state_replay_rejects_few_and_many_events():
    from film_pipeline import state_replay_plan
    _replay_refuses("too few", state_replay_plan,
                    _replay_states(), _replay_events()[:5])
    many = _replay_events()
    states = _replay_states()
    for i in range(6):
        many.append({"from": "published", "to": "queued",
                     "what": "loop %d runs" % i,
                     "why": "the reel loops",
                     "guard": "film_export.py:1", "token": "reel"})
        many.append({"from": "queued", "to": "published",
                     "what": "loop back %d" % i,
                     "why": "the reel loops",
                     "guard": "film_export.py:1", "token": "reel"})
    _replay_refuses("too many", state_replay_plan, states, many[:13])


def test_state_replay_rejects_broken_chain_and_no_change():
    from film_pipeline import state_replay_plan
    events = _replay_events()
    events[1]["from"] = "frames"  # event 1 ended at fetching
    _replay_refuses("must start where the last ended",
                    state_replay_plan, _replay_states(), events)
    events = _replay_events()
    events[2]["to"] = "beats"  # stays in beats
    _replay_refuses("visibly change", state_replay_plan,
                    _replay_states(), events)


def test_state_replay_rejects_missing_caption_guard_token():
    from film_pipeline import state_replay_plan
    for key in ("what", "why", "guard", "token"):
        events = _replay_events()
        events[0][key] = "  "
        _replay_refuses("non-empty", state_replay_plan,
                        _replay_states(), events)
    events = _replay_events()
    events[3]["n"] = 9
    _replay_refuses("count from 1", state_replay_plan,
                    _replay_states(), events)


def test_state_replay_rejects_autoplay():
    from film_pipeline import state_replay_plan
    _replay_refuses("never allowed", state_replay_plan,
                    _replay_states(), _replay_events(), autoplay=True)


def test_state_replay_rejects_unknown_state_kind_and_at():
    from film_pipeline import state_replay_plan
    events = _replay_events()
    events[0]["to"] = "nowhere"
    _replay_refuses("unknown state", state_replay_plan,
                    _replay_states(), events)
    states = _replay_states()
    states[0]["kind"] = "portal"
    _replay_refuses("one of", state_replay_plan, states,
                    _replay_events())
    states = _replay_states()
    states.append({"id": "queued", "label": "dup"})
    _replay_refuses("duplicate state", state_replay_plan, states,
                    _replay_events())
    states = _replay_states()
    states[0]["at"] = (0, 8)  # step 0 does not exist; 8 > 7 events
    _replay_refuses("step numbers", state_replay_plan, states,
                    _replay_events())


def test_state_replay_check_full_picture():
    from film_pipeline import state_replay_check, state_replay_plan
    states = _replay_states()
    states.append({"id": "archive", "label": "archive"})
    result = state_replay_check(
        state_replay_plan(states, _replay_events()))
    assert result["ok"] is False
    assert result["errors"] == 1
    assert result["findings"][0]["kind"] == "not-full-picture"
    assert "archive" in result["findings"][0]["message"]
    assert result["findings"][0]["ways"][0].startswith("add an event")


def test_state_replay_check_guard_and_caption_warnings():
    from film_pipeline import state_replay_check, state_replay_plan
    events = _replay_events()
    events[1]["guard"] = "when ready"  # cites nothing
    events[5]["what"] = ("the reel is checked again and again and "
                         "again and again and again and again and "
                         "again and again and again")
    result = state_replay_check(
        state_replay_plan(_replay_states(), events))
    assert result["ok"] is True  # warnings only
    assert result["errors"] == 0
    assert result["warnings"] == 2
    kinds = {f["kind"] for f in result["findings"]}
    assert kinds == {"guard-not-cited", "caption-long"}
    cited = state_replay_check(
        state_replay_plan(_replay_states(), _replay_events()))
    assert cited["warnings"] == 0


def test_state_replay_frame_samples():
    from film_pipeline import state_replay_frame, state_replay_plan
    plan = state_replay_plan(_replay_states(), _replay_events())
    opened = state_replay_frame(plan, 0.0)
    assert opened["step"] == 0 and opened["opened"] is True
    assert opened["lit_events"] == [1, 2, 3, 4, 5, 6, 7]
    assert opened["lit_nodes"] == list(plan["order"])
    assert opened["token"] is None and opened["caption"] == ""
    third = plan["events"][2]
    mid = state_replay_frame(plan, third["start_s"] + 0.45)
    assert mid["step"] == 3
    assert mid["lit_events"] == [1, 2, 3]
    assert mid["lit_nodes"] == ["queued", "fetching", "beats", "frames"]
    assert mid["token"]["progress"] == 0.5
    assert mid["token"]["name"] == "clip"
    assert mid["caption"] == third["caption"]
    end = state_replay_frame(plan, plan["total_s"] + 5.0)
    assert end["step"] == 7 and end["token"]["progress"] == 1.0
    assert end["lit_events"] == [1, 2, 3, 4, 5, 6, 7]
    states = _replay_states()
    states[3]["at"] = (3,)  # frames shown only on step 3
    at_plan = state_replay_plan(states, _replay_events())
    assert "frames" in state_replay_frame(at_plan, 10.05)["visible_states"]
    assert "frames" not in state_replay_frame(at_plan, 2.0)["visible_states"]
    try:
        state_replay_frame(plan, -1.0)
    except ValueError as err:
        assert "t >= 0" in str(err)
    else:
        raise AssertionError("negative t must be refused")


def test_state_replay_report_text():
    from film_pipeline import (state_replay_plan, state_replay_report,
                               state_replay_text)
    good = state_replay_plan(_replay_states(), _replay_events())
    report = state_replay_report(good)
    assert report["passed"] is True
    assert report["errors"] == 0 and report["warnings"] == 0
    assert report["total_s"] == good["total_s"]
    assert report["steps"][0]["n"] == 1
    assert report["steps"][0]["start_s"] == 0.0
    assert "No findings" in report["text"]
    assert "No findings" in state_replay_text(good)
    assert "autoplay off" in state_replay_text(good)
    states = _replay_states()
    states.append({"id": "archive", "label": "archive"})
    bad = state_replay_report(
        state_replay_plan(states, _replay_events()))
    assert bad["passed"] is False and bad["errors"] == 1
    assert "not-full-picture" in bad["text"]


# --- Reference-to-remake workflow with compare cuts (openmotion model) ---

def _remake_reference():
    return [{"id": "hook", "duration_s": 3.0, "action": "logo slams in"},
            {"id": "demo", "duration_s": 5.0,
             "action": "pen draws a rose"},
            {"id": "cta", "duration_s": 2.0, "action": "follow card"}]


def _remake_good():
    return [{"id": "r1", "ref_id": "hook", "duration_s": 3.0,
             "action": "logo slams in", "replace": []},
            {"id": "r2", "ref_id": "demo", "duration_s": 5.0,
             "action": "pen draws a rose, brand red",
             "replace": ["media", "caption"]},
            {"id": "r3", "ref_id": "cta", "duration_s": 2.0,
             "action": "follow card", "replace": ["story"]}]


def _remake_bad():
    return [{"id": "r1", "ref_id": "hook", "duration_s": 4.0,
             "action": "logo slams in", "replace": []},
            {"id": "r2", "ref_id": "demo", "duration_s": 6.5,
             "action": "pen draws a rose", "replace": []},
            {"id": "r3", "ref_id": "cta", "duration_s": 2.0,
             "action": "follow card, new line", "replace": []}]


def _remake_refuses(needle, fn, *args, **kwargs):
    try:
        fn(*args, **kwargs)
    except ValueError as err:
        assert needle in str(err), (needle, str(err))
    else:
        raise AssertionError("expected ValueError with %r" % needle)


def test_remake_workflow_plan_timelines():
    from film_pipeline import (REMAKE_COMPARE_TOL_S,
                               REMAKE_DURATION_WARN_S,
                               REMAKE_EXPORT_KEEPS,
                               REMAKE_REPLACE_KINDS, REMAKE_STEPS,
                               remake_workflow_plan)
    assert REMAKE_STEPS == ("breakdown", "rebuild", "compare", "export")
    assert REMAKE_REPLACE_KINDS == ("story", "motion", "media", "image",
                                    "sound", "caption")
    assert REMAKE_COMPARE_TOL_S == 0.5
    assert REMAKE_DURATION_WARN_S == 1.0
    assert REMAKE_EXPORT_KEEPS == ("mp4", "html", "media", "motion.md")
    plan = remake_workflow_plan(_remake_reference(), _remake_good(),
                                brand_kit={"ink": "#7A1F2B"})
    assert plan["kind"] == "remake_workflow"
    assert plan["aspect"] == "9:16"
    assert plan["brand_kit"] == {"ink": "#7A1F2B"}
    assert [s["name"] for s in plan["steps"]] == list(REMAKE_STEPS)
    assert plan["export"]["keeps"] == list(REMAKE_EXPORT_KEEPS)
    assert plan["ref_total_s"] == 10.0 and plan["total_s"] == 10.0
    starts = [row["start_s"] for row in plan["reference"]]
    assert starts == [0.0, 3.0, 8.0]
    assert [row["start_s"] for row in plan["remake"]] == [0.0, 3.0, 8.0]
    assert [row["start_delta_s"] for row in plan["compare"]] == \
        [0.0, 0.0, 0.0]
    assert [row["duration_delta_s"] for row in plan["compare"]] == \
        [0.0, 0.0, 0.0]
    assert plan["breakdown"][0]["kept"] is True
    assert plan["breakdown"][1]["replace"] == ("media", "caption")
    assert plan["breakdown"][2]["replace"] == ("story",)


def test_remake_workflow_rejects_structural():
    from film_pipeline import remake_workflow_plan
    _remake_refuses("unknown reference", remake_workflow_plan,
                    _remake_reference(),
                    [{"id": "x", "ref_id": "nope", "duration_s": 1.0,
                      "action": "a"}])
    _remake_refuses("no remake", remake_workflow_plan,
                    _remake_reference(), _remake_good()[:2])
    dup = _remake_good() + [dict(_remake_good()[0])]
    _remake_refuses("duplicate remake", remake_workflow_plan,
                    _remake_reference(), dup)
    ref = _remake_reference()
    ref.append({"id": "hook", "duration_s": 1.0, "action": "dup"})
    _remake_refuses("duplicate reference", remake_workflow_plan,
                    ref, _remake_good())
    bad_kind = _remake_good()
    bad_kind[1]["replace"] = ["portal"]
    _remake_refuses("one of", remake_workflow_plan,
                    _remake_reference(), bad_kind)
    _remake_refuses("unknown aspect", remake_workflow_plan,
                    _remake_reference(), _remake_good(), aspect="4:3")
    bad_dur = _remake_good()
    bad_dur[0]["duration_s"] = 0.0
    _remake_refuses("must be positive", remake_workflow_plan,
                    _remake_reference(), bad_dur)
    _remake_refuses("at least one reference", remake_workflow_plan,
                    [], _remake_good())
    _remake_refuses("at least one remake", remake_workflow_plan,
                    _remake_reference(), [])
    _remake_refuses("brand kit tokens", remake_workflow_plan,
                    _remake_reference(), _remake_good(),
                    brand_kit={"ink": ""})


def test_remake_workflow_check_drift_and_no_change():
    from film_pipeline import (remake_workflow_check,
                               remake_workflow_plan)
    good = remake_workflow_check(
        remake_workflow_plan(_remake_reference(), _remake_good()))
    assert good["ok"] is True
    assert good["errors"] == 0 and good["warnings"] == 0
    bad = remake_workflow_check(
        remake_workflow_plan(_remake_reference(), _remake_bad()))
    assert bad["ok"] is False
    assert bad["errors"] == 2
    assert bad["warnings"] == 2
    kinds = {f["kind"] for f in bad["findings"]}
    assert kinds == {"cut-drift", "duration-drift", "no-change"}
    drift = [f for f in bad["findings"] if f["kind"] == "cut-drift"]
    assert {f["where"] for f in drift} == {"shot r2", "shot r3"}
    assert drift[0]["ways"][0].startswith("shift shot")
    assert all(f["message"].startswith("remake.reference:")
               for f in bad["findings"])
    assert bad["shots"] == 3 and bad["ref_shots"] == 3


def test_remake_workflow_frame_samples():
    from film_pipeline import (remake_workflow_frame,
                               remake_workflow_plan)
    plan = remake_workflow_plan(_remake_reference(), _remake_good())
    first = remake_workflow_frame(plan, 0.0)
    assert first["step"] == "compare"
    assert first["remake_shot"] == "r1"
    assert first["reference_shot"] == "hook"
    assert first["moment_s"] == 0.0
    mid = remake_workflow_frame(plan, 4.0)
    assert mid["remake_shot"] == "r2"
    assert mid["reference_shot"] == "demo"
    assert mid["moment_s"] == 1.0
    assert mid["replace"] == ["media", "caption"]
    end = remake_workflow_frame(plan, plan["total_s"] + 5.0)
    assert end["remake_shot"] == "r3"
    assert end["reference_shot"] == "cta"
    try:
        remake_workflow_frame(plan, -1.0)
    except ValueError as err:
        assert "t >= 0" in str(err)
    else:
        raise AssertionError("negative t must be refused")


def test_remake_workflow_report_text():
    from film_pipeline import (remake_workflow_plan,
                               remake_workflow_report,
                               remake_workflow_text)
    good = remake_workflow_plan(_remake_reference(), _remake_good())
    report = remake_workflow_report(good)
    assert report["passed"] is True
    assert report["errors"] == 0 and report["warnings"] == 0
    assert report["total_s"] == 10.0
    assert report["ref_total_s"] == 10.0
    assert report["compare"][1]["replace"] == ["media", "caption"]
    assert report["export"]["keeps"] == ["mp4", "html", "media",
                                         "motion.md"]
    assert "No findings" in report["text"]
    assert "No findings" in remake_workflow_text(good)
    assert "compare cuts" in remake_workflow_text(good)
    bad = remake_workflow_report(
        remake_workflow_plan(_remake_reference(), _remake_bad()))
    assert bad["passed"] is False and bad["errors"] == 2
    assert "cut-drift" in bad["text"]


# --- Director beats: story -> concept -> beats (cinetic model) ----------

def _beats_story():
    return {"who": "a tired commuter", "wants": "one tap to book",
            "turn": "the button becomes the trip",
            "payoff": "home by dinner"}


def _beats_good_shots():
    return [{"id": "b1", "duration_s": 1.2, "subject": "phone",
             "job": "reveal", "carries": "phone"},
            {"id": "b2", "duration_s": 1.8, "subject": "phone",
             "job": "type", "carries": "button"},
            {"id": "b3", "duration_s": 1.5, "subject": "button",
             "job": "morph", "carries": "progress bar"},
            {"id": "b4", "duration_s": 2.0, "subject": "progress bar",
             "job": "zoom", "carries": "ticket"},
            {"id": "b5", "duration_s": 1.6, "subject": "ticket",
             "job": "turn", "carries": ""}]


def _beats_bad_shots():
    return [{"id": "b1", "duration_s": 0.5, "subject": "phone",
             "job": "reveal", "carries": "phone"},
            {"id": "b2", "duration_s": 2.6, "subject": "phone",
             "job": "hold", "carries": "logo"},
            {"id": "b3", "duration_s": 1.4, "subject": "ticket",
             "job": "zoom", "carries": ""}]


def test_director_beats_plan_timelines():
    from film_pipeline import (DIRECTOR_BEAT_FINDING_KINDS,
                               DIRECTOR_BEAT_JOIN_S,
                               DIRECTOR_BEAT_JOBS,
                               DIRECTOR_BEAT_MAX_S,
                               DIRECTOR_BEAT_MIN_MOTION_PASSES,
                               DIRECTOR_BEAT_MIN_POLISH_PASSES,
                               DIRECTOR_BEAT_MIN_S,
                               DIRECTOR_BEAT_SHEET_FRAMES,
                               DIRECTOR_BEAT_STORY_KEYS,
                               director_beats_plan)
    assert DIRECTOR_BEAT_MIN_S == 0.8
    assert DIRECTOR_BEAT_MAX_S == 2.2
    assert DIRECTOR_BEAT_SHEET_FRAMES == 36
    assert DIRECTOR_BEAT_JOIN_S == 0.12
    assert DIRECTOR_BEAT_MIN_MOTION_PASSES == 2
    assert DIRECTOR_BEAT_MIN_POLISH_PASSES == 2
    assert DIRECTOR_BEAT_STORY_KEYS == ("who", "wants", "turn", "payoff")
    assert "hold" in DIRECTOR_BEAT_JOBS
    assert DIRECTOR_BEAT_FINDING_KINDS == (
        "beat-too-short", "beat-too-long", "join-drops-subject",
        "empty-frame", "dead-hold", "few-passes")
    plan = director_beats_plan(_beats_story(), _beats_good_shots(),
                               world="city-night")
    assert plan["kind"] == "director_beats"
    assert plan["aspect"] == "9:16"
    assert plan["world"] == "city-night"
    assert plan["story"]["turn"] == "the button becomes the trip"
    assert plan["total_s"] == 8.1
    assert [b["start_s"] for b in plan["beats"]] == \
        [0.0, 1.2, 3.0, 4.5, 6.5]
    assert [b["end_s"] for b in plan["beats"]] == \
        [1.2, 3.0, 4.5, 6.5, 8.1]
    assert [j["carried"] for j in plan["joins"]] == \
        [True, True, True, True]
    assert plan["joins"][2]["carries"] == "progress bar"
    assert plan["motion_passes"] == 2 and plan["polish_passes"] == 2
    assert len(plan["sheet_times"]) == 36
    assert plan["sheet_times"][0] < 0.2
    assert plan["sheet_times"][-1] > plan["total_s"] - 0.2
    assert all(a < b for a, b in zip(plan["sheet_times"],
                                    plan["sheet_times"][1:]))


def test_director_beats_rejects_structural():
    from film_pipeline import director_beats_plan
    story = _beats_story()
    no_turn = dict(story)
    del no_turn["turn"]
    _remake_refuses("needs 'turn'", director_beats_plan, no_turn,
                    _beats_good_shots())
    _remake_refuses("at least one beat", director_beats_plan, story, [])
    _remake_refuses("unknown aspect", director_beats_plan, story,
                    _beats_good_shots(), aspect="4:3")
    dup = _beats_good_shots() + [dict(_beats_good_shots()[0])]
    _remake_refuses("duplicate beat", director_beats_plan, story, dup)
    bad_job = _beats_good_shots()
    bad_job[0]["job"] = "explode"
    _remake_refuses("one of", director_beats_plan, story, bad_job)
    bad_dur = _beats_good_shots()
    bad_dur[0]["duration_s"] = 0.0
    _remake_refuses("must be positive", director_beats_plan, story,
                    bad_dur)
    two_worlds = _beats_good_shots()
    two_worlds[0]["world"] = "city-night"
    two_worlds[1]["world"] = "desert"
    _remake_refuses("one world per film", director_beats_plan, story,
                    two_worlds)
    _remake_refuses("cannot be negative", director_beats_plan, story,
                    _beats_good_shots(), motion_passes=-1)
    _remake_refuses("whole numbers", director_beats_plan, story,
                    _beats_good_shots(), polish_passes="two")


def test_director_beats_check_pacing_join_hold():
    from film_pipeline import (director_beats_check,
                               director_beats_plan)
    good = director_beats_check(
        director_beats_plan(_beats_story(), _beats_good_shots(),
                            world="city-night"))
    assert good["ok"] is True
    assert good["errors"] == 0 and good["warnings"] == 0
    assert good["beats"] == 5 and good["total_s"] == 8.1
    bad = director_beats_check(
        director_beats_plan(_beats_story(), _beats_bad_shots(),
                            motion_passes=1, polish_passes=1))
    assert bad["ok"] is False
    assert bad["errors"] == 3
    assert bad["warnings"] == 3
    kinds = {f["kind"] for f in bad["findings"]}
    assert kinds == {"beat-too-short", "beat-too-long",
                     "join-drops-subject", "dead-hold", "few-passes"}
    short = [f for f in bad["findings"]
             if f["kind"] == "beat-too-short"]
    assert {f["where"] for f in short} == {"beat b1"}
    join = [f for f in bad["findings"]
            if f["kind"] == "join-drops-subject"]
    assert len(join) == 1 and join[0]["where"] == "join b2->b3"
    assert join[0]["ways"][0].startswith("carry")
    assert all(f["message"].startswith("director.beats:")
               for f in bad["findings"])
    empty = director_beats_check(
        director_beats_plan(_beats_story(),
                            [{"id": "b1", "duration_s": 1.0,
                              "subject": "", "job": "reveal",
                              "carries": ""}]))
    assert empty["errors"] == 1
    assert empty["findings"][0]["kind"] == "empty-frame"


def test_director_beats_frame_samples():
    from film_pipeline import (director_beats_frame,
                               director_beats_plan)
    plan = director_beats_plan(_beats_story(), _beats_good_shots(),
                               world="city-night")
    first = director_beats_frame(plan, 0.0)
    assert first["beat"] == "b1"
    assert first["subject"] == "phone"
    assert first["job"] == "reveal"
    assert first["moment_s"] == 0.0
    assert first["join"] is None
    join = director_beats_frame(plan, 1.25)
    assert join["beat"] == "b2"
    assert join["moment_s"] == 0.05
    assert join["join"]["from"] == "b1"
    assert join["join"]["carries"] == "phone"
    assert join["join"]["carried"] is True
    mid = director_beats_frame(plan, 4.0)
    assert mid["beat"] == "b3"
    assert mid["moment_s"] == 1.0
    assert mid["join"] is None
    end = director_beats_frame(plan, plan["total_s"] + 5.0)
    assert end["beat"] == "b5"
    try:
        director_beats_frame(plan, -1.0)
    except ValueError as err:
        assert "t >= 0" in str(err)
    else:
        raise AssertionError("negative t must be refused")


def test_director_beats_report_text():
    from film_pipeline import (director_beats_plan,
                               director_beats_report,
                               director_beats_text)
    good = director_beats_plan(_beats_story(), _beats_good_shots(),
                               world="city-night")
    report = director_beats_report(good)
    assert report["passed"] is True
    assert report["errors"] == 0 and report["warnings"] == 0
    assert report["total_s"] == 8.1
    assert report["sheet_frames"] == 36
    assert len(report["sheet_times"]) == 36
    assert report["timeline"][2]["subject"] == "button"
    assert report["joins"][2]["carries"] == "progress bar"
    assert "No findings" in report["text"]
    assert "No findings" in director_beats_text(good)
    assert "0.8-2.2" in director_beats_text(good)
    bad = director_beats_report(
        director_beats_plan(_beats_story(), _beats_bad_shots(),
                            motion_passes=1, polish_passes=1))
    assert bad["passed"] is False and bad["errors"] == 3
    assert "join-drops-subject" in bad["text"]


def _kinetic_good_lines():
    return [{
        "line": "يسقط المطر ويدور الفلك ويكبر الحلم ويتوقف الزمن",
        "words": [{"w": "يسقط", "start": 0.0, "end": 0.6},
                  {"w": "المطر", "start": 0.6, "end": 1.2},
                  {"w": "ويدور", "start": 1.2, "end": 1.8},
                  {"w": "الفلك", "start": 1.8, "end": 2.4},
                  {"w": "ويكبر", "start": 2.4, "end": 3.0},
                  {"w": "الحلم", "start": 3.0, "end": 3.6},
                  {"w": "ويتوقف", "start": 3.6, "end": 4.2},
                  {"w": "الزمن", "start": 5.2, "end": 5.8}]}]


def _kinetic_bad_lines():
    return [{
        "line": "توقف يدور يتكرر",
        "words": [{"w": "توقف", "start": 0.0, "end": 0.5,
                   "hold_s": 0.4},
                  {"w": "يدور", "start": 0.9, "end": 1.02},
                  {"w": "يتكرر", "start": 1.02, "end": 1.32}]}]


def test_kinetic_word_constants():
    from film_pipeline import (KINETIC_WORD_FINDING_KINDS,
                               KINETIC_WORD_FREEZE_HOLD_S,
                               KINETIC_WORD_MIN_READ_S,
                               KINETIC_WORD_MIN_REPEAT_S,
                               KINETIC_WORD_MOTIONS)
    assert KINETIC_WORD_FREEZE_HOLD_S == 1.0
    assert KINETIC_WORD_MIN_READ_S == 0.25
    assert KINETIC_WORD_MIN_REPEAT_S == 0.6
    assert "fall" in KINETIC_WORD_MOTIONS
    assert "freeze" in KINETIC_WORD_MOTIONS
    assert "hold" in KINETIC_WORD_MOTIONS
    assert KINETIC_WORD_FINDING_KINDS == (
        "freeze-hold-short", "motion-too-fast", "repeat-too-short",
        "static-line", "unknown-motion")


def test_kinetic_word_plan_meaning_drives_motion():
    from film_pipeline import kinetic_word_plan
    plan = kinetic_word_plan(_kinetic_good_lines())
    assert plan["kind"] == "kinetic_words"
    assert [w["motion"] for w in plan["words"]] == [
        "fall", "hold", "spin", "hold", "grow", "hold", "freeze",
        "hold"]
    assert plan["total_s"] == 5.8
    assert plan["motions_used"] == ["fall", "freeze", "grow", "hold",
                                    "spin"]
    assert plan["freeze_holds"] == [{"w": "ويتوقف", "hold_s": 1.0}]
    assert plan["words"][2]["easing"] == "quad-out"  # spin
    assert plan["words"][0]["easing"] == "bounce"  # fall
    assert plan["words"][6]["easing"] == "fade-in"  # freeze


def test_kinetic_word_meaning_prefixes_and_english():
    from film_pipeline import kinetic_word_plan
    plan = kinetic_word_plan([{
        "line": "fall stop glow",
        "words": [{"w": "fall", "start": 0.0, "end": 0.5},
                  {"w": "stop", "start": 0.5, "end": 1.0},
                  {"w": "glow", "start": 2.0, "end": 2.5}]}])
    assert [w["motion"] for w in plan["words"]] == [
        "fall", "freeze", "glow"]
    assert plan["total_s"] == 2.5
    # An unknown word holds still instead of guessing a motion.
    plain = kinetic_word_plan([{
        "line": "hello world",
        "words": [{"w": "hello", "start": 0.0, "end": 0.5},
                  {"w": "world", "start": 0.5, "end": 1.0}]}])
    assert [w["motion"] for w in plain["words"]] == ["hold", "hold"]


def test_kinetic_word_plan_rejects_structural():
    from film_pipeline import kinetic_word_plan
    _remake_refuses("at least one lyric line", kinetic_word_plan, [])
    _remake_refuses("needs word timings", kinetic_word_plan,
                    [{"line": "empty", "words": []}])
    overlap = _kinetic_good_lines()
    overlap[0]["words"][1]["start"] = 0.5
    _remake_refuses("must sit in time order", kinetic_word_plan, overlap)
    bad_motion = _kinetic_good_lines()
    bad_motion[0]["words"][0]["motion"] = "explode"
    _remake_refuses("write one of", kinetic_word_plan, bad_motion)
    bad_hold = _kinetic_good_lines()
    bad_hold[0]["words"][6]["hold_s"] = 0.0
    _remake_refuses("must be positive", kinetic_word_plan, bad_hold)


def test_kinetic_word_check_good_and_bad():
    from film_pipeline import kinetic_word_check, kinetic_word_plan
    good = kinetic_word_plan(_kinetic_good_lines())
    result = kinetic_word_check(good)
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 0
    bad = kinetic_word_plan(_kinetic_bad_lines())
    result = kinetic_word_check(bad)
    assert result["ok"] is False
    assert result["errors"] == 3 and result["warnings"] == 0
    assert {f["kind"] for f in result["findings"]} == {
        "freeze-hold-short", "motion-too-fast", "repeat-too-short"}
    assert any("0.40 s" in f["message"] for f in result["findings"])
    # A line where every word holds is a warning, not an error.
    static = kinetic_word_plan([{
        "line": "hello world",
        "words": [{"w": "hello", "start": 0.0, "end": 0.5},
                  {"w": "world", "start": 0.5, "end": 1.0}]}])
    result = kinetic_word_check(static)
    assert result["ok"] is True
    assert result["warnings"] == 1
    assert result["findings"][0]["kind"] == "static-line"


def test_kinetic_word_frame_is_pure_function_of_time():
    from film_pipeline import (kinetic_word_frame, kinetic_word_plan)
    plan = kinetic_word_plan(_kinetic_good_lines())
    fall = kinetic_word_frame(plan, 0.0)
    assert fall["word"] == "يسقط" and fall["motion"] == "fall"
    assert fall["transform"]["offset_y"] == -240.0
    assert kinetic_word_frame(plan, 0.3)["transform"]["offset_y"] \
        == -56.2
    spin = kinetic_word_frame(plan, 1.5)
    assert spin["word"] == "ويدور"
    assert spin["transform"]["rotation_deg"] == 270.0
    frozen = kinetic_word_frame(plan, 4.6)
    assert frozen["word"] == "ويتوقف" and frozen["frozen"] is True
    assert frozen["transform"] == {"scale_x": 1.0, "scale_y": 1.0,
                                   "rotation_deg": 0.0, "offset_x": 0.0,
                                   "offset_y": 0.0, "opacity": 1.0}
    hold = kinetic_word_frame(plan, 5.5)
    assert hold["word"] == "الزمن" and hold["motion"] == "hold"
    assert hold["transform"]["offset_y"] == 0.0
    past = kinetic_word_frame(plan, 99.0)
    assert past["word"] == "الزمن" and past["progress"] == 1.0
    # Grow overshoots elastically mid-word and settles at 1.0;
    # repeat pulses opacity twice across its window.
    moves = kinetic_word_plan([{
        "line": "grow repeat",
        "words": [{"w": "grow", "start": 0.0, "end": 1.0},
                  {"w": "repeat", "start": 1.0, "end": 2.0}]}])
    assert kinetic_word_frame(moves, 0.5)["transform"]["scale_x"] > 1.0
    assert kinetic_word_frame(moves, 1.25)["transform"]["opacity"] \
        == 1.0
    assert kinetic_word_frame(moves, 1.5)["transform"]["opacity"] \
        == 0.35
    _remake_refuses("needs t >= 0", kinetic_word_frame, plan, -0.5)
    _remake_refuses("not a kinetic_word_plan dict",
                    kinetic_word_frame, {"kind": "nope"}, 0.0)


def test_kinetic_word_report_and_text():
    from film_pipeline import (kinetic_word_plan, kinetic_word_report,
                               kinetic_word_text)
    good = kinetic_word_plan(_kinetic_good_lines())
    report = kinetic_word_report(good)
    assert report["passed"] is True
    assert report["errors"] == 0 and report["warnings"] == 0
    assert report["words"] == 8 and report["total_s"] == 5.8
    assert report["timeline"][0]["motion"] == "fall"
    assert report["timeline"][6]["hold_s"] == 1.0
    assert "No findings" in report["text"]
    assert "No findings" in kinetic_word_text(good)
    assert "8 words" in kinetic_word_text(good)
    bad = kinetic_word_report(kinetic_word_plan(_kinetic_bad_lines()))
    assert bad["passed"] is False and bad["errors"] == 3
    assert "freeze-hold-short" in bad["text"]


def _contract_good_draw(t):
    import numpy as np
    width, height = 160, 90
    x = np.arange(width, dtype=np.float64)
    grad = np.tile((20.0 + 180.0 * x / (width - 1)).astype(np.uint8),
                   (height, 1))
    frame = np.stack([grad, (grad * 0.6).astype(np.uint8),
                      (255 - grad).astype(np.uint8)], axis=2)
    cx = 20.0 + 120.0 * (float(t) / 2.0)
    yy, xx = np.mgrid[0:height, 0:width]
    disc = (xx - cx) ** 2 + (yy - 45.0) ** 2 <= 18.0 ** 2
    frame[disc] = (220, 60, 60)
    return frame


def _contract_good_plan():
    from film_pipeline import shot_frame_contract_plan
    return shot_frame_contract_plan("sunrise-disc", 2.0, fps=30,
                                    width=160, height=90, probes=5,
                                    seed=0, draw_name="sunrise_disc")


def _make_contract_bad_draw():
    import numpy as np
    calls = [0]

    def draw(t):
        calls[0] += 1
        return np.full((80, 160, 3), calls[0] % 256, dtype=np.uint8)

    return draw


def test_shot_frame_contract_plan_valid():
    plan = _contract_good_plan()
    assert plan["kind"] == "shot_frame_contract"
    assert plan["ok"] is True
    assert plan["probe_frames"] == [0, 15, 30, 44, 59]
    assert plan["probe_times"][0] == 0.0
    assert plan["total_frames"] == 60
    again = _contract_good_plan()
    assert again["fingerprint"] == plan["fingerprint"]


def test_shot_frame_contract_plan_rejects():
    from film_pipeline import shot_frame_contract_plan
    bad = shot_frame_contract_plan("", 2.0, width=160, height=90)
    assert bad["ok"] is False
    assert any("shot must be" in e for e in bad["errors"])
    bad = shot_frame_contract_plan("x", 2.0, width=0, height=90)
    assert bad["ok"] is False
    assert any("width must be" in e for e in bad["errors"])
    bad = shot_frame_contract_plan("x", 0.1, width=160, height=90)
    assert bad["ok"] is False
    assert any("duration must be" in e for e in bad["errors"])
    bad = shot_frame_contract_plan("x", 2.0, width=160, height=90,
                                   probes=4)
    assert bad["ok"] is False
    assert any("probes must be" in e for e in bad["errors"])


def test_shot_frame_contract_check_good():
    from film_pipeline import shot_frame_contract_check
    plan = _contract_good_plan()
    result = shot_frame_contract_check(plan, _contract_good_draw,
                                       lambda t: _contract_good_draw(t))
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 0
    assert result["probes"] == 5 and result["passed"] == 5
    assert result["proof"]["ok"] is True
    assert all(v is True for v in result["proof"]["gates"].values())


def test_shot_frame_contract_check_wrong_geometry():
    from film_pipeline import shot_frame_contract_check
    import numpy as np
    plan = _contract_good_plan()
    result = shot_frame_contract_check(
        plan, lambda t: np.zeros((80, 160, 3), dtype=np.uint8))
    assert result["ok"] is False
    assert result["errors"] == 5
    assert {f["code"] for f in result["findings"]} == {"frame-geometry"}
    assert all("160x90" in f["message"] for f in result["findings"])


def test_shot_frame_contract_check_nondeterministic():
    from film_pipeline import shot_frame_contract_check
    plan = _contract_good_plan()
    result = shot_frame_contract_check(plan, _make_contract_bad_draw(),
                                       _make_contract_bad_draw())
    assert result["ok"] is False
    assert result["errors"] == 9
    codes = {f["code"] for f in result["findings"]}
    assert codes == {"frame-geometry", "frame-nondeterministic"}
    assert result["proof"]["ok"] is False
    assert all(v is False for v in result["proof"]["gates"].values())


def test_shot_frame_contract_check_not_rgb():
    from film_pipeline import shot_frame_contract_check
    import numpy as np
    plan = _contract_good_plan()
    result = shot_frame_contract_check(
        plan, lambda t: np.zeros((90, 160, 3), dtype=np.float64))
    assert result["ok"] is False
    assert result["errors"] == 5
    assert {f["code"] for f in result["findings"]} == {"frame-not-rgb"}


def test_shot_frame_contract_check_rejects():
    from film_pipeline import shot_frame_contract_check
    _remake_refuses("not a shot_frame_contract_plan dict",
                    shot_frame_contract_check, {"kind": "nope"},
                    _contract_good_draw)
    plan = _contract_good_plan()
    bad = dict(plan, ok=False, errors=["duration must be 0.5..120.0 s"])
    _remake_refuses("shot frame contract plan not ok",
                    shot_frame_contract_check, bad, _contract_good_draw)
    _remake_refuses("draw_frame must be callable",
                    shot_frame_contract_check, plan, "not-callable")
    _remake_refuses("cold_draw_frame must be callable",
                    shot_frame_contract_check, plan,
                    _contract_good_draw, cold_draw_frame=42)


def test_shot_frame_contract_report_and_text():
    from film_pipeline import (shot_frame_contract_plan,
                               shot_frame_contract_report,
                               shot_frame_contract_text)
    plan = _contract_good_plan()
    report = shot_frame_contract_report(plan, _contract_good_draw,
                                        lambda t: _contract_good_draw(t))
    assert report["passed"] is True
    assert report["errors"] == 0 and report["warnings"] == 0
    assert report["shot"] == "sunrise-disc"
    assert report["geometry"] == "160x90"
    assert report["passed_probes"] == 5
    assert "No findings" in report["text"]
    assert "SHIPS" in shot_frame_contract_text(
        plan, _contract_good_draw, lambda t: _contract_good_draw(t))
    bad = shot_frame_contract_report(plan, _make_contract_bad_draw(),
                                     _make_contract_bad_draw())
    assert bad["passed"] is False and bad["errors"] == 9
    assert "frame-geometry" in bad["text"]
    assert "BLOCKED" in bad["text"]


def _detail_good_plan():
    from film_pipeline import (surface_detail_bible_plan,
                               TWO_CHARACTER_SURFACES)
    return surface_detail_bible_plan("two-characters",
                                     TWO_CHARACTER_SURFACES)


def _detail_good_swatches():
    from film_pipeline import TWO_CHARACTER_SURFACES
    return {s["name"]: tuple(s["base"])
            for s in TWO_CHARACTER_SURFACES}


def _detail_bad_swatches():
    swatches = _detail_good_swatches()
    del swatches["girl-boots"]
    swatches["boy-scarf"] = (255, 0, 0)
    swatches["background"] = (245, 243, 238)
    return swatches


def test_surface_detail_bible_plan_valid():
    from film_pipeline import TWO_CHARACTER_SURFACES
    plan = _detail_good_plan()
    assert plan["kind"] == "surface_detail_bible"
    assert plan["ok"] is True
    assert plan["surface_count"] == 6
    assert [s["name"] for s in plan["surfaces"]] == \
        [s["name"] for s in TWO_CHARACTER_SURFACES]
    assert plan["tolerance"] == 32.0
    again = _detail_good_plan()
    assert again["fingerprint"] == plan["fingerprint"]


def test_surface_detail_bible_plan_rejects():
    from film_pipeline import surface_detail_bible_plan
    bad = surface_detail_bible_plan("", [{"name": "a", "base": (1, 2, 3),
                                          "texture": "flat",
                                          "edge": "hard"}])
    assert bad["ok"] is False
    assert any("shot must be" in e for e in bad["errors"])
    bad = surface_detail_bible_plan("x", [])
    assert bad["ok"] is False
    assert any("non-empty list" in e for e in bad["errors"])
    bad = surface_detail_bible_plan(
        "x", [{"name": "a", "base": (1, 2, 3), "texture": "flat",
               "edge": "hard"},
              {"name": "a", "base": (4, 5, 6), "texture": "flat",
               "edge": "hard"}])
    assert bad["ok"] is False
    assert any("duplicate surface" in e for e in bad["errors"])
    bad = surface_detail_bible_plan(
        "x", [{"name": "a", "base": (1, 2, 300), "texture": "flat",
               "edge": "hard"}])
    assert bad["ok"] is False
    assert any("RGB triple" in e for e in bad["errors"])
    bad = surface_detail_bible_plan(
        "x", [{"name": "a", "base": (1, 2, 3), "texture": "nope",
               "edge": "hard"}])
    assert bad["ok"] is False
    assert any("unknown texture" in e for e in bad["errors"])
    bad = surface_detail_bible_plan(
        "x", [{"name": "a", "base": (1, 2, 3), "texture": "flat",
               "edge": "nope"}])
    assert bad["ok"] is False
    assert any("unknown edge" in e for e in bad["errors"])
    bad = surface_detail_bible_plan(
        "x", [{"name": "a", "base": (1, 2, 3), "texture": "flat",
               "edge": "hard"}], tolerance=-1)
    assert bad["ok"] is False
    assert any("tolerance" in e for e in bad["errors"])


def test_surface_detail_bible_check_good():
    from film_pipeline import surface_detail_bible_check
    plan = _detail_good_plan()
    result = surface_detail_bible_check(plan, _detail_good_swatches())
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 0
    assert result["surfaces"] == 6 and result["checked"] == 6
    assert result["drifts"]["girl-coat"] == 0.0
    assert result["findings"] == []


def test_surface_detail_bible_check_plan_only():
    from film_pipeline import surface_detail_bible_check
    plan = _detail_good_plan()
    result = surface_detail_bible_check(plan)
    assert result["ok"] is True
    assert result["surfaces"] == 6 and result["checked"] == 0


def test_surface_detail_bible_check_bad_swatches():
    from film_pipeline import surface_detail_bible_check
    plan = _detail_good_plan()
    result = surface_detail_bible_check(plan, _detail_bad_swatches())
    assert result["ok"] is False
    assert result["errors"] == 2 and result["warnings"] == 1
    codes = {f["code"] for f in result["findings"]}
    assert codes == {"surface-not-rendered", "surface-colour-drift",
                     "surface-unlisted"}
    drift = next(f for f in result["findings"]
                 if f["code"] == "surface-colour-drift")
    assert drift["surface"] == "boy-scarf"
    assert "127.0" in drift["message"]
    assert result["drifts"]["boy-scarf"] == 127.0


def test_surface_detail_bible_check_tolerance_boundary():
    from film_pipeline import surface_detail_bible_check
    plan = _detail_good_plan()
    swatches = _detail_good_swatches()
    swatches["boy-scarf"] = (128, 32, 0)  # drift exactly 32.0
    result = surface_detail_bible_check(plan, swatches)
    assert result["ok"] is True
    assert result["drifts"]["boy-scarf"] == 32.0
    swatches["boy-scarf"] = (128, 33, 0)  # drift 33.0 > 32.0
    result = surface_detail_bible_check(plan, swatches)
    assert result["ok"] is False
    assert result["errors"] == 1


def test_surface_detail_bible_check_bad_swatch():
    from film_pipeline import surface_detail_bible_check
    plan = _detail_good_plan()
    swatches = _detail_good_swatches()
    swatches["girl-coat"] = (1, 2)  # not a triple
    result = surface_detail_bible_check(plan, swatches)
    assert result["ok"] is False
    assert {f["code"] for f in result["findings"]} == \
        {"surface-bad-swatch"}


def test_surface_detail_bible_check_rejects():
    from film_pipeline import surface_detail_bible_check
    _remake_refuses("not a surface_detail_bible_plan dict",
                    surface_detail_bible_check, {"kind": "nope"})
    plan = _detail_good_plan()
    bad = dict(plan, ok=False, errors=["shot must be a non-empty "
                                       "string"])
    _remake_refuses("surface detail bible plan not ok",
                    surface_detail_bible_check, bad)
    _remake_refuses("swatches must be a dict",
                    surface_detail_bible_check, plan, ["x"])


def test_surface_detail_bible_report_and_text():
    from film_pipeline import (surface_detail_bible_plan,
                               surface_detail_bible_report,
                               surface_detail_bible_text)
    plan = _detail_good_plan()
    report = surface_detail_bible_report(plan,
                                         _detail_good_swatches())
    assert report["passed"] is True
    assert report["errors"] == 0 and report["warnings"] == 0
    assert report["shot"] == "two-characters"
    assert report["surfaces"] == 6
    assert "No findings" in report["text"]
    assert "SHIPS" in surface_detail_bible_text(
        plan, _detail_good_swatches())
    bad = surface_detail_bible_report(plan, _detail_bad_swatches())
    assert bad["passed"] is False and bad["errors"] == 2
    assert bad["warnings"] == 1
    assert "surface-colour-drift" in bad["text"]
    assert "BLOCKED" in bad["text"]


def _effort_good_plan():
    from film_pipeline import effort_budget_plan
    return effort_budget_plan(
        "two-characters-dua",
        [{"kind": "character", "count": 2},
         {"kind": "background"},
         {"kind": "text"},
         {"kind": "camera"}],
        duration=4.0)


def _effort_bad_plan():
    from film_pipeline import effort_budget_plan
    return effort_budget_plan(
        "crowd-finale",
        [{"kind": "character", "count": 3},
         {"kind": "effect", "count": 2},
         {"kind": "text", "count": 4},
         {"kind": "camera"},
         {"kind": "hologram"}],
        duration=10.0)


def test_effort_budget_plan_math():
    from film_pipeline import effort_budget_plan
    plan = _effort_good_plan()
    assert plan["kind"] == "effort_budget"
    assert plan["ok"] is True
    # (2x3 + 1 + 1 + 1) CU/s x 4 s = 36 CU at 1080x1920.
    assert plan["total_cu"] == 36.0
    assert plan["utilization"] == 0.36
    assert plan["remaining_cu"] == 64.0
    assert plan["resolution_factor"] == 1.0
    assert plan["unknown_kinds"] == []
    assert [e["cu"] for e in plan["elements"]] == [24.0, 4.0, 4.0, 4.0]
    assert _effort_good_plan()["fingerprint"] == plan["fingerprint"]
    # The same shot at 2160x3840 costs four times as much.
    big = effort_budget_plan(
        "two-characters-dua",
        [{"kind": "character", "count": 2},
         {"kind": "background"},
         {"kind": "text"},
         {"kind": "camera"}],
        duration=4.0, width=2160, height=3840)
    assert big["total_cu"] == 144.0
    # An explicit rate prices a kind the table never heard of, and a
    # per-element seconds value overrides the shot duration.
    priced = effort_budget_plan(
        "x", [{"kind": "hologram", "cost_per_s": 5.0, "seconds": 2.0},
              {"kind": "text", "seconds": 1.0}],
        duration=10.0)
    assert priced["unknown_kinds"] == []
    assert priced["total_cu"] == 11.0


def test_effort_budget_plan_rejects():
    from film_pipeline import effort_budget_plan
    good_elements = [{"kind": "character"}]
    bad = effort_budget_plan("", good_elements, duration=4.0)
    assert bad["ok"] is False
    assert any("shot must be" in e for e in bad["errors"])
    bad = effort_budget_plan("x", [], duration=4.0)
    assert bad["ok"] is False
    assert any("non-empty list" in e for e in bad["errors"])
    bad = effort_budget_plan("x", good_elements, duration=0)
    assert bad["ok"] is False
    assert any("duration must be" in e for e in bad["errors"])
    bad = effort_budget_plan("x", good_elements, duration=4.0,
                             budget_cu=0)
    assert bad["ok"] is False
    assert any("budget_cu must be" in e for e in bad["errors"])
    bad = effort_budget_plan("x", good_elements, duration=4.0,
                             warn_fraction=1.0)
    assert bad["ok"] is False
    assert any("warn_fraction must be" in e for e in bad["errors"])
    bad = effort_budget_plan("x", [{"kind": "character", "count": 0}],
                             duration=4.0)
    assert bad["ok"] is False
    assert any("count must be" in e for e in bad["errors"])
    bad = effort_budget_plan("x", [{"kind": "character", "seconds": 0}],
                             duration=4.0)
    assert bad["ok"] is False
    assert any("seconds must be" in e for e in bad["errors"])
    bad = effort_budget_plan(
        "x", [{"kind": "character", "cost_per_s": -1.0}], duration=4.0)
    assert bad["ok"] is False
    assert any("cost_per_s must be" in e for e in bad["errors"])


def test_effort_budget_check_good():
    from film_pipeline import effort_budget_check
    result = effort_budget_check(_effort_good_plan())
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 0
    assert result["total_cu"] == 36.0
    assert result["elements"] == 4


def test_effort_budget_check_over_budget():
    from film_pipeline import (effort_budget_check,
                               effort_budget_plan)
    plan = effort_budget_plan(
        "crowd", [{"kind": "character", "count": 3},
                  {"kind": "effect", "count": 2}],
        duration=10.0)
    result = effort_budget_check(plan)
    assert result["ok"] is False
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == "effort-over-budget"
    assert result["total_cu"] == 130.0
    assert result["utilization"] == 1.3


def test_effort_budget_check_near_budget():
    from film_pipeline import (effort_budget_check,
                               effort_budget_plan)
    plan = effort_budget_plan("long-take", [{"kind": "character"}],
                              duration=30.0)
    result = effort_budget_check(plan)
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 1
    assert result["findings"][0]["code"] == "effort-near-budget"
    # Exactly at the warn fraction also warns.
    edge = effort_budget_plan("edge", [{"kind": "character"}],
                              duration=80.0 / 3.0)
    assert effort_budget_check(edge)["warnings"] == 1
    # Just under it stays silent.
    under = effort_budget_plan("under", [{"kind": "character"}],
                               duration=26.0)
    assert effort_budget_check(under)["warnings"] == 0


def test_effort_budget_check_unknown_kind():
    from film_pipeline import (effort_budget_check,
                               effort_budget_plan)
    plan = effort_budget_plan("x", [{"kind": "hologram"}],
                              duration=2.0)
    assert plan["unknown_kinds"] == ["hologram"]
    assert plan["elements"][0]["cost_per_s"] is None
    assert plan["elements"][0]["cu"] == 0.0
    result = effort_budget_check(plan)
    assert result["ok"] is False
    assert result["errors"] == 1
    assert result["findings"][0]["code"] == "effort-unknown-kind"
    assert result["total_cu"] == 0.0
    priced = effort_budget_plan(
        "x", [{"kind": "hologram", "cost_per_s": 5.0}], duration=2.0)
    assert effort_budget_check(priced)["ok"] is True


def test_effort_budget_check_rejects():
    import copy
    from film_pipeline import (effort_budget_check,
                               effort_budget_plan)
    plan = _effort_good_plan()
    try:
        effort_budget_check({"kind": "nope"})
        raise AssertionError("expected ValueError")
    except ValueError as exc:
        assert "not an effort_budget_plan dict" in str(exc)
    bad_plan = effort_budget_plan("", [{"kind": "character"}],
                                  duration=4.0)
    assert bad_plan["ok"] is False
    bad_plan["kind"] = "effort_budget"
    try:
        effort_budget_check(bad_plan)
        raise AssertionError("expected ValueError")
    except ValueError as exc:
        assert "plan not ok" in str(exc)
    tampered = copy.deepcopy(plan)
    tampered["elements"][0]["cost_per_s"] = 0.5
    try:
        effort_budget_check(tampered)
        raise AssertionError("expected ValueError")
    except ValueError as exc:
        assert "fingerprint mismatch" in str(exc)
    # A hand-edited total is ignored: the check re-derives it.
    edited = copy.deepcopy(plan)
    edited["total_cu"] = 1.0
    assert effort_budget_check(edited)["total_cu"] == 36.0


def test_effort_budget_report_and_text():
    from film_pipeline import (effort_budget_report,
                               effort_budget_text)
    report = effort_budget_report(_effort_good_plan())
    assert report["passed"] is True
    assert report["errors"] == 0 and report["warnings"] == 0
    assert report["shot"] == "two-characters-dua"
    assert report["total_cu"] == 36.0
    assert "No findings" in report["text"]
    assert "SHIPS" in effort_budget_text(_effort_good_plan())
    bad = effort_budget_report(_effort_bad_plan())
    assert bad["passed"] is False and bad["errors"] == 2
    assert bad["total_cu"] == 180.0
    assert "effort-over-budget" in bad["text"]
    assert "effort-unknown-kind" in bad["text"]
    assert "BLOCKED" in bad["text"]


def _six_beat_good_kwargs():
    return {"beats": [
        {"id": "come-in", "start_s": 0.0, "end_s": 0.8,
         "action": "a soft light slides in"},
        {"id": "get-ready", "start_s": 0.8, "end_s": 1.4,
         "action": "calligraphy settles"},
        {"id": "main-action", "start_s": 1.4, "end_s": 3.2,
         "action": "dua line written"},
        {"id": "result-grows", "start_s": 1.5, "end_s": 3.3,
         "action": "light grows"},
        {"id": "finish-leave", "start_s": 3.2, "end_s": 4.2,
         "action": "scene dims away"},
        {"id": "aftermath", "start_s": 3.5, "end_s": 6.0,
         "action": "glow remains"}], "duration": 6.0}


def _six_beat_bad_kwargs():
    return {"beats": [
        {"id": "come-in", "start_s": 0.2, "end_s": 0.8,
         "action": "a soft light slides in"},
        {"id": "get-ready", "start_s": 0.8, "end_s": 1.4,
         "action": ""},
        {"id": "main-action", "start_s": 1.4, "end_s": 1.9,
         "action": "dua line written"},
        {"id": "result-grows", "start_s": 2.5, "end_s": 3.0,
         "action": "light grows"},
        {"id": "finish-leave", "start_s": 2.0, "end_s": 3.0,
         "action": "scene slides away"},
        {"id": "twist", "start_s": 3.0, "end_s": 3.1,
         "action": "a twist"}], "duration": 5.0}


def test_six_beat_good_plan_ships():
    from film_pipeline import six_beat_check, six_beat_plan
    plan = six_beat_plan(**_six_beat_good_kwargs())
    assert plan["ok"] is True
    assert plan["errors"] == 0 and plan["warnings"] == 0
    assert six_beat_check(plan)["ok"] is True


def test_six_beat_bad_plan_blocks_with_seven_errors():
    from film_pipeline import six_beat_check, six_beat_plan
    plan = six_beat_plan(**_six_beat_bad_kwargs())
    result = six_beat_check(plan)
    assert result["errors"] == 7
    assert result["warnings"] == 1
    assert {f["code"] for f in result["findings"]} == \
        {"six-beat-gap", "six-beat-no-action",
         "six-beat-main-action-short", "six-beat-no-overlap",
         "six-beat-missing-beat", "six-beat-unknown-beat",
         "six-beat-short-beat"}


def test_six_beat_check_rederives_findings():
    import copy
    from film_pipeline import six_beat_check, six_beat_plan
    plan = six_beat_plan(**_six_beat_bad_kwargs())
    edited = copy.deepcopy(plan)
    edited["findings"] = []
    edited["errors"] = 0
    assert six_beat_check(edited)["errors"] == 7


def test_six_beat_duplicate_order_and_window():
    from film_pipeline import six_beat_check, six_beat_plan
    beats = [dict(b) for b in _six_beat_good_kwargs()["beats"]]
    beats[1] = dict(beats[1], id="come-in")
    result = six_beat_check(six_beat_plan(beats, 6.0))
    assert any(f["code"] == "six-beat-duplicate-beat"
               for f in result["findings"])
    assert any(f["code"] == "six-beat-missing-beat"
               for f in result["findings"])
    beats = [dict(b) for b in _six_beat_good_kwargs()["beats"]]
    beats[0], beats[1] = beats[1], beats[0]
    result = six_beat_check(six_beat_plan(beats, 6.0))
    assert any(f["code"] == "six-beat-out-of-order"
               for f in result["findings"])
    beats = [dict(b) for b in _six_beat_good_kwargs()["beats"]]
    beats[2] = dict(beats[2], end_s=1.4)
    result = six_beat_check(six_beat_plan(beats, 6.0))
    assert any(f["code"] == "six-beat-bad-window"
               for f in result["findings"])


def test_six_beat_report_and_text():
    from film_pipeline import (six_beat_plan, six_beat_report,
                               six_beat_text)
    report = six_beat_report(six_beat_plan(**_six_beat_good_kwargs()))
    assert report["ok"] is True and report["errors"] == 0
    assert "SHIPS" in report["text"]
    bad = six_beat_report(six_beat_plan(**_six_beat_bad_kwargs()))
    assert bad["ok"] is False and bad["errors"] == 7
    assert bad["by_code"]["six-beat-gap"] == 2
    assert "BLOCKED" in bad["text"]
    assert "six-beat-missing-beat" in bad["text"]
    assert "BLOCKED" in six_beat_text(
        six_beat_plan(**_six_beat_bad_kwargs()))


def test_six_beat_empty_plan_reports_one_error():
    from film_pipeline import six_beat_plan
    plan = six_beat_plan([], 6.0)
    assert plan["errors"] == 1
    assert plan["findings"][0]["code"] == "six-beat-empty-plan"


def test_six_beat_rejects_bad_duration():
    from film_pipeline import six_beat_plan
    for bad_duration in (0, -1.0, 121.0, "six"):
        try:
            six_beat_plan(_six_beat_good_kwargs()["beats"],
                          bad_duration)
        except ValueError:
            pass
        else:
            raise AssertionError(
                "duration %r must be rejected" % (bad_duration,))


def _project_truth_good_kwargs():
    return {
        "name": "dua-rajab", "version": 2,
        "current_sha256": "b" * 64,
        "shots": [
            {"id": "s1", "start_s": 0.0, "duration_s": 4.0,
             "source": "dua.mp4", "kind": "video",
             "edited_by": "human"},
            {"id": "s2", "start_s": 4.0, "duration_s": 3.0,
             "source": "title", "kind": "generated",
             "edited_by": "agent", "edited_version": 2,
             "template": "title",
             "layers": ["background", "graphics", "text"]}],
        "text_clips": [{"id": "t1", "shot_id": "s1", "words": [
            {"text": "اللهم", "start_s": 0.0, "end_s": 1.0},
            {"text": "صل", "start_s": 1.0, "end_s": 2.0}]}],
        "snapshots": [
            {"version": 1, "timestamp": "2026-12-09T10:00:00Z",
             "sha256": "a" * 64},
            {"version": 2, "timestamp": "2026-12-09T10:05:00Z",
             "sha256": "b" * 64}],
        "export": {"format": "mp4", "loudness_lufs": -14.0}}


def _project_truth_bad_kwargs():
    return {
        "name": "", "version": 0, "current_sha256": "a" * 64,
        "shots": [
            {"id": "a", "start_s": 0.0, "duration_s": 4.0,
             "source": "dua.mp4", "kind": "video",
             "edited_by": "agent", "edited_version": 5},
            {"id": "a", "start_s": 3.0, "duration_s": 2.0,
             "source": "gen", "kind": "generated",
             "edited_by": "human"},
            {"id": "c", "start_s": 6.0, "duration_s": 2.0,
             "source": "", "kind": "hologram",
             "edited_by": "human"}],
        "text_clips": [{"id": "t1", "shot_id": "zzz", "words": [
            {"text": "x", "start_s": 0.0, "end_s": 0.0}]}],
        "snapshots": [
            {"version": 1, "timestamp": "2026-12-09T10:00:00Z",
             "sha256": "not-a-hash"},
            {"version": 1, "timestamp": "2026-12-09T10:05:00Z",
             "sha256": "c" * 64}],
        "export": {"format": ""}}


def _project_truth_warn_kwargs():
    kwargs = _project_truth_good_kwargs()
    kwargs = dict(kwargs)
    kwargs["version"] = 1
    kwargs["current_sha256"] = "a" * 64
    kwargs["shots"] = [dict(kwargs["shots"][0])]
    kwargs["text_clips"] = [{"id": "t1", "shot_id": "s1", "words": [],
                             "no_word_times": True}]
    kwargs["snapshots"] = [dict(kwargs["snapshots"][0])]
    kwargs["export"] = {"format": "mp4", "loudness_lufs": -13.0}
    return kwargs


def test_project_truth_good_plan_ships():
    from film_pipeline import (project_truth_check,
                               project_truth_coverage,
                               project_truth_plan)
    plan = project_truth_plan(_project_truth_good_kwargs())
    assert plan["ok"] is True
    assert plan["errors"] == 0 and plan["warnings"] == 0
    assert project_truth_check(plan)["ok"] is True
    coverage = project_truth_coverage()
    assert (coverage["total"], coverage["enforced"]) == (6, 6)


def test_project_truth_bad_plan_blocks_with_eighteen_errors():
    from film_pipeline import project_truth_check, project_truth_plan
    plan = project_truth_plan(_project_truth_bad_kwargs())
    result = project_truth_check(plan)
    assert result["errors"] == 18
    assert result["warnings"] == 0
    assert {f["code"] for f in result["findings"]} == {
        "project-truth-no-name",
        "project-truth-bad-version",
        "project-truth-duplicate-shot-id",
        "project-truth-generated-no-template",
        "project-truth-generated-no-layers",
        "project-truth-shot-no-source",
        "project-truth-shot-bad-kind",
        "project-truth-shot-overlap",
        "project-truth-shot-gap",
        "project-truth-snapshot-bad-hash",
        "project-truth-snapshot-not-increasing",
        "project-truth-snapshot-stale",
        "project-truth-hash-mismatch",
        "project-truth-agent-edit-no-snapshot",
        "project-truth-text-no-shot",
        "project-truth-word-bad-span",
        "project-truth-export-no-format",
        "project-truth-export-no-loudness"}


def test_project_truth_check_rederives_findings():
    import copy
    from film_pipeline import project_truth_check, project_truth_plan
    plan = project_truth_plan(_project_truth_bad_kwargs())
    edited = copy.deepcopy(plan)
    edited["findings"] = []
    edited["errors"] = 0
    assert project_truth_check(edited)["errors"] == 18


def test_project_truth_warn_plan_ships_with_two_warnings():
    from film_pipeline import project_truth_check, project_truth_plan
    plan = project_truth_plan(_project_truth_warn_kwargs())
    result = project_truth_check(plan)
    assert result["ok"] is True
    assert result["errors"] == 0 and result["warnings"] == 2
    assert [f["code"] for f in result["findings"]] == [
        "project-truth-text-no-word-times",
        "project-truth-loudness-outside"]


def test_project_truth_spot_rules():
    import copy
    from film_pipeline import project_truth_check, project_truth_plan
    kwargs = copy.deepcopy(_project_truth_good_kwargs())
    kwargs["shots"][1]["layers"] = []
    result = project_truth_check(project_truth_plan(kwargs))
    assert any(f["code"] == "project-truth-generated-no-layers"
               for f in result["findings"])
    kwargs = copy.deepcopy(_project_truth_good_kwargs())
    kwargs["shots"][1]["edited_version"] = 9
    result = project_truth_check(project_truth_plan(kwargs))
    assert any(f["code"] == "project-truth-agent-edit-no-snapshot"
               for f in result["findings"])
    kwargs = copy.deepcopy(_project_truth_good_kwargs())
    kwargs["current_sha256"] = "c" * 64
    result = project_truth_check(project_truth_plan(kwargs))
    assert any(f["code"] == "project-truth-hash-mismatch"
               for f in result["findings"])
    kwargs = copy.deepcopy(_project_truth_good_kwargs())
    kwargs["text_clips"][0]["words"][1]["end_s"] = 9.0
    result = project_truth_check(project_truth_plan(kwargs))
    assert any(f["code"] == "project-truth-word-out-of-shot"
               for f in result["findings"])
    kwargs = copy.deepcopy(_project_truth_good_kwargs())
    kwargs["shots"][1]["start_s"] = 5.0
    result = project_truth_check(project_truth_plan(kwargs))
    assert any(f["code"] == "project-truth-shot-gap"
               for f in result["findings"])
    kwargs = copy.deepcopy(_project_truth_good_kwargs())
    kwargs["shots"][1]["start_s"] = 3.0
    result = project_truth_check(project_truth_plan(kwargs))
    assert any(f["code"] == "project-truth-shot-overlap"
               for f in result["findings"])
    kwargs = copy.deepcopy(_project_truth_good_kwargs())
    kwargs["snapshots"] = []
    result = project_truth_check(project_truth_plan(kwargs))
    assert any(f["code"] == "project-truth-no-snapshots"
               for f in result["findings"])


def test_project_truth_report_and_text():
    from film_pipeline import (project_truth_plan,
                               project_truth_report, project_truth_text)
    report = project_truth_report(
        project_truth_plan(_project_truth_good_kwargs()))
    assert report["ok"] is True and report["errors"] == 0
    assert "SHIPS" in report["text"]
    bad = project_truth_report(
        project_truth_plan(_project_truth_bad_kwargs()))
    assert bad["ok"] is False and bad["errors"] == 18
    assert bad["by_code"]["project-truth-shot-gap"] == 1
    assert "BLOCKED" in bad["text"]
    assert "project-truth-hash-mismatch" in bad["text"]
    assert "BLOCKED" in project_truth_text(
        project_truth_plan(_project_truth_bad_kwargs()))


def test_project_truth_empty_project_reports_errors():
    from film_pipeline import project_truth_check, project_truth_plan
    result = project_truth_check(project_truth_plan({}))
    codes = {f["code"] for f in result["findings"]}
    assert "project-truth-no-name" in codes
    assert "project-truth-bad-version" in codes
    assert "project-truth-no-shots" in codes
    assert "project-truth-no-snapshots" in codes
    assert "project-truth-export-missing" in codes
    assert result["ok"] is False


def test_project_truth_rejects_non_dict():
    from film_pipeline import project_truth_check, project_truth_plan
    for bad in (None, [], "dua"):
        try:
            project_truth_plan(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(
                "project %r must be rejected" % (bad,))
    try:
        project_truth_check({"kind": "nope"})
    except ValueError:
        pass
    else:
        raise AssertionError("non project_truth plan must be rejected")


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
