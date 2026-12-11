"""Tests for sprite-stacking model. Run: python3 test_pixel_fx_v2.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from pixel_fx import glyph_flipbook_plan, foot_travel_check, strip_split_plan, anchor_align_plan, directional_clip_plan, direction_from_vector, onion_skin_plan, frame_tag_check, atlas_layout, compile_text_sprite, silhouette_edge_check, smooth_mask, sprite_variant, essence_plan, pixel_grid_lint, atlas_manifest_check, idle_loop_plan, loop_pick, sprite_drift_check, stack_render_plan, visual_hull_slices, walk_slip_check, pixelate

def test_carve_intersects_all_views():
    top = [[1,1],[1,0]]; front = [[1,0],[1,1]]; side = [[1,1],[1,1]]
    s = visual_hull_slices(top, front, side)  # ground slice first
    assert len(s) == 2 and s[0].tolist() == [[True,True],[True,False]], s
    assert s[1].tolist() == [[True,False],[True,False]], s

def test_reslice_and_shape_guard():
    top = np.ones((2,2),bool); front = np.ones((4,2),bool); side = np.ones((4,2),bool)
    assert len(visual_hull_slices(top, front, side, n_slices=2)) == 2
    assert len(visual_hull_slices(top, front, side, n_slices=8)) == 8
    try:
        visual_hull_slices(top, front, np.ones((4,3),bool)); assert False
    except ValueError: pass

def test_render_plan_lifts_ground_first():
    plan = stack_render_plan(3, angle_deg=370, pitch_squash=0.5)
    assert [p["lift_px"] for p in plan] == [0.0,1.0,2.0]
    assert all(p["angle_deg"] == 10.0 and p["scale_y"] == 0.5 for p in plan)

def test_idle_breathes_as_one_piece_with_hair_lag():
    plan=idle_loop_plan(16, breath_px=2.0, hair_lag_frames=1, blink_frame=5)
    assert len(plan)==16 and abs(plan[4]["body_dy"]-2.0)<1e-9
    assert plan[5]["hair_dy"]==plan[4]["body_dy"]  # hair one frame behind
    assert [p["frame"] for p in plan if p["blink"]]==[5]

def test_idle_loop_closes_and_guards():
    plan=idle_loop_plan(8)
    assert abs(plan[0]["body_dy"])<1e-9 and abs(sum(p["body_dy"] for p in plan))<1e-9
    try:
        idle_loop_plan(3); assert False
    except ValueError: pass

def test_walk_slip_factor_one_when_speed_from_stride():
    r=walk_slip_check(stride_px=24, frames_per_cycle=8, fps=12, ground_speed_px_s=36)
    assert r["derived_speed_px_s"]==36.0 and r["slip_factor"]==1.0 and r["ok"]
    assert not walk_slip_check(24,8,12,72)["ok"]

def test_loop_pick_finds_measured_seam():
    # period-4 signal embedded after a lead-in: best seam is exact repeat
    sig=[9,0,1,0,-1,0,1,0,-1,0]
    r=loop_pick(sig,min_len=4,max_len=4)
    assert r["seam"]==0.0 and r["length"]==4, r

def test_loop_pick_prefers_longer_on_tie_and_guards():
    r=loop_pick([0,1,0,1,0,1],min_len=2)
    assert r["seam"]==0.0 and r["length"]==4, r
    try:
        loop_pick([1]); assert False
    except ValueError: pass

def test_sprite_drift_warns_on_redraw():
    master=[[1,2],[3,4]]
    locked=[[1,2],[3,9]]; redrawn=[[9,9],[9,4]]
    r=sprite_drift_check(master,[locked,redrawn])
    assert r["fractions"]==[0.25,0.75] and not r["ok"], r
    assert sprite_drift_check(master,[locked])["ok"]
    try:
        sprite_drift_check(master,[[[1]]]); assert False
    except ValueError: pass


def test_atlas_one_row_per_state():
    m=atlas_layout([("idle",4),("walk",6)],32,48,padding=2)
    assert (m["sheet_w"],m["sheet_h"])==(2+6*34,2+2*50), m
    assert m["frame_layout"]["walk"][5]=={"frame":5,"x":172,"y":52,"w":32,"h":48}
    assert atlas_manifest_check(m)=={"errors":[],"ok":True,"frames":10}

def test_atlas_manifest_catches_overlap_and_escape():
    m=atlas_layout({"idle":2},16,16)
    m["frame_layout"]["idle"][1]["x"]=8
    r=atlas_manifest_check(m); assert not r["ok"] and any("overlap" in e for e in r["errors"]), r
    m["frame_layout"]["idle"][1]["x"]=16; m["frame_layout"]["idle"][0]["y"]=999
    r=atlas_manifest_check(m); assert not r["ok"] and any("outside" in e for e in r["errors"]), r

def test_atlas_guards():
    for bad in ([],[("a",0)],[("a",1),("a",1)]):
        try:
            atlas_layout(bad,16,16); assert False
        except ValueError: pass


def test_pixel_grid_lint_clean_native():
    g=[["."]*16 for _ in range(16)]
    for y in range(4,12):
        for x in range(4,12): g[y][x]="k" if x in (4,11) or y in (4,11) else "r"
    r=pixel_grid_lint(g)
    assert r["ok"] and r["colours"]==2 and r["filled"]==64 and not r["warnings"], r

def test_pixel_grid_lint_names_mistakes():
    g=[["."]*16 for _ in range(16)]; g[0][0]="k"; g[8][8]="r"
    r=pixel_grid_lint(g)
    assert not r["ok"] and len(r["orphans"])==2, r
    assert any("border" in w for w in r["warnings"]), r
    assert not pixel_grid_lint([["k"]*10]*10)["ok"]  # not native size

def test_essence_plan_disjoint():
    p=essence_plan(["braid","red boots"],["braid size"],["background"])
    assert p["keep"]==["braid","red boots"] and p["decided_before_pixels"], p
    for bad in (([],), (["a"],["a"]), (["a"],[],["a"])):
        try:
            essence_plan(*bad); assert False
        except ValueError: pass



def test_compile_text_sprite_measures_pixels():
    r=compile_text_sprite([".kr.","krrk",".kk."],{"k":"#111","r":"#c00","b":"#00c"})
    assert (r["width"],r["height"],len(r["pixels"]))==(4,3,8), r
    assert r["used_keys"]==["k","r"] and r["unused_keys"]==["b"], r
    assert r["pixels"][0]=={"x":1,"y":0,"key":"k","colour":"#111"}, r

def test_compile_text_sprite_guards():
    for rows,pal in (([".x"],{"k":1}), (["kk","k"],{"k":1}), (["k"],{"kk":1}), ([],{"k":1})):
        try:
            compile_text_sprite(rows,pal); assert False
        except ValueError: pass

def test_sprite_variant_swap_mirror_outline():
    pal={"k":"#111","r":"#c00","b":"#00c"}
    assert sprite_variant(["kr.","..."],pal,swap={"r":"b"})==["kb.","..."]
    assert sprite_variant(["kr.","..."],pal,mirror=True)==[".rk","..."]
    out=sprite_variant(["...",".r.","..."],pal,outline_key="k")
    assert out==[".k.","krk",".k."], out
    try:
        sprite_variant(["kr"],pal,swap={"r":"z"}); assert False
    except ValueError: pass

def test_silhouette_edge_check_names_defects():
    m=[[0,0,0,0,0],[0,1,1,1,0],[0,1,0,1,0],[0,1,1,1,0],[0,0,1,0,1]]
    r=silhouette_edge_check(m)
    assert r["holes"]==[(2,2)] and r["isolated"]==[(4,4)], r
    assert (2,4) in r["nubs"] and not r["ok"], r
    assert silhouette_edge_check([[1,1],[1,1]])["ok"]

def test_smooth_mask_fills_hole_drops_nub_and_isolated():
    m=[[0,0,0,0,0],[0,1,1,1,0],[0,1,0,1,0],[0,1,1,1,0],[0,0,1,0,1]]
    out=smooth_mask(m)
    assert out[2][2] and not out[4][2] and not out[4][4], out
    assert silhouette_edge_check(out)["ok"], out
    kept=smooth_mask(m,keep_isolated=True)
    assert kept[4][4] and not kept[4][2], kept

def test_mask_guards():
    for bad in ([],[[1],[1,0]]):
        for fn in (silhouette_edge_check,smooth_mask):
            try:
                fn(bad); assert False
            except ValueError: pass
    try:
        smooth_mask([[1,1],[1,1]],passes=0); assert False
    except ValueError: pass


def test_onion_skin_ghosts_fade_and_clip():
    g=onion_skin_plan(8,0,before=2,after=2)
    assert [(x["frame"],x["side"]) for x in g]==[(1,"next"),(2,"next")], g
    g=onion_skin_plan(8,4,before=2,after=1)
    assert [x["frame"] for x in g]==[3,5,2], g
    assert g[0]["opacity"]==0.45 and g[2]["opacity"]==0.225, g

def test_onion_skin_wrap_and_guards():
    g=onion_skin_plan(4,0,before=1,after=0,wrap=True)
    assert g[0]["frame"]==3 and g[0]["side"]=="prev", g
    for bad in (lambda: onion_skin_plan(4,4),lambda: onion_skin_plan(0,0),
                lambda: onion_skin_plan(4,0,before=-1)):
        try: bad(); assert False
        except ValueError: pass

def test_frame_tags_expand_and_audit():
    r=frame_tag_check(6,[{"name":"idle","from":0,"to":2},
        {"name":"walk","from":2,"to":5,"direction":"pingpong"}],
        durations=[100]*6)
    assert r["ok"] and r["tags"]["walk"]["frames"]==[2,3,4,5,4,3], r
    assert r["tags"]["walk"]["duration_ms"]==600 and r["overlaps"]=={2:["idle","walk"]}, r
    bad=frame_tag_check(4,[{"name":"x","from":3,"to":9},
        {"name":"x","from":0,"to":1}])
    assert not bad["ok"] and len(bad["errors"])==2 and bad["untagged"]==[0,1,2,3], bad


def test_direction_from_vector_8_and_4():
    assert direction_from_vector(0,1)== "down"
    assert direction_from_vector(-1,1)=="down-left"
    assert direction_from_vector(1,-1)=="up-right"
    assert direction_from_vector(0,0)=="down"
    assert direction_from_vector(1,0.2,mode=4)=="right"
    assert direction_from_vector(-0.2,-1,mode=4)=="up"

def test_directional_clip_plan_rows_and_atlas():
    clips={n:4 for n in ("down","left","right","up")}
    r=directional_clip_plan(clips,mode=4,fps=8,cell=(16,24),padding=2)
    assert r["ok"] and [x["direction"] for x in r["rows"]]==["down","left","right","up"], r
    assert r["atlas_size"]==(80,112) and r["rows"][0]["duration_s"]==0.5, r
    assert r["rows"][1]["y"]==30 and r["rows"][0]["x"]==[2,22,42,62], r

def test_directional_clip_plan_errors():
    r=directional_clip_plan({"down":2,"sideways":3,"left":0},mode=4)
    assert not r["ok"] and len(r["errors"])==4, r  # missing right/up, unknown, bad count
    for bad in (lambda: directional_clip_plan({},mode=6),
                lambda: direction_from_vector(1,1,mode=6),
                lambda: directional_clip_plan({},fps=0)):
        try: bad(); assert False
        except ValueError: pass


def test_strip_split_by_frames_and_cell():
    r=strip_split_plan(256,64,frames=8)
    assert r["ok"] and r["cell"]==(32,64) and r["cells"][7]["x"]==224, r
    r=strip_split_plan(256,64,cell_w=64)
    assert r["ok"] and r["frames"]==4, r

def test_strip_split_remainder_is_error():
    r=strip_split_plan(250,64,frames=8)
    assert not r["ok"] and r["cells"]==[] and "2px" in r["errors"][0], r
    for bad in (lambda: strip_split_plan(64,64),
                lambda: strip_split_plan(64,64,frames=2,cell_w=32),
                lambda: strip_split_plan(0,64,frames=2)):
        try: bad(); assert False
        except ValueError: pass

def test_anchor_align_centre_baseline_and_escape():
    r=anchor_align_plan((10,4,20,28),[(0,0,10,20),(5,2,44,28)],canvas=(40,32))
    assert r["frames"][0]["offset"]==(15,12), r
    assert r["frames"][0]["aligned"]==(15,12,10,20) and r["frames"][0]["fits"], r
    assert abs(r["frames"][0]["scale_to_anchor"]-1.4)<1e-9, r
    assert not r["ok"] and not r["frames"][1]["fits"], r  # 44 wide escapes 40 canvas when centred on x=20
    assert r["frames"][0]["pivot"]==(0.5,1.0), r



def test_glyph_flipbook_contiguous_uniform_advance():
    r=glyph_flipbook_plan(24)
    assert r["ok"] and r["glyphs"][0]["codepoint"]==0xE000 and r["glyphs"][23]["codepoint"]==0xE017, r
    assert r["duration_s"]==1.0 and all(g["advance"]==560 for g in r["glyphs"]), r

def test_glyph_flipbook_errors():
    assert not glyph_flipbook_plan(4,advance=[560,560,500,560])["ok"]
    assert not glyph_flipbook_plan(4,start_codepoint=0xF8FE)["ok"]  # escapes PUA
    assert not glyph_flipbook_plan(2,advance=1200)["ok"]  # wider than em

def test_foot_travel_anti_skate():
    r=foot_travel_check([15.7,25.0,37.1],fps=24,expected_total=77.8)
    assert r["ok"] and abs(r["total"]-77.8)<1e-9 and abs(r["cumulative"][-1]-77.8)<1e-9, r
    bad=foot_travel_check([10,10],expected_total=30)
    assert not bad["ok"] and bad["drift"]==-10, bad
    assert not foot_travel_check([5,-1])["ok"]


def test_pixelate_blocks_and_identity():
    # Audit 2026-12-08 (run 6/6): pixelate was public API (__all__)
    # with no caller and no test. Scale 4 on a gradient: same size,
    # every 4x4 block one flat colour; scale 1 is an equal copy.
    from PIL import Image
    grad = np.zeros((64, 64, 3), dtype=np.uint8)
    for x in range(64):
        grad[:, x] = (x * 4, 200 - x * 2, 90)
    img = Image.fromarray(grad, "RGB")
    out = pixelate(img, scale=4)
    assert out.size == img.size
    arr = np.asarray(out)
    for y0 in range(0, 64, 4):
        for x0 in range(0, 64, 4):
            block = arr[y0:y0 + 4, x0:x0 + 4]
            assert (block == block[0, 0]).all()
    assert not np.array_equal(arr, grad)  # blocks really merged
    same = pixelate(img, scale=1)
    assert same is not img and np.array_equal(np.asarray(same), grad)


if __name__ == "__main__":
    tests=[v for k,v in sorted(globals().items()) if k.startswith("test_")]
    for t in tests: t(); print("PASS",t.__name__)
    print(f"{len(tests)}/{len(tests)} passed")
