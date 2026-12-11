"""Tests for film_composite ink / composer / alpha-cutout (v2).

Run: python3 -m pytest test_film_composite_v2.py
or: python3 test_film_composite_v2.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from film_composite import (  # noqa: E402
    BLOOM_STRENGTH, COMPOSER_ORDER, GRAIN_ENABLED,
    INK_WIDTH_FAR_PX, INK_WIDTH_NEAR_PX, STACKED_ALPHA,
    composer_pipeline, edge_unmix, ink_width_px, measure_plate,
    stacked_alpha_frame, stacked_alpha_plan, tonemap_neutral,
    chunk_plan, resolution_scale_plan, under_layer_bloom,
    property_keyframe_plan, project_validation_plan,
    lut_cube_plan, track_mix_plan, proxy_plan, snap_plan,
    transition_clip_plan, linked_clip_move_plan,
    edit_graph_plan, frame_increment_move_plan,
    transactional_edit_plan, asset_licence_plan,
    roto_matte_plan, temporal_fill_plan,
    FBM_WEIGHTS, TERRAIN_KINDS,
    procedural_noise, terrain_height_plan,
    terrain_heightmap, terrain_shaded_relief,
)
from film_composite import _dune_profile, _hash2i  # noqa: E402  (unit-tested internals)


def test_ink_width_near_far_mid():
    assert INK_WIDTH_NEAR_PX == 5.1
    assert INK_WIDTH_FAR_PX == 3.3
    assert ink_width_px(0.0) == 5.1
    assert ink_width_px(1.0) == 3.3
    assert abs(ink_width_px(0.5) - 4.2) < 1e-9
    assert abs(ink_width_px(0.25) - 4.65) < 1e-9
    assert ink_width_px(-1.0) == 5.1  # clamped
    assert ink_width_px(2.0) == 3.3    # clamped


def test_composer_order_and_grain_off():
    assert COMPOSER_ORDER == ("ink", "blur", "bloom", "tonemap-neutral",
                              "grade")
    assert GRAIN_ENABLED is False
    assert BLOOM_STRENGTH == 0.5


def test_tonemap_neutral_is_clamp_only():
    arr = np.array([[[-10.0, 100.0, 300.0]]])
    out = tonemap_neutral(arr)
    assert out.tolist() == [[[0.0, 100.0, 255.0]]]
    mid = np.array([[[128.0, 64.0, 200.0]]])
    assert np.array_equal(tonemap_neutral(mid), mid)  # no curve


def test_composer_pipeline_shape_and_determinism():
    f = np.zeros((40, 60, 3), dtype=np.uint8)
    f[:, :, 0] = np.arange(60, dtype=np.uint8)[None, :]
    f[:, :, 1] = 120
    f[:, :, 2] = 200
    a = composer_pipeline(f)
    b = composer_pipeline(f)
    assert a.shape == f.shape and a.dtype == np.uint8
    assert np.array_equal(a, b)  # deterministic, grain OFF
    assert not np.array_equal(a, f)  # the composer changes the frame


def test_composer_pipeline_preserves_alpha():
    f = np.zeros((20, 20, 4), dtype=np.uint8)
    f[..., :3] = 150
    f[..., 3] = 128
    out = composer_pipeline(f)
    assert out.shape == (20, 20, 4)
    assert np.array_equal(out[..., 3], f[..., 3])


def test_under_layer_bloom_strength():
    frame = np.zeros((20, 20, 3), dtype=np.uint8)
    frame[..., :] = (250, 250, 250)  # bright content -> blooms
    under = np.zeros((20, 20, 3), dtype=np.uint8)
    under[..., :] = (10, 10, 40)     # dark under-layer
    out = under_layer_bloom(frame, under)
    assert out.shape == frame.shape
    # The bright content survives on top of the dark under-layer.
    assert out.astype(float).mean() > 200.0


def test_under_layer_bloom_dark_content_shows_under():
    frame = np.zeros((20, 20, 4), dtype=np.uint8)  # fully transparent
    under = np.zeros((20, 20, 3), dtype=np.uint8)
    under[..., :] = (10, 20, 30)
    out = under_layer_bloom(frame, under)
    assert out.shape == (20, 20, 3)
    assert abs(out[0, 0, 0] - 10) <= 2
    assert abs(out[0, 0, 2] - 30) <= 2


def test_measure_plate_median():
    f = np.zeros((10, 10, 3), dtype=np.uint8)
    f[..., :] = (0, 200, 0)
    assert measure_plate(f) == (0.0, 200.0, 0.0)
    mask = np.zeros((10, 10), dtype=bool)
    mask[:5] = True
    f[5:] = (255, 0, 0)
    assert measure_plate(f, mask) == (0.0, 200.0, 0.0)


def test_edge_unmix_recovers_foreground():
    # Build C from known F, K, a: C = a*F + (1-a)*K, then unmix.
    key = (0.0, 200.0, 0.0)
    f_true = np.full((4, 4, 3), 180, dtype=np.float64)
    alpha = np.full((4, 4), 0.5)
    comp = (0.5 * f_true + 0.5 * np.array(key)).astype(np.uint8)
    recovered = edge_unmix(comp, key, alpha)
    assert np.allclose(recovered.astype(float), f_true, atol=2.0)


def test_edge_unmix_alpha_zero_returns_composite():
    comp = np.full((2, 2, 3), 77, dtype=np.uint8)
    out = edge_unmix(comp, (0, 200, 0), np.zeros((2, 2)))
    assert np.array_equal(out, comp)


def test_stacked_alpha_frame_shape_and_values():
    rgb = np.full((10, 12, 3), 200, dtype=np.uint8)
    alpha = np.full((10, 12), 128, dtype=np.uint8)
    out = stacked_alpha_frame(rgb, alpha)
    assert out.shape == (20, 12, 3)
    assert np.array_equal(out[:10], rgb)
    assert bool(np.all(out[10:] == 128))


def test_stacked_alpha_plan():
    assert STACKED_ALPHA is True
    plan = stacked_alpha_plan(1080, 1920)
    assert plan == {"stacked_alpha": True, "layout": "top-bottom",
                    "width": 1080, "height": 3840,
                    "content_height": 1920, "fps": 24,
                    "plays_in": "Safari"}



def test_chunk_plan_tiles_exactly_with_overlap_warmup():
    plan = chunk_plan(963, 150, overlap_frames=12)  # 32.1s @30fps, 5s chunks
    assert plan["chunk_count"] == 7
    covered = [f for c in plan["chunks"] for f in range(c["start"], c["end"])]
    assert covered == list(range(963))
    assert plan["chunks"][0]["warmup_frames"] == 0
    assert plan["chunks"][1]["read_start"] == 138
    assert plan["peak_frames_held"] == 162


def test_chunk_plan_rejects_bad_overlap():
    for bad in ((100, 0, 0), (100, 10, 10), (0, 10, 0)):
        try:
            chunk_plan(*bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"accepted {bad}")


def test_resolution_scale_plan_fits_budget_never_upscales():
    plan = resolution_scale_plan(3840, 2160, 1920 * 1080)
    assert plan["fits"] and plan["pixels"] <= 1920 * 1080
    assert plan["width"] % 2 == 0 and plan["height"] % 2 == 0
    assert abs(plan["width"] / plan["height"] - 16 / 9) < 0.01
    small = resolution_scale_plan(640, 360, 1920 * 1080)
    assert (small["width"], small["height"], small["scale"]) == (640, 360, 1.0)
    clamped = resolution_scale_plan(3840, 2160, 1000)
    assert clamped["clamped_to_min_scale"] and not clamped["fits"]


def test_lut_cube_plan_shape_and_blend():
    plan = lut_cube_plan(33, intensity=0.5)
    assert plan["entries"] == 33 ** 3 and plan["order"] == "red-fastest"
    assert not plan["full_grade"] and not plan["identity_at_zero_intensity"]
    assert lut_cube_plan(2, 0)["identity_at_zero_intensity"]
    for bad in ((1, 1.0), (65, 1.0), (33, 1.5)):
        try:
            lut_cube_plan(*bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"accepted {bad}")


def test_track_mix_solo_silences_others():
    plan = track_mix_plan([
        {"name": "music", "gain": 0.8},
        {"name": "voice", "gain": 1.0, "solo": True},
        {"name": "fx", "mute": True}])
    by = {r["name"]: r for r in plan["tracks"]}
    assert plan["any_solo"] and plan["audible_count"] == 1
    assert by["music"]["effective_gain"] == 0.0 and by["voice"]["audible"]


def test_track_mix_constant_power_pan():
    centre = track_mix_plan([{"name": "a", "gain": 1.0, "pan": 0.0}])["tracks"][0]
    assert abs(centre["left"] ** 2 + centre["right"] ** 2 - 1.0) < 1e-5
    hard = track_mix_plan([{"name": "a", "pan": -1.0}])["tracks"][0]
    assert hard["left"] == 1.0 and hard["right"] == 0.0
    try:
        track_mix_plan([{"name": "a"}, {"name": "a"}])
    except ValueError:
        pass
    else:
        raise AssertionError("duplicate accepted")


def test_proxy_plan_only_above_threshold_export_original():
    big = proxy_plan(3840, 2160)
    assert big["needs_proxy"] and max(big["width"], big["height"]) <= 1920
    assert big["width"] % 2 == 0 and big["height"] % 2 == 0
    assert big["session_only"] and big["export_source"] == "original"
    small = proxy_plan(1080, 1920)
    assert not small["needs_proxy"] and small["scale"] == 1.0


def test_snap_plan_nearest_within_threshold_only():
    targets = {"playhead": 10.0, "marker": 12.0, "edge": 9.6}
    hit = snap_plan(9.8, targets, 0.5)
    assert hit["snapped_to"] == "playhead" and hit["position"] == 10.0
    miss = snap_plan(20.0, targets, 0.5)
    assert miss["snapped_to"] is None and miss["position"] == 20.0


def test_proxy_and_snap_reject_bad_values():
    for fn, args in ((proxy_plan, (0, 100)), (proxy_plan, (100, 100, 0)),
                     (snap_plan, (1.0, {}, -1.0))):
        try:
            fn(*args)
        except ValueError:
            pass
        else:
            raise AssertionError(f"accepted {args}")


def test_property_keyframe_interpolates_and_holds():
    keys=[(0.0,0.0),(2.0,1.0)]
    assert property_keyframe_plan(keys,1.0)["value"]==0.5
    assert property_keyframe_plan(keys,-5)["value"]==0.0
    assert property_keyframe_plan(keys,99)["value"]==1.0

def test_property_keyframe_clamps_and_rejects_duplicates():
    r=property_keyframe_plan([(0,99.0)],0,"volume_db")
    assert r["value"]==12.0 and r["clamped"]
    for bad in ([],[(0,1),(0,2)]):
        try: property_keyframe_plan(bad,0)
        except ValueError: pass
        else: raise AssertionError("accepted bad keys")

def test_project_validation_flags_duplicates_and_empty_media():
    ok=project_validation_plan([{"id":"v1","name":"Video"}],["a.mp4"])
    assert ok["ok"]
    bad=project_validation_plan([{"id":"v1","name":"V"},{"id":"v1","name":"V"}],[""])
    assert not bad["ok"] and len(bad["problems"])==3


def test_transition_clip_centered_needs_both_handles():
    r=transition_clip_plan(10.0,2.0,1.0,1.0)
    assert (r["start_s"],r["end_s"],r["ok"])==(9.0,11.0,True)
    r=transition_clip_plan(10.0,2.0,0.25,1.0)
    assert not r["ok"] and r["shortfall_prev_s"]==0.75

def test_transition_clip_alignments_and_bad_values():
    assert transition_clip_plan(10,2,0,2,"end")["start_s"]==8.0
    assert transition_clip_plan(10,2,2,0,"start")["end_s"]==12.0
    for bad in [(10,0,1,1),(10,2,-1,1)]:
        try: transition_clip_plan(*bad)
        except ValueError: pass
        else: raise AssertionError("accepted bad transition")
    try: transition_clip_plan(10,2,1,1,"middle")
    except ValueError: pass
    else: raise AssertionError("accepted bad alignment")

def test_linked_clip_move_shifts_linked_only_and_validates():
    clips=[{"id":"v","start_s":5,"end_s":15},
           {"id":"cap","start_s":6,"end_s":8,"linked_to":"v"},
           {"id":"other","start_s":20,"end_s":25}]
    r=linked_clip_move_plan(clips,"v",2.5)
    assert r["moved"]["cap"]=={"start_s":8.5,"end_s":10.5}
    assert r["unmoved"]==["other"] and r["moved_count"]==2
    for bad_clips,main,delta in [
        (clips,"v",-6.0),
        ([{"id":"a","start_s":0,"end_s":1,"linked_to":"ghost"}],"a",1),
        ([{"id":"a","start_s":0,"end_s":1,"linked_to":"a"}],"a",1)]:
        try: linked_clip_move_plan(bad_clips,main,delta)
        except ValueError: pass
        else: raise AssertionError("accepted bad linked move")



def test_edit_graph_orders_dependencies_deterministically():
    nodes=[{"id":"render","kind":"export"},{"id":"cut"},{"id":"grade"}]
    r=edit_graph_plan(nodes,[("cut","grade"),("grade","render")])
    assert r["order"]==["cut","grade","render"] and r["roots"]==["cut"]
    assert r["node_count"]==3 and r["shared"]

def test_edit_graph_rejects_cycle_unknown_and_duplicates():
    for nodes,edges in [
        ([{"id":"a"},{"id":"b"}],[("a","b"),("b","a")]),
        ([{"id":"a"}],[("a","ghost")]),
        ([{"id":"a"},{"id":"a"}],[]),
        ([{"id":"a"}],[("a","a")])]:
        try: edit_graph_plan(nodes,edges)
        except ValueError: pass
        else: raise AssertionError("accepted bad graph")

def test_frame_increment_move_snaps_to_anchor_and_validates():
    r=frame_increment_move_plan(100,7,anchors=[110,120],snap_frames=3)
    assert r["target_frame"]==110 and r["snapped_to"]==110
    r=frame_increment_move_plan(100,7,anchors=[120],snap_frames=3)
    assert r["target_frame"]==107 and r["snapped_to"] is None
    for bad in [(100,1.5),(5,-10),(-1,5)]:
        try: frame_increment_move_plan(*bad)
        except ValueError: pass
        else: raise AssertionError("accepted bad move")


def test_transactional_edit_plan_applies_atomically():
    r=transactional_edit_plan(7,7,[{"id":"a","kind":"trim"},{"id":"b","kind":"grade"}])
    assert r["new_revision"]==8 and r["operations"]==["a","b"] and r["atomic"]

def test_transactional_edit_plan_rejects_stale_and_bad_ops():
    for cur,base,ops in [(7,6,[{"id":"a","kind":"trim"}]),
                         (7,7,[]),
                         (7,7,[{"id":"a","kind":"trim"},{"id":"a","kind":"move"}]),
                         (7,7,[{"id":"a","kind":"generate"}])]:
        try: transactional_edit_plan(cur,base,ops)
        except ValueError: pass
        else: raise AssertionError("accepted bad edit plan")

def test_asset_licence_plan_blocks_unknown_and_copyleft():
    r=asset_licence_plan([{"name":"code","licence":"MIT"},
                          {"name":"font","kind":"font","licence":"OFL-1.1"}])
    assert r["redistributable"] and r["blocked"]==[]
    r=asset_licence_plan([{"name":"weights","kind":"model"},
                          {"name":"lib","licence":"GPL-3.0"}])
    assert not r["redistributable"] and r["blocked"]==["weights"]
    assert r["copyleft"]==["lib"]

def test_roto_matte_plan_counts_prompts_and_corrections():
    r=roto_matte_plan([{"kind":"positive","frame":0,"x":0.5,"y":0.5},
                       {"kind":"negative","frame":0,"x":0.1,"y":0.1},
                       {"kind":"positive","frame":40,"x":0.6,"y":0.4}],
                      100,quality="high",expand_px=2,feather_px=3)
    assert r["positive_prompts"]==2 and r["negative_prompts"]==1
    assert r["correction_frames"]==[0,40] and r["local_only"]
    assert r["non_destructive"] and not r["invert"]

def test_roto_matte_plan_rejects_bad_prompts():
    good=[{"kind":"positive","frame":0,"x":0.5,"y":0.5}]
    for prompts,kw in [([{"kind":"negative","frame":0,"x":0.5,"y":0.5}],{}),
                       ([{"kind":"positive","frame":100,"x":0.5,"y":0.5}],{}),
                       ([{"kind":"positive","frame":0,"x":1.5,"y":0.5}],{}),
                       (good,{"quality":"ultra"}),(good,{"feather_px":-1})]:
        try: roto_matte_plan(prompts,100,**kw)
        except ValueError: pass
        else: raise AssertionError("accepted bad roto plan")

def test_temporal_fill_plan_donors_and_uncovered():
    r=temporal_fill_plan(20,[5,6,7],search_radius=3)
    assert r["donors"]=={5:4,6:4,7:8} or r["donors"][5]==4
    assert r["uncovered"]==[] and r["coverage"]==1.0
    r=temporal_fill_plan(10,list(range(10)),search_radius=2)
    assert r["uncovered"]==list(range(10)) and r["coverage"]==0.0
    r=temporal_fill_plan(10,[])
    assert r["coverage"]==1.0 and r["donors"]=={}


# --- procedural noise + terrain heightfields (glsl-studies model) ---

def test_hash2i_deterministic_range_seed_sensitive():
    a = _hash2i(3, 7, 0)
    assert 0.0 <= a < 1.0
    assert _hash2i(3, 7, 0) == a
    assert _hash2i(3, 7, 1) != a
    assert _hash2i(4, 7, 0) != a
    grid = _hash2i(np.arange(16).reshape(4, 4), 5, 2)
    assert grid.shape == (4, 4) and bool(((grid >= 0) & (grid < 1)).all())

def test_procedural_noise_lattice_and_range():
    # At integer lattice points value noise equals the lattice hash.
    # (octaves=1: with more octaves the rotated higher octaves move off
    # the lattice, so the equality only holds for a single octave.)
    for (ix, iy) in [(0, 0), (3, 7), (-2, 5)]:
        # 1-ulp float slack: the octave weight is applied then divided out.
        assert abs(procedural_noise(ix, iy, seed=0, octaves=1)
                   - float(_hash2i(ix, iy, 0))) < 1e-12
    xs = np.linspace(0, 8, 40)
    gx, gy = np.meshgrid(xs, xs)
    n = procedural_noise(gx, gy, seed=3)
    assert n.shape == gx.shape and bool(((n >= 0) & (n <= 1)).all())
    assert procedural_noise(1.5, 2.5, seed=3) == procedural_noise(1.5, 2.5, seed=3)
    assert procedural_noise(1.5, 2.5, seed=3) != procedural_noise(1.5, 2.5, seed=4)
    # Smooth: neighbours a hundredth apart barely move.
    fine = procedural_noise(np.linspace(0, 1, 101), np.zeros(101), seed=1)
    assert float(np.abs(np.diff(fine)).max()) < 0.05

def test_procedural_noise_octaves_and_refusals():
    assert procedural_noise(1.5, 2.5, seed=0, octaves=1) == \
        procedural_noise(1.5, 2.5, seed=0, octaves=1)
    one = procedural_noise(np.linspace(0, 4, 9), np.zeros(9), seed=0, octaves=1)
    four = procedural_noise(np.linspace(0, 4, 9), np.zeros(9), seed=0, octaves=4)
    assert not np.allclose(one, four)  # higher octaves add detail
    assert len(FBM_WEIGHTS) == 4 and abs(sum(FBM_WEIGHTS) - 1.0) < 1e-9
    for kw in [dict(octaves=0), dict(octaves=5), dict(seed=-1),
               dict(seed=1.5)]:
        try:
            procedural_noise(0.5, 0.5, **kw)
        except ValueError:
            pass
        else:
            raise AssertionError(f"accepted bad noise args {kw}")
    try:
        procedural_noise(np.zeros(3), np.zeros(4))
    except ValueError:
        pass
    else:
        raise AssertionError("accepted mismatched x/y shapes")

def test_dune_profile_shape():
    s = np.linspace(0, 1, 101)
    p = _dune_profile(s)
    assert float(p[0]) == 0.0 and bool(((p >= 0) & (p <= 1)).all())
    stoss = p[s < 0.76]
    assert bool((np.diff(stoss) > 0).all())  # gentle rise, monotonic
    assert 0.94 < float(p[np.argmin(np.abs(s - 0.75))]) <= 1.0  # crest band
    assert float(_dune_profile(0.90)) == 0.0 and float(_dune_profile(1.0)) == 0.0
    assert float(_dune_profile(0.83)) < float(_dune_profile(0.76))  # lee drops

def test_terrain_height_plan_stats_and_fingerprint():
    plan = terrain_height_plan(48, 32, kind="dune", seed=7)
    assert plan["kind"] == "dune" and plan["width"] == 48 and plan["height"] == 32
    assert plan["min"] == 0.0 and plan["max"] == 1.0  # normalised
    assert 0.0 < plan["mean"] < 1.0
    again = terrain_height_plan(48, 32, kind="dune", seed=7)
    assert again["fingerprint"] == plan["fingerprint"]
    assert terrain_height_plan(48, 32, kind="dune", seed=8)["fingerprint"] \
        != plan["fingerprint"]
    assert set(TERRAIN_KINDS) == {"dune", "terrace", "crater", "badlands"}

def test_terrain_height_plan_rejects_bad_input():
    for kw in [dict(kind="ocean"), dict(width=0), dict(height=5000),
               dict(seed=-1), dict(scale=0.0), dict(steps=1),
               dict(craters=65)]:
        try:
            terrain_height_plan(**{**{"width": 32, "height": 32}, **kw})
        except ValueError:
            pass
        else:
            raise AssertionError(f"accepted bad terrain plan {kw}")

def test_terrain_heightmap_kinds_distinct_deterministic():
    maps = {}
    for kind in TERRAIN_KINDS:
        plan = terrain_height_plan(64, 48, kind=kind, seed=11)
        h = terrain_heightmap(plan)
        assert h.shape == (48, 64) and h.dtype == np.float32
        assert float(h.min()) == 0.0 and float(h.max()) == 1.0
        assert np.array_equal(h, terrain_heightmap(plan))  # deterministic
        assert abs(float(h.mean()) - plan["mean"]) < 1e-6
        maps[kind] = h
    for a, b in [("dune", "terrace"), ("dune", "crater"), ("terrace", "badlands")]:
        assert float(np.abs(maps[a] - maps[b]).mean()) > 0.01

def test_terrain_shaded_relief_shape_shading_and_sun():
    plan = terrain_height_plan(64, 48, kind="dune", seed=5)
    h = terrain_heightmap(plan)
    rgb = terrain_shaded_relief(h)
    assert rgb.shape == (48, 64, 3) and rgb.dtype == np.uint8
    assert np.array_equal(rgb, terrain_shaded_relief(h))  # deterministic
    assert float(rgb.min()) < float(rgb.max())  # real shading, not flat
    low = terrain_shaded_relief(h, sun_elevation=10.0)
    high = terrain_shaded_relief(h, sun_elevation=80.0)
    assert float(low.mean()) < float(high.mean())  # low sun is darker
    turned = terrain_shaded_relief(h, sun_azimuth=45.0)
    assert not np.array_equal(turned, rgb)  # azimuth matters
    gray = terrain_shaded_relief(h, tint="gray")
    assert bool((gray[..., 0] == gray[..., 1]).all())  # grey channels equal
    flat = terrain_shaded_relief(np.full((8, 8), 0.5))
    assert bool((flat == flat[0, 0]).all())  # flat field, uniform shade

def test_terrain_shaded_relief_rejects_bad_input():
    h = np.zeros((8, 8))
    for kw in [dict(sun_elevation=0.0), dict(sun_elevation=91.0),
               dict(sun_azimuth=360.0), dict(vertical_exaggeration=0.0),
               dict(tint="sepia")]:
        try:
            terrain_shaded_relief(h, **kw)
        except ValueError:
            pass
        else:
            raise AssertionError(f"accepted bad relief args {kw}")
    for bad in [np.zeros((8,)), np.zeros((1, 8)), np.full((8, 8), np.nan)]:
        try:
            terrain_shaded_relief(bad)
        except ValueError:
            pass
        else:
            raise AssertionError("accepted bad heightmap")


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items())
             if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
