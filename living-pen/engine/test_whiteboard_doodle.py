"""Tests for whiteboard_doodle pressure ink taper.

Run: python3 -m pytest test_whiteboard_doodle.py
or: python3 test_whiteboard_doodle.py (via the shared runner below).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from whiteboard_doodle import (
    BLACK,
    _resample,
    doodle_strokes,
    draw_tapered_stroke,
    render_board,
    tapered_widths,
)


def _col_heights(img, y_band, xs):
    arr = np.asarray(img).mean(axis=2)
    return {x: int((arr[y_band[0]:y_band[1], x] < 200).sum()) for x in xs}


def test_tapered_widths_endpoints():
    # A 2-point stroke carries only its two end widths (both w_min);
    # the middle is sampled by draw_tapered_stroke's resample step.
    w = tapered_widths([(0.0, 0.0), (100.0, 0.0)], w_min=2, w_max=9,
                       taper_frac=0.25, seed=0, jitter=0.0)
    assert w == [2.0, 2.0]
    dense = tapered_widths([(float(x), 0.0) for x in range(0, 101, 5)],
                           w_min=2, w_max=9, taper_frac=0.25, seed=0, jitter=0.0)
    assert dense[0] == 2.0 and dense[-1] == 2.0
    assert max(dense) == 9.0


def test_tapered_widths_mid_is_max():
    pts = [(float(x), 0.0) for x in range(0, 101, 10)]
    w = tapered_widths(pts, w_min=2, w_max=9, taper_frac=0.25, seed=0, jitter=0.0)
    # plateau spans t in [0.25, 0.75]: vertices at t=0.3..0.7 are all w_max
    assert w[3] == w[5] == w[7] == 9.0
    assert w[2] < w[3]  # rising ramp (t=0.2 -> 0.3)
    assert w[8] < w[7]  # falling ramp (t=0.7 -> 0.8)
    assert w[9] < w[8]
    assert w[1] < w[2]


def test_tapered_widths_arc_length_not_vertex_count():
    # Dense cluster near the start (x=1..10) plus a vertex at x=50:
    # arc-length says the x=50 vertex sits at t=0.5 -> w_max; an
    # index-based taper would put it at t=11/12 -> near w_min.
    pts = [(0.0, 0.0)] + [(float(x), 0.0) for x in range(1, 11)] + [(50.0, 0.0), (100.0, 0.0)]
    w = tapered_widths(pts, w_min=2, w_max=9, taper_frac=0.25, seed=0, jitter=0.0)
    assert w[-1] == 2.0
    assert w[11] == 9.0  # the x=50 vertex, mid-stroke by length
    assert 2.0 < w[10] < 9.0  # the x=10 vertex is still on the rising ramp


def test_tapered_widths_jitter_bounded_and_deterministic():
    pts = [(float(x), 0.0) for x in range(0, 101, 5)]
    a = tapered_widths(pts, w_min=2, w_max=9, seed=3)
    b = tapered_widths(pts, w_min=2, w_max=9, seed=3)
    assert a == b
    assert all(2.0 <= v <= 9.0 for v in a)
    c = tapered_widths(pts, w_min=2, w_max=9, seed=4)
    assert a != c


def test_tapered_widths_validation():
    pts = [(0.0, 0.0), (10.0, 0.0)]
    for bad in (dict(w_min=0), dict(w_max=1, w_min=2), dict(taper_frac=0.0),
                dict(taper_frac=0.6)):
        try:
            tapered_widths(pts, **bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"no ValueError for {bad}")
    try:
        tapered_widths([(0.0, 0.0)])
    except ValueError:
        pass
    else:
        raise AssertionError("no ValueError for a 1-point stroke")


def test_resample_densifies_long_segments():
    pts = _resample([(0.0, 0.0), (100.0, 0.0)], step=8.0)
    assert len(pts) >= 13
    assert pts[0] == (0.0, 0.0) and pts[-1] == (100.0, 0.0)
    for a, b in zip(pts[:-1], pts[1:]):
        assert abs(b[0] - a[0]) <= 8.0 + 1e-9


def test_draw_tapered_stroke_measured():
    img = Image.new("RGB", (1280, 720), (255, 255, 255))
    d = ImageDraw.Draw(img)
    widths = draw_tapered_stroke(d, [(140.0, 360.0), (1140.0, 360.0)], BLACK,
                                 w_min=2, w_max=9, taper_frac=0.25, seed=7, jitter=0.0)
    assert widths[0] == 2.0 and widths[-1] == 2.0
    heights = _col_heights(img, (300, 420), (190, 640, 1090))
    assert heights[640] >= 8
    assert heights[190] <= 4 and heights[1090] <= 4
    assert heights[640] - max(heights[190], heights[1090]) >= 3


def test_render_board_taper_differs_and_deterministic(tmp_path="/tmp"):
    scenes = [{"kind": "arrow", "x": 640, "y": 200, "s": 3.0, "seed": 11}]
    flat = os.path.join(tmp_path, "wb_flat.png")
    tapered = os.path.join(tmp_path, "wb_taper.png")
    _, h_flat = render_board(scenes, flat)
    _, h_flat2 = render_board(scenes, flat)
    assert h_flat == h_flat2
    tapered_scenes = [dict(scenes[0], taper=True)]
    _, h_taper = render_board(tapered_scenes, tapered)
    _, h_taper2 = render_board(tapered_scenes, tapered)
    assert h_taper == h_taper2
    assert h_taper != h_flat  # taper visibly changes the render


def test_render_board_flat_default_unchanged_shape():
    scenes = [{"kind": "bulb", "x": 250, "y": 220, "s": 1.0, "seed": 1},
              {"kind": "check", "x": 250, "y": 560, "s": 1.0, "accent": "green", "seed": 5}]
    cov, _ = render_board(scenes, "/tmp/wb_shape.png")
    assert 0.01 < cov < 0.70


def test_doodle_kinds_still_raise():
    try:
        doodle_strokes("no-such-kind", 0, 0)
    except ValueError:
        pass
    else:
        raise AssertionError("unknown kind did not raise")


# --- JSON-ops whiteboard protocol + figure-agrees-with-text gate --------

from whiteboard_doodle import (
    WB_LABEL_FAIL_PX,
    WB_LABEL_OK_PX,
    render_ops_board,
    wb_ops_check,
    wb_ops_frame,
    wb_ops_parse,
    wb_ops_report,
    wb_ops_text,
)


def _ops_good_steps():
    return [
        {"title": "Supply meets demand", "say": "The curves cross at E.",
         "ops": [
             {"op": "line", "id": "supply", "from": [200, 700], "to": [1400, 200]},
             {"op": "line", "id": "demand", "from": [200, 200], "to": [1400, 700]},
             {"op": "write", "id": "label-e", "text": "E", "at": [812, 428], "size": 36,
              "anchor": {"target": "supply", "point": [800, 450]}},
         ]},
    ]


def test_wb_ops_parse_rejects_unknown_op():
    try:
        wb_ops_parse([{"ops": [{"op": "scribble", "id": "s1"}]}])
    except ValueError:
        pass
    else:
        raise AssertionError("unknown op did not raise")


def test_wb_ops_parse_rejects_out_of_board():
    try:
        wb_ops_parse([{"ops": [{"op": "line", "id": "l1",
                                "from": [0, 0], "to": [1700, 100]}]}])
    except ValueError:
        pass
    else:
        raise AssertionError("out-of-board point did not raise")


def test_wb_ops_parse_rejects_duplicate_id_and_assigns_ids():
    try:
        wb_ops_parse([{"ops": [{"op": "line", "id": "l1", "from": [0, 0], "to": [10, 10]},
                               {"op": "line", "id": "l1", "from": [0, 0], "to": [10, 10]}]}])
    except ValueError:
        pass
    else:
        raise AssertionError("duplicate id did not raise")
    plan = wb_ops_parse([{"ops": [{"op": "line", "from": [0, 0], "to": [10, 10]}]}])
    assert plan["steps"][0]["ops"][0]["id"] == "op-0-0"
    assert "op-0-0" in plan["objects"]


def test_wb_ops_erase_unknown_target_is_a_finding_not_a_raise():
    plan = wb_ops_parse([{"ops": [{"op": "line", "id": "l1", "from": [0, 0], "to": [10, 10]},
                                  {"op": "erase", "id": "x1", "target": "ghost"}]}])
    check = wb_ops_check(plan)
    assert check["passed"] is False
    assert any(f["kind"] == "erase-unknown-target" and f["severity"] == "error"
               for f in check["findings"])


def test_wb_ops_timing_scales_with_length_and_text():
    short = wb_ops_parse([{"ops": [{"op": "write", "id": "w", "text": "E", "at": [0, 0]}]}])
    long = wb_ops_parse([{"ops": [{"op": "write", "id": "w", "text": "Supply and demand", "at": [0, 0]}]}])
    assert long["duration_s"] > short["duration_s"]
    assert short["steps"][0]["ops"][0]["duration_s"] == 0.5  # min write time
    plan = wb_ops_parse(_ops_good_steps())
    total = sum(s["duration_s"] for s in plan["steps"])
    assert abs(plan["duration_s"] - total) < 1e-9


def test_wb_ops_frame_is_pure_and_spans_the_plan():
    plan = wb_ops_parse(_ops_good_steps())
    assert wb_ops_frame(plan, 0.0)["drawn"] == []
    end = wb_ops_frame(plan, plan["duration_s"])
    assert end["visible"] == ["supply", "demand", "label-e"]
    assert wb_ops_frame(plan, 1.0) == wb_ops_frame(plan, 1.0)
    mid = wb_ops_frame(plan, plan["steps"][0]["ops"][0]["duration_s"] / 2)
    assert len(mid["drawn"]) == 1 and 0 < mid["drawn"][0]["progress"] < 1


def test_wb_ops_gate_label_on_figure_passes():
    plan = wb_ops_parse(_ops_good_steps())
    check = wb_ops_check(plan)
    assert check["passed"] is True and check["findings"] == []


def test_wb_ops_gate_warning_band():
    # (810, 473) sits ~25 px off the supply line: warns, does not fail.
    steps = [{"ops": [
        {"op": "line", "id": "supply", "from": [200, 700], "to": [1400, 200]},
        {"op": "write", "id": "lbl", "text": "E", "at": [820, 450], "size": 36,
         "anchor": {"target": "supply", "point": [810, 473]}},
    ]}]
    check = wb_ops_check(wb_ops_parse(steps))
    assert check["passed"] is True
    assert len(check["findings"]) == 1
    f = check["findings"][0]
    assert f["severity"] == "warning" and f["kind"] == "label-off-figure"
    assert WB_LABEL_OK_PX < f["distance_px"] <= WB_LABEL_FAIL_PX


def test_wb_ops_gate_error_band():
    # (900, 550) sits ~131 px off the supply line: fails.
    steps = [{"ops": [
        {"op": "line", "id": "supply", "from": [200, 700], "to": [1400, 200]},
        {"op": "write", "id": "lbl", "text": "E", "at": [912, 528], "size": 36,
         "anchor": {"target": "supply", "point": [900, 550]}},
    ]}]
    check = wb_ops_check(wb_ops_parse(steps))
    assert check["passed"] is False
    assert len(check["findings"]) == 1
    f = check["findings"][0]
    assert f["severity"] == "error" and f["kind"] == "label-off-figure"
    assert f["distance_px"] > WB_LABEL_FAIL_PX


def test_wb_ops_gate_unknown_anchor_target():
    steps = [{"ops": [
        {"op": "write", "id": "lbl", "text": "E", "at": [0, 0],
         "anchor": {"target": "ghost", "point": [0, 0]}},
    ]}]
    check = wb_ops_check(wb_ops_parse(steps))
    assert check["passed"] is False
    assert any(f["kind"] == "label-unknown-target" for f in check["findings"])


def test_wb_ops_erase_hides_target_in_frame_and_render(tmp_path="/tmp"):
    steps = [{"ops": [
        {"op": "line", "id": "l1", "from": [200, 450], "to": [1400, 450]},
        {"op": "erase", "id": "x1", "target": "l1"},
    ]}]
    plan = wb_ops_parse(steps)
    end = wb_ops_frame(plan, plan["duration_s"])
    assert end["erased"] == ["l1"] and end["visible"] == []
    before = wb_ops_frame(plan, plan["steps"][0]["ops"][0]["duration_s"])
    assert before["visible"] == ["l1"]
    _, h1 = render_ops_board(plan, os.path.join(tmp_path, "wb_ops_erase.png"))
    _, h2 = render_ops_board(plan, os.path.join(tmp_path, "wb_ops_erase.png"))
    assert h1 == h2
    report = wb_ops_report(plan)
    assert report["passed"] is True and report["ops"] == 2
    assert "Supply" not in wb_ops_text(plan)  # no title set
    assert wb_ops_text(plan).startswith("Step 1 ''")


def test_wb_ops_report_counts_and_text():
    plan = wb_ops_parse(_ops_good_steps())
    report = wb_ops_report(plan)
    assert report["steps"] == 1 and report["ops"] == 3
    assert report["passed"] is True
    assert "Supply meets demand" in wb_ops_text(plan)


# --- Whiteboard painting order (whiteboard-animation-vi model) -----------

from whiteboard_doodle import (
    whiteboard_paint_check,
    whiteboard_paint_frame,
    whiteboard_paint_plan,
    whiteboard_paint_report,
    whiteboard_paint_text,
)


def _paint_regions():
    return [
        {"id": "face", "kind": "character", "color": (200, 60, 60),
         "center": [400, 300], "area": 90000, "ink_boundary": True},
        {"id": "scarf", "kind": "character", "color": (180, 50, 60),
         "center": [1200, 300], "area": 60000, "ink_boundary": True},
        {"id": "braid", "kind": "character", "color": (195, 55, 55),
         "center": [450, 320], "area": 50000, "ink_boundary": True},
        {"id": "book", "kind": "prop", "color": (40, 90, 200),
         "center": [900, 300], "area": 40000, "ink_boundary": False},
        {"id": "sky", "kind": "background", "color": (135, 206, 235),
         "center": [300, 700], "area": 200000, "ink_boundary": False},
        {"id": "grass", "kind": "background", "color": (90, 180, 90),
         "center": [1100, 700], "area": 180000, "ink_boundary": False},
    ]


def test_wb_paint_plan_groups_lab_and_ink():
    plan = whiteboard_paint_plan(_paint_regions(), duration_s=10.0)
    assert len(plan["groups"]) == 4
    assert [g["kind"] for g in plan["groups"]] == \
        ["character", "prop", "background", "background"]
    # The three reds are one Lab cluster (delta-E 18).
    assert [r["id"] for r in plan["groups"][0]["regions"]] == \
        ["face", "braid", "scarf"]
    # Same colour, different side of an ink line: two groups.
    split = whiteboard_paint_plan([
        {"id": "a", "kind": "prop", "color": (200, 60, 60),
         "center": [200, 200], "area": 1000, "ink_boundary": True},
        {"id": "b", "kind": "prop", "color": (200, 60, 60),
         "center": [800, 200], "area": 1000, "ink_boundary": False},
    ], duration_s=2.0)
    assert len(split["groups"]) == 2


def test_wb_paint_plan_character_first_background_left_to_right():
    plan = whiteboard_paint_plan(_paint_regions(), duration_s=10.0)
    assert plan["paint_order"] == \
        ["face", "braid", "scarf", "book", "sky", "grass"]
    bg_x = [g["centroid_x"] for g in plan["groups"]
            if g["kind"] == "background"]
    assert bg_x == sorted(bg_x)


def test_wb_paint_plan_route_refinement_saves_travel():
    plan = whiteboard_paint_plan(_paint_regions(), duration_s=10.0)
    group = plan["groups"][0]
    assert group["travel_px"] <= group["travel_unrefined_px"]
    assert group["travel_saved_px"] > 100
    assert plan["travel_saved_px"] > 100
    # Greedy walk visits the near braid before the far scarf.
    assert [r["id"] for r in group["regions"]] == \
        ["face", "braid", "scarf"]


def test_wb_paint_plan_timing_splits():
    plan = whiteboard_paint_plan(_paint_regions(), duration_s=10.0)
    assert plan["draw_s"] == 7.0 and plan["hold_s"] == 3.0
    assert abs(sum(g["duration_s"] for g in plan["groups"])
               - plan["draw_s"]) < 0.01
    for g in plan["groups"]:
        assert abs(g["ink_s"] + g["fill_s"] - g["duration_s"]) < 0.01
        assert abs(g["ink_s"] / g["duration_s"] - 0.45) < 0.01


def test_wb_paint_plan_rejects_bad_input():
    good = _paint_regions()
    bad_cases = [
        ([], 10.0, {}),
        ([dict(good[0], id="face"), dict(good[1], id="face")], 10.0, {}),
        ([dict(good[0], kind="hero")], 10.0, {}),
        ([dict(good[0], color=(300, 0, 0))], 10.0, {}),
        ([dict(good[0], center=[2000, 100])], 10.0, {}),
        ([dict(good[0], area=0)], 10.0, {}),
        (good, 0.0, {}),
        (good, 10.0, {"draw_percent": 1.5}),
        (good, 10.0, {"delta_e": 0}),
    ]
    for regions, duration, kwargs in bad_cases:
        try:
            whiteboard_paint_plan(regions, duration, **kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError(
                f"no ValueError for {regions!r} {duration} {kwargs}")


def test_wb_paint_check_good_passes_bad_fails():
    import json
    good = whiteboard_paint_plan(_paint_regions(), duration_s=10.0)
    assert whiteboard_paint_check(good)["ok"] is True
    assert whiteboard_paint_check(good)["findings"] == []
    bad = json.loads(json.dumps(good))
    bad["groups"] = [bad["groups"][3], bad["groups"][0],
                     bad["groups"][1], bad["groups"][2]]
    bad["groups"][1]["regions"][1]["ink_boundary"] = False
    result = whiteboard_paint_check(bad)
    assert result["errors"] == 2 and result["warnings"] == 1
    assert {f["code"] for f in result["findings"]} == \
        {"paint-order", "ink-split", "background-order"}
    assert whiteboard_paint_check("not a plan")["errors"] == 1


def test_wb_paint_frame_is_pure_and_tracks_hand():
    plan = whiteboard_paint_plan(_paint_regions(), duration_s=10.0)
    mid = whiteboard_paint_frame(plan, 3.5)
    assert whiteboard_paint_frame(plan, 3.5) == mid
    assert mid["phase"] == "ink" and mid["region"] == "sky"
    assert mid["hand"] is not None
    assert mid["painted"] == ["face", "braid", "scarf", "book"]
    start = whiteboard_paint_frame(plan, 0.0)
    assert start["phase"] == "ink" and start["region"] == "face"
    hold = whiteboard_paint_frame(plan, 8.0)
    assert hold["phase"] == "hold" and hold["hand"] is None
    end = whiteboard_paint_frame(plan, 10.0)
    assert end["phase"] == "done"
    assert end["painted"] == plan["paint_order"]


def test_wb_paint_report_counts_and_text():
    plan = whiteboard_paint_plan(_paint_regions(), duration_s=10.0)
    report = whiteboard_paint_report(plan)
    assert report["regions"] == 6 and report["groups"] == 4
    assert report["passed"] is True
    assert report["travel_saved_px"] > 100
    text = whiteboard_paint_text(plan)
    assert "g0 character" in text and "draw 7.0 s + hold 3.0 s" in text


if __name__ == "__main__":
    import traceback
    names = [n for n in sorted(dir()) if n.startswith("test_")]
    failed = 0
    for name in names:
        try:
            globals()[name]()
            print(f"PASS {name}")
        except Exception:
            failed += 1
            print(f"FAIL {name}")
            traceback.print_exc()
    print(f"{len(names) - failed}/{len(names)} passed")
    raise SystemExit(1 if failed else 0)
