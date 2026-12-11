"""Tests for film_character pose-grid spring player (v2 additions).

Run: python3 -m pytest test_film_character_v2.py
or: python3 test_film_character_v2.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_character import (  # noqa: E402
    BEAN_HEAD, POSE_GRID, bean_head_ellipse, blink_open_live,
    live_blink_schedule, pose_at_time, pose_grid_player,
    pose_spring_settle,
)


def test_bean_head_proportions():
    assert BEAN_HEAD["width_height_ratio"] == 0.84
    assert BEAN_HEAD["figure_units"] == 7.5
    rx, ry = bean_head_ellipse(52.0)
    assert ry == 26.0
    assert abs(rx - 0.84 * 26.0) < 1e-9
    assert rx < ry  # taller than wide


def test_pose_grid_has_eight_whole_poses():
    assert len(POSE_GRID) == 8
    for name in ("idle", "walk-a", "walk-b", "wave", "point", "reach",
                 "crouch", "look-up"):
        assert name in POSE_GRID
    # Whole contact poses: every pose defines every joint.
    joints = {"leg_l", "leg_r", "arm_l", "arm_r", "lean", "head"}
    for pose in POSE_GRID.values():
        assert set(pose) == joints


def test_pose_spring_settle_starts_big_settles_to_one():
    assert pose_spring_settle(0.0) == 1.08
    settled = pose_spring_settle(10.0)
    assert abs(settled - 1.0) < 1e-6


def test_pose_spring_settle_overshoots_below_one():
    # Under-damped: the factor dips below 1.0 once before settling.
    values = [pose_spring_settle(t / 10.0) for t in range(0, 21)]
    assert min(values) < 1.0
    assert values[0] == 1.08


def test_pose_at_time_cuts_never_crossfades():
    schedule = [(0.0, "idle"), (2.0, "wave"), (4.0, "point")]
    name, joints, since = pose_at_time(POSE_GRID, schedule, 2.0)
    assert name == "wave"
    assert joints == POSE_GRID["wave"]  # exact pose values, no blend
    assert since == 0.0
    name, joints, since = pose_at_time(POSE_GRID, schedule, 3.5)
    assert name == "wave" and since == 1.5
    name, _, _ = pose_at_time(POSE_GRID, schedule, 4.0)
    assert name == "point"


def test_pose_at_time_before_schedule_raises():
    try:
        pose_at_time(POSE_GRID, [(1.0, "idle")], 0.5)
    except ValueError:
        return
    raise AssertionError("time before first pose accepted")


def test_pose_at_time_unknown_pose_raises():
    try:
        pose_at_time(POSE_GRID, [(0.0, "no-such-pose")], 0.0)
    except KeyError:
        return
    raise AssertionError("unknown pose accepted")


def test_pose_grid_player_cut_plus_settle():
    schedule = [(0.0, "idle"), (1.0, "wave")]
    at_cut = pose_grid_player(POSE_GRID, schedule, 1.0)
    assert at_cut["pose"] == "wave"
    assert at_cut["joints"] == POSE_GRID["wave"]
    assert at_cut["settle"] == 1.08
    assert at_cut["t_since_cut"] == 0.0
    later = pose_grid_player(POSE_GRID, schedule, 11.0)
    assert later["pose"] == "wave"
    assert abs(later["settle"] - 1.0) < 1e-6


def test_live_blink_schedule_deterministic_and_gapped():
    a = live_blink_schedule(30.0, seed=7)
    b = live_blink_schedule(30.0, seed=7)
    assert a == b  # same seed, same schedule
    assert len(a) >= 4  # ~30 s / ~4 s gaps
    gaps = [b - a for a, b in zip(a, a[1:])]
    assert all(2.5 <= g <= 5.5 for g in gaps)
    assert all(0.0 <= t < 30.0 for t in a)
    other = live_blink_schedule(30.0, seed=8)
    assert other != a


def test_blink_open_live_closes_on_schedule():
    times = live_blink_schedule(30.0, seed=7)
    first = times[0]
    assert blink_open_live(first, 30.0, seed=7) is False
    assert blink_open_live(first + 0.11, 30.0, seed=7) is False
    assert blink_open_live(first + 0.13, 30.0, seed=7) is True
    assert blink_open_live(0.0, 30.0, seed=7) is True


def test_shot_cache_plan_renders_only_changed():
    from film_character import shot_cache_plan
    shots=[{"id":"s1","inputs":{"line":"hi"}},{"id":"s2","inputs":{"line":"yo"}}]
    first=shot_cache_plan(shots)
    assert first["render"]==2 and first["reuse"]==0
    cache={s["id"]:s["hash"] for s in first["plan"]}
    again=shot_cache_plan(shots,cache)
    assert again["reuse"]==2
    edited=[shots[0],{"id":"s2","inputs":{"line":"changed"}}]
    plan=shot_cache_plan(edited,cache)
    assert plan["render"]==1 and plan["plan"][1]["action"]=="render"


def test_shot_cache_plan_hash_is_order_insensitive():
    from film_character import shot_cache_plan
    a=shot_cache_plan([{"id":"s","inputs":{"x":1,"y":2}}])["plan"][0]["hash"]
    b=shot_cache_plan([{"id":"s","inputs":{"y":2,"x":1}}])["plan"][0]["hash"]
    assert a==b


def test_silhouette_iou_distinctness():
    from film_character import silhouette_iou
    a=[[1,1,0],[1,1,0]]
    same=silhouette_iou(a,a)
    assert same["iou"]==1.0 and same["warn"] is True
    b=[[0,0,1],[0,0,1]]
    diff=silhouette_iou(a,b)
    assert diff["iou"]==0.0 and diff["distinct"] is True
    try:
        silhouette_iou(a,[[1]])
        raise AssertionError("shape mismatch must raise")
    except ValueError:
        pass


def test_avatar_part_plan_order_and_required():
    from film_character import avatar_part_plan
    plan = avatar_part_plan({
        "mouth": {"anchor": (0.5, 0.4)}, "eyes": {"anchor": (0.5, 0.35)},
        "face": {}, "body": {}, "front_hair": {"sway": 0.7},
        "back_hair": {"sway": 0.9}}, canvas=(1000, 1000))
    assert plan["draw_order"] == ["back_hair", "body", "face", "eyes",
                                  "mouth", "front_hair"]
    assert plan["parts"][3]["anchor_px"] == (500.0, 350.0)
    for bad in ({"body": {}}, {"body": {}, "face": {}, "eyes": {},
                               "mouth": {}, "hat": {}},
                {"body": {}, "face": {}, "eyes": {},
                 "mouth": {"anchor": (1.2, 0.5)}}):
        try:
            avatar_part_plan(bad)
            raise AssertionError("bad parts must raise")
        except ValueError:
            pass


def test_avatar_idle_pose_loops_exactly():
    from film_character import avatar_idle_pose
    assert avatar_idle_pose(0) == avatar_idle_pose(14.0)
    assert avatar_idle_pose(3.5) == avatar_idle_pose(17.5)
    mid = avatar_idle_pose(3.5)          # quarter loop: head turned
    assert mid["head_turn"] > 0.5 and 0 <= mid["breath"] <= 1
    assert all(-1 <= avatar_idle_pose(t / 10)[k] <= 1
               for t in range(140) for k in
               ("head_turn", "gaze_x", "gaze_y", "sway"))


def test_avatar_idle_pose_rejects_bad_time():
    from film_character import avatar_idle_pose
    for bad in ((-1,), (float("nan"),)):
        try:
            avatar_idle_pose(*bad)
            raise AssertionError("bad t must raise")
        except ValueError:
            pass


def test_face_anchor_check_geometry():
    from film_character import face_anchor_check
    r=face_anchor_check((0.4,0.35),(0.6,0.36),(0.5,0.55))
    assert r["eye_separation"]==0.2 and r["centre_x"]==0.5
    assert 0.9<r["mouth_drop_ratio"]<1.1
    for bad in (((0.6,0.35),(0.4,0.35),(0.5,0.55)),
                ((0.4,0.35),(0.6,0.35),(0.5,0.30)),
                ((0.4,0.35),(0.6,0.35),(0.9,0.55)),
                ((0.49,0.35),(0.51,0.35),(0.5,0.55))):
        try:
            face_anchor_check(*bad); raise AssertionError("bad anchors")
        except ValueError: pass


def test_timeline_motion_returns_to_natural():
    from film_character import timeline_motion_value
    ev=[{"kind":"blink","at":1.0,"duration":0.3},
        {"kind":"lean","at":2.0,"duration":1.0,"amount":0.5}]
    assert timeline_motion_value(ev,0.5)=={"blink":0.0,"lean":0.0,"sway":0.0}
    assert timeline_motion_value(ev,1.15)["blink"]==1.0
    assert timeline_motion_value(ev,2.5)["lean"]==0.5
    assert timeline_motion_value(ev,3.0)["lean"]==0.0


def test_timeline_motion_rejects_overlap_and_unknown():
    from film_character import timeline_motion_value
    for bad in ([{"kind":"blink","at":1.0,"duration":0.4},
                 {"kind":"blink","at":1.2,"duration":0.4}],
                [{"kind":"jump","at":0.0}],
                [{"kind":"sway","at":-1.0}]):
        try:
            timeline_motion_value(bad,0.0); raise AssertionError("bad events")
        except ValueError: pass


def test_coordinate_accuracy_gate():
    from film_character import coordinate_accuracy_check
    r=coordinate_accuracy_check([((0.5,0.5),(0.505,0.5)),((0.2,0.8),(0.2,0.8))])
    assert r["passed"] and r["count"]==2 and r["max_error_seen"]==0.005
    assert not coordinate_accuracy_check([((0.5,0.5),(0.55,0.5))])["passed"]


def test_coordinate_accuracy_rejects_bad():
    from film_character import coordinate_accuracy_check
    for bad in ([], [((1.2,0.5),(0.5,0.5))]):
        try:
            coordinate_accuracy_check(bad); raise AssertionError("bad readings")
        except ValueError: pass


def test_pose_review_plan_cells():
    from film_character import pose_review_plan
    r=pose_review_plan(cols=4)
    assert r["rows"]==2 and r["cells"][0]=={"pose":"rest","row":0,"col":0}
    assert r["cells"][-1]["pose"]=="hair_sway" and r["cells"][-1]["row"]==1
    for bad in (("blink",), ("rest","rest"), ("rest","jump")):
        try:
            pose_review_plan(bad); raise AssertionError("bad poses")
        except ValueError: pass

def test_illustration_layer_plan_order():
    from film_character import illustration_layer_plan
    r=illustration_layer_plan([
        {"name":"background","motion":"static","clean_plate":True},
        {"name":"character","motion":"rig"},
        {"name":"foreground","motion":"particles"}])
    assert r["composite_order"]==["background","character","foreground"]


def test_illustration_layer_plan_rejects_bad():
    from film_character import illustration_layer_plan
    for bad in ([{"name":"character","motion":"rig"}],
                [{"name":"character","motion":"rig"},
                 {"name":"background","motion":"static","clean_plate":True}],
                [{"name":"background","motion":"static"},
                 {"name":"character","motion":"rig"}],
                [{"name":"background","motion":"static","clean_plate":True},
                 {"name":"character","motion":"fly"}]):
        try:
            illustration_layer_plan(bad); raise AssertionError("bad layers")
        except ValueError: pass


def test_avatar_output_plan_contracts():
    from film_character import avatar_output_plan
    assert avatar_output_plan("idle_loop",loop_s=8)["seamless"]
    assert avatar_output_plan("talk",voice_s=12.5)["duration_s"]==12.5
    assert avatar_output_plan("packed_web")["duration_s"] is None
    for kw in (("idle_loop",{}),("talk",{"voice_s":5,"duration_s":6}),
               ("packed_web",{"loop_s":4}),("gif",{})):
        try:
            avatar_output_plan(kw[0],**kw[1]); raise AssertionError("bad output")
        except ValueError: pass


def test_state_machine_plan_ok():
    from film_character import state_machine_plan
    r=state_machine_plan({"speed":"number","jump":"trigger","talking":"bool"},
        [{"name":"locomotion","blend_input":"speed"},"air","talk"],
        [{"from":"any","to":"air","when":("jump","==",True),"crossfade_s":0.1},
         {"from":"air","to":"locomotion","exit_time":0.9},
         {"from":"locomotion","to":"talk","when":("talking","==",True)},
         {"from":"talk","to":"locomotion","when":("talking","==",False)}],
        entry="locomotion")
    assert r["blends"]=={"locomotion":"speed"} and len(r["transitions"])==4


def test_state_machine_plan_rejects_bad():
    from film_character import state_machine_plan
    base=({"speed":"number"}, ["idle","walk"],
          [{"from":"idle","to":"walk","when":("speed",">",0.1)}], "idle")
    for args in [({"x":"dial"},["a"],[],"a"),
                 ({"speed":"number"},[{"name":"a","blend_input":"nope"}],[],"a"),
                 ({"speed":"number"},["a","b"],[],"a"),
                 ({"speed":"number"},["a","b"],[{"from":"a","to":"b","exit_time":1.5}],"a"),
                 ({"go":"trigger"},["a","b"],[{"from":"a","to":"b","when":("go",">",1)}],"a")]:
        try:
            state_machine_plan(*args[:3],entry=args[3]); raise AssertionError("bad sm")
        except ValueError: pass


def test_blend1d_weights():
    from film_character import blend1d_weights
    assert blend1d_weights([0,2,6],-1)==[1.0,0.0,0.0]
    assert blend1d_weights([0,2,6],1)==[0.5,0.5,0.0]
    assert blend1d_weights([0,2,6],4)==[0.0,0.5,0.5]
    assert abs(sum(blend1d_weights([0,2,6],3.3))-1)<1e-12
    for bad in ([1],[2,1],[1,1]):
        try:
            blend1d_weights(bad,0); raise AssertionError("bad thresholds")
        except ValueError: pass


def test_duplicate_frame_plan_independent():
    from film_character import duplicate_frame_plan
    frames=[{"id":"a","layers":{"ink":[1,2]}},{"id":"b","layers":{}}]
    out=duplicate_frame_plan(frames,"a","a2")
    assert [f["id"] for f in out]==["a","a2","b"]
    out[1]["layers"]["ink"].append(3)
    assert out[0]["layers"]["ink"]==[1,2] and frames[0]["layers"]["ink"]==[1,2]

def test_duplicate_frame_plan_rejects_bad():
    from film_character import duplicate_frame_plan
    frames=[{"id":"a","layers":{}}]
    for args in [(frames,"zz","c"),(frames,"a","a"),([{"id":"a"},{"id":"a"}],"a","c")]:
        try:
            duplicate_frame_plan(*args); raise AssertionError("bad dup")
        except ValueError: pass

def test_history_stack_plan():
    from film_character import history_stack_plan
    r=history_stack_plan([("push","draw"),("push","fill"),("undo",),("push","shade"),("redo",)],capacity=10)
    assert r["entries"]==["draw","shade"] and r["current"]=="shade" and r["log"][-1]==("redo",None)
    r=history_stack_plan([("push",str(i)) for i in range(5)]+[("undo",)]*9,capacity=3)
    assert r["entries"]==["2","3","4"] and r["current"]=="2"
    for bad in ([("jump",)],[("push","")]):
        try:
            history_stack_plan(bad); raise AssertionError("bad history")
        except ValueError: pass


def test_layer_timeline_plan_defaults():
    from film_character import layer_timeline_plan
    plan=layer_timeline_plan([{"name":"bg"},{"name":"hero","start_s":1,"end_s":3,"opacity":0.5,"transform":{"x":10,"rz":15}}],4)
    assert [l["name"] for l in plan["layers"]]==["bg","hero"]
    assert plan["layers"][0]["transform"]["scale"]==1.0
    assert plan["layers"][1]["transform"]["x"]==10 and plan["layers"][1]["visible"] is True

def test_layer_state_at_windows():
    from film_character import layer_timeline_plan, layer_state_at
    plan=layer_timeline_plan([{"name":"bg"},{"name":"hero","start_s":1,"end_s":3},{"name":"ghost","visible":False}],4)
    assert [l["name"] for l in layer_state_at(plan,0)]==["bg"]
    assert [l["name"] for l in layer_state_at(plan,2)]==["bg","hero"]
    assert layer_state_at(plan,2)[1]["local_t"]==1.0
    assert [l["name"] for l in layer_state_at(plan,4)]==["bg"]
    try:
        layer_state_at(plan,5); raise AssertionError("bad t")
    except ValueError: pass

def test_layer_timeline_plan_rejects_bad():
    from film_character import layer_timeline_plan
    for layers,dur in [([],4),([{"name":"a"},{"name":"a"}],4),([{"name":"a","start_s":3,"end_s":3}],4),
                       ([{"name":"a","end_s":9}],4),([{"name":"a","opacity":2}],4),
                       ([{"name":"a","transform":{"scale":0}}],4),([{"name":"a","transform":{"blur":1}}],4)]:
        try:
            layer_timeline_plan(layers,dur); raise AssertionError("bad layers")
        except ValueError: pass


def test_solo_visibility_plan():
    from film_character import solo_visibility_plan
    nodes=[{"name":"root"},{"name":"hero","parent":"root"},{"name":"cape","parent":"hero"},
           {"name":"bg","parent":"root"},{"name":"secret","parent":"root","visible":False}]
    assert solo_visibility_plan(nodes)["shown"]==["root","hero","cape","bg"]
    r=solo_visibility_plan(nodes,["hero"])
    assert r["shown"]==["root","hero","cape"] and r["hidden"]==["bg","secret"]

def test_editable_scene_plan():
    from film_character import editable_scene_plan
    scene={"duration_s":4,"layers":[{"name":"bg","keyframes":[]},
        {"name":"hero","parent":"bg","keyframes":[{"t":2,"property":"x","value":10},{"t":0,"property":"x","value":0}]}]}
    plan=editable_scene_plan(scene)
    assert plan["layer_count"]==2 and plan["keyframe_count"]==2
    assert [k["t"] for k in plan["layers"][1]["keyframes"]]==[0.0,2.0]

def test_solo_and_scene_reject_bad():
    from film_character import solo_visibility_plan, editable_scene_plan
    for fn in (lambda: solo_visibility_plan([{"name":"a","parent":"b"},{"name":"b","parent":"a"}]),
               lambda: solo_visibility_plan([{"name":"a"}],["zz"]),
               lambda: editable_scene_plan({"duration_s":4,"layers":[{"name":"a","keyframes":[{"t":9,"property":"x","value":1}]}]}),
               lambda: editable_scene_plan({"duration_s":4,"layers":[{"name":"a","keyframes":[{"t":1,"property":"blur","value":1}]}]}),
               lambda: editable_scene_plan({"duration_s":4,"layers":[{"name":"a","keyframes":[{"t":1,"property":"x","value":object()}]}]})):
        try:
            fn(); raise AssertionError("bad scene")
        except ValueError: pass


def test_inbetween_plan():
    from film_character import inbetween_plan
    r=inbetween_plan([2,5],8)
    assert r["key_count"]==2 and r["inbetween_count"]==2 and r["hold_count"]==4
    assert r["frames"][3]=={"frame":3,"kind":"inbetween","from":2,"to":5,"t":1/3}
    assert r["frames"][0]["kind"]=="hold" and r["frames"][7]["from"]==5

def test_shared_timeline_plan():
    from film_character import shared_timeline_plan
    r=shared_timeline_plan([{"name":"move","kind":"keyframe","frames":[0,12]},
                            {"name":"draw","kind":"drawing","frames":[0,6,12]}],1.0,24)
    assert r["total_frames"]==24 and r["counts"]=={"keyframe":1,"drawing":1}

def test_inbetween_and_shared_reject_bad():
    from film_character import inbetween_plan, shared_timeline_plan
    for fn in (lambda: inbetween_plan([5,2],8), lambda: inbetween_plan([8],8),
               lambda: shared_timeline_plan([{"name":"a","kind":"audio","frames":[]}],1,24),
               lambda: shared_timeline_plan([{"name":"a","kind":"drawing","frames":[24]}],1,24),
               lambda: shared_timeline_plan([{"name":"a","kind":"drawing","frames":[3,3]}],1,24)):
        try:
            fn(); raise AssertionError("bad timeline")
        except ValueError: pass

def test_symbol_swap_plan():
    from film_character import symbol_swap_plan
    lib={"hero_a":{"w":100,"h":200},"hero_b":{"w":50,"h":200}}
    r=symbol_swap_plan(lib,[{"name":"h1","symbol":"hero_a","x":10,"y":20,"scale":2}],{"h1":"hero_b"})
    o=r["instances"][0]
    assert o["symbol"]=="hero_b" and (o["x"],o["y"],o["scale"])==(10.0,20.0,2.0)
    assert o["w"]==100 and o["size_ratio"]==(0.5,1.0) and r["swap_count"]==1

def test_nine_slice_plan():
    from film_character import nine_slice_plan
    r=nine_slice_plan((100,80),(10,10,10,10),(200,80))
    assert len(r["regions"])==9 and r["centre_scale"]==(180/80,1.0)
    corner=r["regions"][0]; centre=r["regions"][4]
    assert corner["kind"]=="corner" and corner["dst"]==(0,0,10,10)
    assert centre["kind"]=="centre" and centre["dst"]==(10,10,190,70)

def test_symbol_and_slice_reject_bad():
    from film_character import symbol_swap_plan, nine_slice_plan
    for fn in (lambda: symbol_swap_plan({"a":{"w":1,"h":1}},[{"name":"x","symbol":"zz"}]),
               lambda: symbol_swap_plan({"a":{"w":1,"h":1}},[{"name":"x","symbol":"a"}],{"y":"a"}),
               lambda: nine_slice_plan((20,20),(10,0,10,0),(100,100)),
               lambda: nine_slice_plan((100,100),(30,0,30,0),(50,100))):
        try:
            fn(); raise AssertionError("bad symbol/slice")
        except ValueError: pass

def test_coedit_conflict_plan():
    from film_character import coedit_conflict_plan
    r=coedit_conflict_plan([
        {"actor":"human","param":"arm","value":10,"base":0},
        {"actor":"agent","param":"head","value":5,"base":0},
        {"actor":"agent","param":"arm","value":99,"base":0},
        {"actor":"human","param":"arm","value":10,"base":0}])
    assert r["revision"]==2 and len(r["applied"])==2
    assert len(r["conflicts"])==1 and r["conflicts"][0]["kept"]["value"]==10
    assert len(r["duplicates"])==1 and not r["clean"]

def test_mesh_weight_plan():
    from film_character import mesh_weight_plan
    r=mesh_weight_plan([{"id":"v1","weights":{"arm":0.75,"torso":0.25}},
                        {"id":"v2","weights":{"torso":1.0}}])
    assert r["vertex_count"]==2 and r["deformers"]==["arm","torso"]
    assert r["vertices"][0]["top_deformer"]=="arm"

def test_coedit_and_mesh_reject_bad():
    from film_character import coedit_conflict_plan, mesh_weight_plan
    for fn in (lambda: coedit_conflict_plan([{"actor":"a","param":"x","value":1,"base":5}]),
               lambda: mesh_weight_plan([{"id":"v","weights":{"a":0.5}}]),
               lambda: mesh_weight_plan([{"id":"v","weights":{"a":0,"b":1.0}}]),
               lambda: mesh_weight_plan([{"id":"v","weights":{"a":1.0}}],max_influences=0)):
        try:
            fn(); raise AssertionError("bad coedit/mesh")
        except ValueError: pass


def test_weight_prune_plan():
    from film_character import weight_prune_plan
    r=weight_prune_plan([{"id":"v1","weights":{"arm":0.9,"torso":0.095,"hair":0.005}}],threshold=0.01)
    v=r["vertices"][0]
    assert set(v["weights"])=={"arm","torso"} and abs(sum(v["weights"].values())-1)<1e-9
    assert v["removed"]=={"hair":0.005} and r["total_removed_weight"]==0.005
    r2=weight_prune_plan([{"id":"v","weights":{"a":0.001,"b":0.0005}}],threshold=0.01)
    assert r2["vertices"][0]["weights"]=={"a":1.0}

def test_bounded_profile_plan():
    from film_character import bounded_profile_plan
    r=bounded_profile_plan([{"name":"arm","kind":"bone"},{"name":"fx","kind":"physics"}],{"bone"})
    assert [x["name"] for x in r["editable"]]==["arm"]
    assert r["inspection_only"]==[{"name":"fx","kind":"physics"}]
    assert not r["exportable"] and r["coverage"]==0.5

def test_prune_and_profile_reject_bad():
    from film_character import weight_prune_plan, bounded_profile_plan
    for fn in (lambda: weight_prune_plan([],threshold=0.01),
               lambda: weight_prune_plan([{"id":"v","weights":{"a":-1}}]),
               lambda: bounded_profile_plan([{"name":"x"}],{"bone"}),
               lambda: bounded_profile_plan([{"name":"x","kind":"bone"},{"name":"x","kind":"bone"}],{"bone"})):
        try:
            fn(); raise AssertionError("bad prune/profile")
        except ValueError: pass


def test_semantic_layer_plan():
    from film_character import semantic_layer_plan
    r=semantic_layer_plan([{"name":"hair","visible_fraction":1.0},
        {"name":"face","visible_fraction":0.7,"occluded_by":["hair"]}],
        required=["hair","face","eyes"])
    assert r["layer_count"]==2 and r["needs_completion"]==["face"]
    assert r["missing_required"]==["eyes"] and not r["complete"]
    assert abs(r["layers"][1]["hidden_fraction"]-0.3)<1e-9

def test_drawing_order_plan():
    from film_character import drawing_order_plan
    r=drawing_order_plan([{"name":"hair","depth":3},{"name":"face","depth":2},
                          {"name":"body","depth":1}])
    assert r["order_back_to_front"]==["body","face","hair"] and r["unambiguous"]
    r2=drawing_order_plan([{"name":"a","depth":1},{"name":"b","depth":1}])
    assert r2["ambiguous_pairs"]==[["a","b"]] and not r2["unambiguous"]

def test_semantic_and_order_reject_bad():
    from film_character import semantic_layer_plan, drawing_order_plan
    for fn in (lambda: semantic_layer_plan([]),
               lambda: semantic_layer_plan([{"name":"x","visible_fraction":1.5}]),
               lambda: semantic_layer_plan([{"name":"x","visible_fraction":0.5,"occluded_by":["ghost"]}]),
               lambda: drawing_order_plan([{"name":"x"}]),
               lambda: drawing_order_plan([{"name":"x","depth":1},{"name":"x","depth":2}])):
        try:
            fn(); raise AssertionError("bad semantic/order")
        except ValueError: pass


def test_live_face_plan_defaults():
    from film_character import live_face_plan, live_face_check
    p = live_face_plan(seed=7, feeling="neutral", talking=True)
    assert not live_face_check(p)
    assert 6.0 <= p["loop_s"] <= 9.0
    assert len(p["blinks"]) == 2
    assert p["gaze"][0]["t"] == 0.0 and p["gaze"][-1]["t"] == p["loop_s"]
    assert (p["gaze"][0]["x"], p["gaze"][0]["y"]) == \
        (p["gaze"][-1]["x"], p["gaze"][-1]["y"])
    assert 8 <= p["mouth"]["syllables"] <= 14
    assert 3.0 <= abs(p["head_tilt_deg"]) <= 6.0
    assert 1.0 <= p["breath_units"] <= 2.0
    assert 3.0 <= p["breath_s"] <= 5.0
    assert p["lid_clip_margin"] == 2.0 and p["lower_lid_rise"] == 0.15

def test_live_face_blink_curve_asymmetric():
    from film_character import live_face_plan, live_face_sample
    p = live_face_plan(seed=7)
    s0 = p["blinks"][0]["start"]
    assert abs(live_face_sample(p, s0 + 0.055)["lid_open"] - 0.5) < 1e-9
    assert live_face_sample(p, s0 + 0.13)["lid_open"] == 0.0
    assert live_face_sample(p, s0 + 0.13)["lower_lid_rise"] == 0.15
    assert live_face_sample(p, s0 + 0.34)["lid_open"] == 1.0
    assert live_face_sample(p, s0 + 0.34)["lower_lid_rise"] == 0.0
    # Same 0.05 s into close drops the lid more than into reopen
    # raises it: reopen is slower than close.
    close_drop = 1.0 - live_face_sample(p, s0 + 0.05)["lid_open"]
    reopen_rise = live_face_sample(p, s0 + 0.20)["lid_open"]
    assert close_drop > reopen_rise > 0.0

def test_live_face_blink_gaps_include_wrap():
    from film_character import live_face_plan
    for seed in range(20):
        p = live_face_plan(seed=seed)
        starts = sorted(b["start"] for b in p["blinks"])
        gaps = [b - a for a, b in zip(starts, starts[1:])]
        gaps.append(p["loop_s"] - starts[-1] + starts[0])
        for g in gaps:
            assert 3.0 <= g <= 4.0, (seed, gaps)

def test_live_face_feelings():
    from film_character import live_face_plan, live_face_sample
    tired = live_face_plan(seed=3, feeling="tired")
    assert max(live_face_sample(tired, t / 20.0)["lid_open"]
               for t in range(140)) == 0.65
    sad = live_face_plan(seed=3, feeling="sad")
    assert max(live_face_sample(sad, t / 20.0)["lid_open"]
               for t in range(140)) == 0.9
    happy = live_face_plan(seed=3, feeling="happy")
    assert max(live_face_sample(happy, t / 20.0)["cheek_up"]
               for t in range(140)) > 0.9
    focused = live_face_plan(seed=11, feeling="focused")
    assert len(focused["blinks"]) == 1
    assert 6.0 <= focused["loop_s"] <= 8.0

def test_live_face_gaze_holds_and_loop_seam():
    from film_character import live_face_plan, live_face_sample
    for seed in range(10):
        p = live_face_plan(seed=seed, talking=True)
        for a, b in zip(p["gaze"], p["gaze"][1:]):
            assert b["t"] - a["t"] - 0.5 >= 1.0 - 1e-9
        s0, s1 = live_face_sample(p, 0.0), live_face_sample(p, p["loop_s"])
        assert s0["gaze"] == s1["gaze"] == (0.0, 0.0)
        assert s0["lid_open"] == s1["lid_open"]

def test_live_face_talking_mouth():
    from film_character import live_face_plan, live_face_sample
    p = live_face_plan(seed=7, talking=True, syllables=10)
    assert p["mouth"]["syllables"] == 10
    assert live_face_sample(p, 0.6)["mouth_open"] > 0.5
    assert live_face_sample(p, 0.4)["mouth_open"] == 0.0
    assert live_face_sample(p, 3.0)["mouth_open"] == 0.0
    q = live_face_plan(seed=7, talking=False)
    assert all(live_face_sample(q, t / 10.0)["mouth_open"] == 0.0
               for t in range(70))

def test_live_face_check_catches_tampering():
    from film_character import live_face_plan, live_face_check
    import copy
    p = live_face_plan(seed=7, talking=True)
    assert not live_face_check(p)
    q = copy.deepcopy(p)
    q["blinks"][0]["close_s"] = 0.05
    assert any("close" in i for i in live_face_check(q))
    q = copy.deepcopy(p)
    q["blinks"][0]["reopen_s"] = 0.05
    assert any("reopen" in i for i in live_face_check(q))
    q = copy.deepcopy(p)
    q["loop_s"] = 12.0
    assert any("loop_s" in i for i in live_face_check(q))
    q = copy.deepcopy(p)
    q["gaze"][-1]["x"] = 0.5
    assert any("last gaze key" in i for i in live_face_check(q))
    q = copy.deepcopy(p)
    q["mouth"]["syllables"] = 20
    assert any("syllables" in i for i in live_face_check(q))
    q = copy.deepcopy(p)
    q["lid_rest"] = 0.5
    assert any("lid_rest" in i for i in live_face_check(q))

def test_live_face_rejects_bad_inputs():
    from film_character import live_face_plan
    for fn in (lambda: live_face_plan(feeling="angry"),
               lambda: live_face_plan(talking=True, syllables=5),
               lambda: live_face_plan(talking=True, syllables=20),
               lambda: live_face_plan(talking=False, syllables=10),
               lambda: live_face_plan(head_tilt_deg=10.0),
               lambda: live_face_plan(breath_units=3.0),
               lambda: live_face_plan(breath_s=9.0)):
        try:
            fn(); raise AssertionError("bad live face")
        except ValueError: pass

def test_live_face_report_and_text():
    from film_character import live_face_plan, live_face_report, live_face_text
    p = live_face_plan(seed=7, feeling="neutral", talking=True)
    r = live_face_report(p)
    assert r["passes"] and r["issues"] == [] and r["blink_count"] == 2
    assert r["talk_s"] == round(p["mouth"]["syllables"] * 0.18, 3)
    txt = live_face_text(p)
    assert "live face" in txt and "passes" in txt and "neutral" in txt


def test_follow_through_plan_defaults():
    from film_character import follow_through_check, follow_through_plan
    parent = [{"t": 0.0, "value": 0.0}, {"t": 1.0, "value": 10.0},
              {"t": 2.0, "value": 0.0}]
    p = follow_through_plan(parent, [{"name": "head", "own": 0.0}],
                            duration_s=2.0)
    assert p["delay_ms"] == 110.0 and p["strength"] == 0.45
    assert follow_through_check(p) == []


def test_follow_through_rejects_bad_ranges():
    from film_character import follow_through_plan
    parent = [{"t": 0.0, "value": 0.0}, {"t": 1.0, "value": 5.0}]
    kids = [{"name": "head", "own": 0.0}]
    for fn in (lambda: follow_through_plan(parent, kids, 1.0, delay_ms=59),
               lambda: follow_through_plan(parent, kids, 1.0, delay_ms=151),
               lambda: follow_through_plan(parent, kids, 1.0, strength=0.29),
               lambda: follow_through_plan(parent, kids, 1.0, strength=0.61),
               lambda: follow_through_plan(
                   parent, [{"name": "head", "own": 0.0,
                             "delay_ms": 200}], 1.0),
               lambda: follow_through_plan(
                   parent, [{"name": "head", "own": 0.0},
                            {"name": "head", "own": 1.0}], 1.0),
               lambda: follow_through_plan(
                   [{"t": 0.0, "value": 0.0},
                    {"t": 0.5, "value": 5.0}], kids, 1.0),
               lambda: follow_through_plan(parent, [], 1.0),
               lambda: follow_through_plan(parent, kids, 0.0)):
        try:
            fn(); raise AssertionError("bad follow-through")
        except ValueError: pass


def test_follow_through_sample_math():
    # Head rule from the study: head(t) = own(t) - 0.45*lean(t-0.11).
    from film_character import follow_through_plan, follow_through_sample
    parent = [{"t": 0.0, "value": 0.0}, {"t": 1.0, "value": 10.0},
              {"t": 2.0, "value": 0.0}]
    p = follow_through_plan(parent, [{"name": "head", "own": 0.0}],
                            duration_s=2.0)
    # t=1.0: lean(0.89) = 8.9 -> head = -0.45*8.9 = -4.005.
    assert follow_through_sample(p, 1.0)["values"]["head"] == -4.005
    # t=2.0: lean(1.89) = 1.1 -> head = -0.495.
    assert follow_through_sample(p, 2.0)["values"]["head"] == -0.495


def test_follow_through_clamps_before_delay():
    from film_character import follow_through_plan, follow_through_sample
    parent = [{"t": 0.0, "value": 5.0}, {"t": 1.0, "value": 15.0}]
    p = follow_through_plan(parent, [{"name": "head", "own": 0.0}],
                            duration_s=1.0)
    # t=0.05 < 0.11 s delay: reads parent(0) = 5 -> -0.45*5 = -2.25.
    assert follow_through_sample(p, 0.05)["values"]["head"] == -2.25


def test_follow_through_child_override_and_track_own():
    from film_character import follow_through_plan, follow_through_sample
    parent = [{"t": 0.0, "value": 0.0}, {"t": 1.0, "value": 10.0}]
    own = [{"t": 0.0, "value": 2.0}, {"t": 1.0, "value": 4.0}]
    p = follow_through_plan(
        parent, [{"name": "arm", "own": own, "delay_ms": 150,
                  "strength": 0.6}], duration_s=1.0)
    # t=1.0: own(1.0)=4, lean(0.85)=8.5 -> 4 - 0.6*8.5 = -1.1.
    assert follow_through_sample(p, 1.0)["values"]["arm"] == -1.1


def test_follow_through_check_dead_delay():
    from film_character import (follow_through_check, follow_through_plan)
    parent = [{"t": 0.0, "value": 3.0}, {"t": 1.0, "value": 3.0}]
    p = follow_through_plan(parent, [{"name": "head", "own": 0.0}],
                            duration_s=1.0)
    issues = follow_through_check(p)
    assert len(issues) == 1 and "dead delay" in issues[0]


def test_follow_through_loop_seam():
    from film_character import (follow_through_check, follow_through_plan,
                                follow_through_sample)
    good_parent = [{"t": 0.0, "value": 0.0}, {"t": 1.0, "value": 8.0},
                   {"t": 2.0, "value": 0.0}]
    good = follow_through_plan(good_parent, [{"name": "head", "own": 0.0}],
                               duration_s=2.0, loop=True)
    assert follow_through_check(good) == []
    assert (follow_through_sample(good, 0.0)["values"]["head"] ==
            follow_through_sample(good, 2.0)["values"]["head"])
    bad_parent = [{"t": 0.0, "value": 0.0}, {"t": 1.0, "value": 8.0},
                  {"t": 2.0, "value": 5.0}]
    bad = follow_through_plan(bad_parent, [{"name": "head", "own": 0.0}],
                              duration_s=2.0, loop=True)
    assert any("loop seam" in i for i in follow_through_check(bad))


def test_follow_through_report_and_text():
    from film_character import (follow_through_plan, follow_through_report,
                                follow_through_text)
    parent = [{"t": 0.0, "value": 0.0}, {"t": 1.0, "value": 10.0},
              {"t": 2.0, "value": 0.0}]
    p = follow_through_plan(parent, [{"name": "head", "own": 0.0}],
                            duration_s=2.0)
    r = follow_through_report(p)
    assert r["passes"] and r["issues"] == [] and r["children"] == ["head"]
    assert r["max_deviation"] == 4.455  # grid t=1.10: lean(0.99)=9.9
    txt = follow_through_text(p)
    assert "follow-through" in txt and "110 ms" in txt and "passes" in txt


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
